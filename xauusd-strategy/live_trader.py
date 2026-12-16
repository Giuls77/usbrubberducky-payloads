"""Esecuzione automatica della strategia XAUUSD su MetaTrader 5.

  python live_trader.py                      # paper trading con prezzi reali MT5 (default)
  python live_trader.py --replay data/XAUUSD_M5 --replay-offset 5 --replay-days 30
                                             # prova a secco su dati storici, senza MT5

PAPER_TRADING = True (default): nessun ordine viene inviato al broker; ingressi,
stop e target sono simulati sui prezzi reali e scritti nel log.
Per operare davvero impostare PAPER_TRADING = False *dopo* un periodo di paper
trading coerente con il backtest. Il pacchetto MetaTrader5 funziona solo su
Windows con il terminale MT5 aperto e l'algo-trading abilitato.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler

import pandas as pd

from data_loader import load_prices, resample, server_to_utc
from strategies import STRATEGIES

# ------------------------------ configurazione ------------------------------ #
PAPER_TRADING = True


@dataclass
class Config:
    symbol: str = "XAUUSD"
    strategy: str = "asia_breakout"
    params: dict = field(default_factory=dict)       # vuoto = parametri da results/summary.json o default
    risk_per_trade: float = 0.01                     # 1% dell'equity
    daily_stop: float = 0.02                         # stop operativo a -2% nella giornata UTC
    max_spread_usd: float = 0.60                     # niente ingressi con spread anomalo
    server_minus_ny_hours: int = 7                   # scarto ora server MT5 - New York
    weekend_close_weekday: int = 4                   # venerdi'
    weekend_close_hour_utc: int = 20                 # chiusura forzata prima del weekend
    magic: int = 770077
    deviation_points: int = 30                       # slippage massimo accettato
    poll_seconds: int = 10
    history_bars: int = 600
    paper_equity: float = 10_000.0
    state_file: str = "live_state.json"
    log_file: str = "logs/live_trader.log"
    # credenziali opzionali: meglio lasciare vuoto e usare il terminale gia' loggato
    login: int | None = None
    password: str | None = os.environ.get("MT5_PASSWORD")
    server: str | None = None


def setup_logging(path: str) -> logging.Logger:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    log = logging.getLogger("xau")
    log.setLevel(logging.INFO)
    if not log.handlers:
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        fh = RotatingFileHandler(path, maxBytes=5_000_000, backupCount=5, encoding="utf-8")
        fh.setFormatter(fmt)
        sh = logging.StreamHandler()
        sh.setFormatter(fmt)
        log.addHandler(fh)
        log.addHandler(sh)
    return log


class BrokerError(Exception):
    pass


@dataclass
class Position:
    side: int            # +1 long, -1 short
    volume: float        # lotti
    entry: float
    sl: float
    tp: float
    ticket: int = 0


# --------------------------------- MT5 -------------------------------------- #
class MT5Broker:
    """Adattatore MetaTrader 5 con riconnessione automatica."""
    TF = {"15min": "TIMEFRAME_M15", "1h": "TIMEFRAME_H1", "5min": "TIMEFRAME_M5"}

    def __init__(self, cfg: Config, log: logging.Logger):
        import MetaTrader5 as mt5  # disponibile solo su Windows
        self.mt5, self.cfg, self.log = mt5, cfg, log

    def connect(self, attempts: int = 5) -> None:
        delay = 2
        for i in range(1, attempts + 1):
            kw = {}
            if self.cfg.login:
                kw = dict(login=self.cfg.login, password=self.cfg.password, server=self.cfg.server)
            if self.mt5.initialize(**kw) and self.mt5.symbol_select(self.cfg.symbol, True):
                info = self.mt5.account_info()
                self.log.info("Connesso a MT5: conto %s, server %s", getattr(info, "login", "?"), getattr(info, "server", "?"))
                return
            self.log.warning("Connessione MT5 fallita (%s), tentativo %d/%d", self.mt5.last_error(), i, attempts)
            self.mt5.shutdown()
            time.sleep(delay)
            delay = min(delay * 2, 60)
        raise BrokerError("impossibile connettersi a MetaTrader 5")

    def ensure(self) -> None:
        ti = self.mt5.terminal_info()
        if ti is None or not ti.connected:
            self.log.warning("Connessione persa, riconnessione...")
            self.connect()

    def now_utc(self) -> datetime:
        return datetime.now(timezone.utc)

    def bars(self, timeframe: str, n: int) -> pd.DataFrame:
        rates = self.mt5.copy_rates_from_pos(self.cfg.symbol, getattr(self.mt5, self.TF[timeframe]), 0, n + 1)
        if rates is None or len(rates) < 50:
            raise BrokerError(f"barre non disponibili: {self.mt5.last_error()}")
        df = pd.DataFrame(rates)
        idx = server_to_utc(pd.DatetimeIndex(pd.to_datetime(df["time"], unit="s")), self.cfg.server_minus_ny_hours)
        out = df[["open", "high", "low", "close"]].astype(float)
        out.index = idx
        return out[out.index.notna()].iloc[:-1]      # scarta la barra ancora aperta

    def quote(self) -> tuple[float, float]:
        t = self.mt5.symbol_info_tick(self.cfg.symbol)
        if t is None or t.bid <= 0:
            raise BrokerError("tick non disponibile")
        return t.bid, t.ask

    def equity(self) -> float:
        a = self.mt5.account_info()
        if a is None:
            raise BrokerError("account_info non disponibile")
        return float(a.equity)

    def lots_for_risk(self, risk_usd: float, sl_dist: float) -> float:
        s = self.mt5.symbol_info(self.cfg.symbol)
        lots = risk_usd / (sl_dist * s.trade_contract_size)
        lots = int(lots / s.volume_step) * s.volume_step
        return round(min(lots, s.volume_max), 2) if lots >= s.volume_min else 0.0

    def position(self) -> Position | None:
        pos = [p for p in (self.mt5.positions_get(symbol=self.cfg.symbol) or []) if p.magic == self.cfg.magic]
        if not pos:
            return None
        p = pos[0]
        return Position(1 if p.type == self.mt5.POSITION_TYPE_BUY else -1, p.volume, p.price_open, p.sl, p.tp, p.ticket)

    def _send(self, req: dict) -> None:
        for filling in (self.mt5.ORDER_FILLING_IOC, self.mt5.ORDER_FILLING_FOK, self.mt5.ORDER_FILLING_RETURN):
            res = self.mt5.order_send({**req, "type_filling": filling})
            if res is not None and res.retcode == self.mt5.TRADE_RETCODE_DONE:
                return
            if res is None or res.retcode != self.mt5.TRADE_RETCODE_INVALID_FILL:
                raise BrokerError(f"ordine rifiutato: {getattr(res, 'retcode', None)} {getattr(res, 'comment', self.mt5.last_error())}")
        raise BrokerError("nessuna modalita' di filling accettata")

    def open(self, side: int, volume: float, sl_dist: float, tp_dist: float) -> Position:
        bid, ask = self.quote()
        price = ask if side > 0 else bid
        digits = self.mt5.symbol_info(self.cfg.symbol).digits
        sl, tp = round(price - side * sl_dist, digits), round(price + side * tp_dist, digits)
        self._send(dict(action=self.mt5.TRADE_ACTION_DEAL, symbol=self.cfg.symbol, volume=volume,
                        type=self.mt5.ORDER_TYPE_BUY if side > 0 else self.mt5.ORDER_TYPE_SELL,
                        price=price, sl=sl, tp=tp, deviation=self.cfg.deviation_points,
                        magic=self.cfg.magic, comment="xau-strategy", type_time=self.mt5.ORDER_TIME_GTC))
        return Position(side, volume, price, sl, tp)

    def close(self, pos: Position, reason: str) -> None:
        bid, ask = self.quote()
        self._send(dict(action=self.mt5.TRADE_ACTION_DEAL, symbol=self.cfg.symbol, volume=pos.volume,
                        type=self.mt5.ORDER_TYPE_SELL if pos.side > 0 else self.mt5.ORDER_TYPE_BUY,
                        position=pos.ticket, price=bid if pos.side > 0 else ask,
                        deviation=self.cfg.deviation_points, magic=self.cfg.magic, comment=reason[:30],
                        type_time=self.mt5.ORDER_TIME_GTC))

    def poll(self) -> None:      # SL/TP sono gestiti dal server del broker
        pass

    def shutdown(self) -> None:
        self.mt5.shutdown()


# ------------------------------ paper trading ------------------------------- #
class PaperBroker:
    """Simula ordini, stop e target sui prezzi di un feed (MT5 reale o replay storico)."""
    CONTRACT = 100.0      # once per lotto

    def __init__(self, feed, cfg: Config, log: logging.Logger):
        self.feed, self.cfg, self.log = feed, cfg, log
        self._equity, self._pos = cfg.paper_equity, None
        self.closed: list[dict] = []

    def connect(self): self.feed.connect()
    def ensure(self): self.feed.ensure()
    def now_utc(self): return self.feed.now_utc()
    def bars(self, timeframe, n): return self.feed.bars(timeframe, n)
    def quote(self): return self.feed.quote()
    def shutdown(self): self.feed.shutdown()

    def equity(self) -> float:
        if self._pos is None:
            return self._equity
        bid, ask = self.quote()
        mark = bid if self._pos.side > 0 else ask
        return self._equity + self._pos.side * (mark - self._pos.entry) * self._pos.volume * self.CONTRACT

    def lots_for_risk(self, risk_usd: float, sl_dist: float) -> float:
        lots = int(risk_usd / (sl_dist * self.CONTRACT) * 100) / 100
        return lots if lots >= 0.01 else 0.0

    def position(self) -> Position | None:
        return self._pos

    def open(self, side, volume, sl_dist, tp_dist) -> Position:
        bid, ask = self.quote()
        price = ask if side > 0 else bid
        self._pos = Position(side, volume, price, price - side * sl_dist, price + side * tp_dist)
        return self._pos

    def close(self, pos: Position, reason: str, price: float | None = None) -> None:
        if price is None:
            bid, ask = self.quote()
            price = bid if pos.side > 0 else ask
        pnl = pos.side * (price - pos.entry) * pos.volume * self.CONTRACT
        self._equity += pnl
        self._pos = None
        self.closed.append(dict(time=str(self.now_utc()), side=pos.side, volume=pos.volume, entry=pos.entry,
                                exit=price, pnl=round(pnl, 2), reason=reason))
        self.log.info("[PAPER] chiusura %s a %.2f, PnL %.2f USD (%s), equity %.2f", "LONG" if pos.side > 0 else "SHORT",
                      price, pnl, reason, self._equity)

    def poll(self) -> None:
        """Controlla stop e target sul prezzo corrente (lo stop ha la precedenza)."""
        p = self._pos
        if p is None:
            return
        lo, hi = self.feed.range_since_last_poll()
        if (p.side > 0 and lo <= p.sl) or (p.side < 0 and hi >= p.sl):
            self.close(p, "stop loss", p.sl)
        elif (p.side > 0 and hi >= p.tp) or (p.side < 0 and lo <= p.tp):
            self.close(p, "take profit", p.tp)


class MT5Feed(MT5Broker):
    """Solo dati di mercato da MT5, usato dal PaperBroker."""
    def range_since_last_poll(self) -> tuple[float, float]:
        bid, ask = self.quote()
        return bid, ask       # long esce sul bid, short sull'ask


class ReplayFeed:
    """Riproduce dati storici barra per barra per collaudare il ciclo senza MT5."""
    def __init__(self, path: str, offset: int | None, timeframe: str, days: int, spread: float = 0.30):
        raw = load_prices(path, offset)
        self.df = resample(raw[raw.index >= raw.index[-1] - pd.Timedelta(days=days + 10)], timeframe)
        self.i = min(len(self.df) - 1, max(200, len(self.df) - int(days * 24 * 3600 / self.df.index.to_series().diff().median().total_seconds())))
        self.spread, self.done = spread, False
        self._step = self.df.index.to_series().diff().median()

    def connect(self): pass
    def ensure(self): pass
    def shutdown(self): pass
    def now_utc(self): return (self.df.index[self.i] + self._step).to_pydatetime()
    def bars(self, timeframe, n): return self.df.iloc[max(0, self.i - n + 1): self.i + 1]

    def quote(self):
        c = float(self.df["close"].iloc[self.i])
        return c - self.spread / 2, c + self.spread / 2

    def range_since_last_poll(self):
        r = self.df.iloc[self.i]
        return float(r["low"]) - self.spread / 2, float(r["high"]) + self.spread / 2

    def advance(self):
        self.i += 1
        self.done = self.i >= len(self.df)
        if self.done:
            self.i = len(self.df) - 1


# ------------------------------- motore ------------------------------------- #
class Trader:
    def __init__(self, broker, cfg: Config, log: logging.Logger, persist: bool = True):
        self.b, self.cfg, self.log, self.persist = broker, cfg, log, persist
        self.fn, defaults = STRATEGIES[cfg.strategy]
        self.params = {**defaults, **cfg.params}
        self.state = dict(last_bar=None, day=None, day_equity=None, halted=False)
        if persist and os.path.exists(cfg.state_file):
            try:
                with open(cfg.state_file) as fh:
                    self.state.update(json.load(fh))
            except (OSError, ValueError) as e:
                log.warning("Stato precedente illeggibile (%s), riparto da zero", e)

    def save(self) -> None:
        if not self.persist:
            return
        tmp = self.cfg.state_file + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(self.state, fh)
        os.replace(tmp, self.cfg.state_file)

    def weekend_block(self, now: datetime) -> bool:
        wd, c = now.weekday(), self.cfg
        return (wd == c.weekend_close_weekday and now.hour >= c.weekend_close_hour_utc) or wd in (5, 6)

    def step(self) -> None:
        b, c, st = self.b, self.cfg, self.state
        b.ensure()
        now = b.now_utc()
        b.poll()
        pos = b.position()

        # 1) chiusura prima del weekend
        if self.weekend_block(now):
            if pos:
                self.log.info("Chiusura posizione prima del weekend")
                b.close(pos, "weekend")
            return

        # 2) stop giornaliero
        equity = b.equity()
        today = now.strftime("%Y-%m-%d")
        if st["day"] != today:
            st.update(day=today, day_equity=equity, halted=False)
            self.save()
        if not st["halted"] and equity <= st["day_equity"] * (1 - c.daily_stop):
            st["halted"] = True
            self.save()
            self.log.warning("STOP GIORNALIERO: equity %.2f (inizio giornata %.2f). Fermo fino a domani.", equity, st["day_equity"])
            if pos:
                b.close(pos, "daily stop")
            return

        # 3) segnali solo alla chiusura di una nuova barra
        bars = b.bars(self.params["timeframe"], c.history_bars)
        last = str(bars.index[-1])
        if last == st["last_bar"]:
            return
        st["last_bar"] = last
        self.save()
        sig = self.fn(bars, **self.params).iloc[-1]
        age = now - bars.index[-1].to_pydatetime() - pd.Timedelta(self.params["timeframe"]).to_pytimedelta()
        if age > timedelta(minutes=5):
            self.log.info("Barra %s vecchia di %s: ignorata (avvio o buco dati)", last, age)
            return

        if pos:
            if bool(sig["flat"]):
                self.log.info("Chiusura di fine giornata")
                b.close(pos, "fine giornata")
            return
        if int(sig["signal"]) == 0 or bool(sig["flat"]) or st["halted"]:
            return
        bid, ask = b.quote()
        if ask - bid > c.max_spread_usd:
            self.log.warning("Segnale ignorato: spread %.2f oltre il limite %.2f", ask - bid, c.max_spread_usd)
            return
        sl_dist, tp_dist = float(sig["sl_dist"]), float(sig["tp_dist"])
        lots = b.lots_for_risk(equity * c.risk_per_trade, sl_dist)
        if lots <= 0:
            self.log.warning("Segnale ignorato: volume sotto il minimo (equity %.2f, stop %.2f)", equity, sl_dist)
            return
        side = int(sig["signal"])
        p = b.open(side, lots, sl_dist, tp_dist)
        self.log.info("%sAPERTURA %s %.2f lotti a %.2f  SL %.2f  TP %.2f  (rischio %.2f USD)",
                      "[PAPER] " if isinstance(b, PaperBroker) else "", "LONG" if side > 0 else "SHORT",
                      lots, p.entry, p.sl, p.tp, equity * c.risk_per_trade)

    def run_forever(self) -> None:
        errors = 0
        self.b.connect()
        self.log.info("Avvio: strategia %s %s, PAPER_TRADING=%s", self.cfg.strategy, self.params, isinstance(self.b, PaperBroker))
        while True:
            try:
                self.step()
                errors = 0
                time.sleep(self.cfg.poll_seconds)
            except KeyboardInterrupt:
                self.log.info("Arresto richiesto dall'utente (le posizioni aperte restano protette da SL/TP)")
                break
            except Exception as e:            # il ciclo non deve mai morire per un errore transitorio
                errors += 1
                wait = min(self.cfg.poll_seconds * 2 ** errors, 300)
                self.log.exception("Errore nel ciclo (%d consecutivi): %s. Riprovo fra %ds", errors, e, wait)
                time.sleep(wait)
                try:
                    self.b.connect()
                except Exception as e2:
                    self.log.error("Riconnessione fallita: %s", e2)
        self.b.shutdown()


def load_validated_params(strategy: str) -> dict:
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "summary.json")) as fh:
            return json.load(fh)["strategies"][strategy]["params"]
    except (OSError, KeyError, ValueError):
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strategy", default=Config.strategy, choices=list(STRATEGIES))
    ap.add_argument("--replay", help="file/cartella di dati storici per una prova a secco")
    ap.add_argument("--replay-offset", type=int, default=7)
    ap.add_argument("--replay-days", type=int, default=30)
    args = ap.parse_args()

    cfg = Config(strategy=args.strategy)
    cfg.params = cfg.params or load_validated_params(cfg.strategy)
    log = setup_logging(cfg.log_file if not args.replay else "logs/replay.log")

    if args.replay:
        tf = {**STRATEGIES[cfg.strategy][1], **cfg.params}["timeframe"]
        feed = ReplayFeed(args.replay, None if args.replay_offset == -99 else args.replay_offset, tf, args.replay_days)
        broker = PaperBroker(feed, cfg, log)
        trader = Trader(broker, cfg, log, persist=False)
        while not feed.done:
            trader.step()
            feed.advance()
        pnl = sum(t["pnl"] for t in broker.closed)
        log.info("Replay finito: %d trade, PnL %.2f USD, equity finale %.2f", len(broker.closed), pnl, broker.equity())
        return

    if PAPER_TRADING:
        broker = PaperBroker(MT5Feed(cfg, log), cfg, log)
    else:
        log.warning("MODALITA' REALE: gli ordini verranno inviati al broker")
        broker = MT5Broker(cfg, log)
    Trader(broker, cfg, log).run_forever()


if __name__ == "__main__":
    main()
