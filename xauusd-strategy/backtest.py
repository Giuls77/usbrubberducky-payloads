"""Backtest realistico di XAUUSD con divisione In-Sample / Out-of-Sample.

Uso:
  python backtest.py --data data/XAUUSD_M5 --server-offset 5          # ricerca su IS + validazione OOS
  python backtest.py --data mio_export_mt5.csv --server-offset 7

Regole anti-overfitting:
  * i parametri vengono scelti SOLO sul primo 70% dei dati (In-Sample);
  * il criterio di scelta premia la stabilita' (peggior Profit Factor fra tre
    sotto-periodi dell'IS), non il massimo rendimento;
  * l'ultimo 30% (Out-of-Sample) viene eseguito una sola volta con i parametri scelti.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import warnings

import numpy as np
import pandas as pd
from backtesting import Backtest, Strategy

from data_loader import load_prices, resample
from strategies import STRATEGIES

warnings.filterwarnings("ignore")

# ----------------------------- costi e rischio ------------------------------ #
CASH = 100_000.0          # capitale iniziale (1 unita' = 1 oncia = 0.01 lotti)
RISK_PER_TRADE = 0.01     # 1% del capitale per trade
DAILY_STOP = 0.02         # stop operativo se la giornata perde il 2%
MAX_LEVERAGE = 20.0       # tetto all'esposizione nozionale
SPREAD_MIN_USD = 0.25     # spread minimo 25 punti (2.5 pip)
SPREAD_BPS = 1.0          # ...oppure 1 bp del prezzo se maggiore (0.40 USD a 4000)
SLIPPAGE_USD = 0.05       # slippage per lato, USD/oncia
COMMISSION_USD = 0.035    # commissione per lato, USD/oncia (= 7 USD/lotto round turn)
IS_FRACTION = 0.70

# Validazione Out-of-Sample (Fase 3)
CRITERIA = dict(profit_factor=1.3, sharpe=1.0, max_dd=15.0, trades=200)

# Griglie volutamente piccole: pochi parametri, pochi valori.
GRIDS = {
    "asia_breakout": dict(sl_atr=[3.0, 4.0, 6.0], rr=[1.0, 1.5, 2.0, 3.0],
                          range_min=[0.0, 3.0, 5.0], range_max=[8.0, 12.0, 99.0]),
    "trend_impulse": dict(ema_n=[50, 100, 200], impulse=[0.5, 0.8, 1.2],
                          sl_atr=[1.0, 1.5, 2.5], rr=[1.0, 1.5, 2.0, 3.0]),
}


def make_cost(mult: float = 1.0):
    """Costo per lato in USD: meta' spread + slippage + commissione, per oncia."""
    def cost(size, price):
        spread = max(SPREAD_MIN_USD, price * SPREAD_BPS / 1e4)
        return abs(size) * mult * (spread / 2 + SLIPPAGE_USD + COMMISSION_USD)
    return cost


class SignalStrategy(Strategy):
    """Esegue i segnali precalcolati con rischio fisso e stop giornaliero."""
    risk = RISK_PER_TRADE
    daily_stop = DAILY_STOP

    def init(self):
        self._day = None
        self._day_equity = self.equity
        self._halted = False
        self.halts = 0

    def next(self):
        day = self.data.index[-1].date()
        if day != self._day:
            self._day, self._day_equity, self._halted = day, self.equity, False
        if not self._halted and self.equity <= self._day_equity * (1 - self.daily_stop):
            self._halted = True
            self.halts += 1
            self.position.close()
        if self.position:
            if self.data.flat[-1]:
                self.position.close()
            return
        sig = self.data.signal[-1]
        if sig == 0 or self._halted or self.data.flat[-1]:
            return
        price, sl, tp = self.data.Close[-1], self.data.sl_dist[-1], self.data.tp_dist[-1]
        units = int(min(self.equity * self.risk / sl, self.equity * MAX_LEVERAGE / price))
        if units < 1:
            return
        if sig > 0:
            self.buy(size=units, sl=price - sl, tp=price + tp)
        else:
            self.sell(size=units, sl=price + sl, tp=price - tp)


def prepare(bars: pd.DataFrame, name: str, params: dict) -> pd.DataFrame:
    fn, _ = STRATEGIES[name]
    sig = fn(bars, **params)
    df = bars.rename(columns=str.capitalize).join(sig)
    df.index = df.index.tz_localize(None)
    return df


def run(df: pd.DataFrame, cost_mult: float = 1.0) -> dict:
    bt = Backtest(df, SignalStrategy, cash=CASH, commission=make_cost(cost_mult),
                  margin=1 / (MAX_LEVERAGE * 2), trade_on_close=False,
                  exclusive_orders=False, finalize_trades=True)
    st = bt.run()
    trades = st["_trades"]
    eq = st["_equity_curve"]["Equity"]
    daily = eq.resample("1D").last().dropna()
    daily = daily[daily.index.dayofweek < 5]
    ret = daily.pct_change().dropna()
    pnl = trades["PnL"]
    gains, losses = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    return dict(
        trades=int(len(trades)),
        profit_factor=float(gains / losses) if losses > 0 else float("inf"),
        sharpe=float(ret.mean() / ret.std() * np.sqrt(252)) if ret.std() > 0 else 0.0,
        max_dd=float(-st["Max. Drawdown [%]"]),
        ret_pct=float(st["Return [%]"]),
        cagr=float(((eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1) * 100) if years > 0 else 0.0,
        win_rate=float((pnl > 0).mean() * 100) if len(pnl) else 0.0,
        avg_trade_usd=float(pnl.mean()) if len(pnl) else 0.0,
        halts=int(st["_strategy"].halts),
        _trades=trades, _equity=eq,
    )


def sub_pf(trades: pd.DataFrame, start, end, k: int = 3) -> list[float]:
    """Profit Factor in k sotto-periodi consecutivi (misura di stabilita')."""
    edges = pd.date_range(start, end, periods=k + 1)
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        p = trades.loc[(trades["EntryTime"] >= a) & (trades["EntryTime"] < b), "PnL"]
        loss = -p[p < 0].sum()
        out.append(float(p[p > 0].sum() / loss) if loss > 0 else 0.0)
    return out


def public(d: dict) -> dict:
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if not k.startswith("_")}


def passes(m: dict) -> dict:
    return dict(profit_factor=m["profit_factor"] > CRITERIA["profit_factor"], sharpe=m["sharpe"] > CRITERIA["sharpe"],
                max_dd=m["max_dd"] < CRITERIA["max_dd"], trades=m["trades"] >= CRITERIA["trades"])


def search_in_sample(bars: pd.DataFrame, name: str, split) -> pd.DataFrame:
    grid = GRIDS[name]
    rows = []
    for combo in itertools.product(*grid.values()):
        params = dict(zip(grid.keys(), combo))
        if params.get("range_min", 0) >= params.get("range_max", 1e9):
            continue
        df = prepare(bars, name, params)
        df = df[df.index < split]
        m = run(df)
        pfs = sub_pf(m["_trades"], df.index[0], df.index[-1])
        rows.append({**params, **public(m), "pf_min3": round(min(pfs), 3), "pf_folds": [round(x, 2) for x in pfs]})
    return pd.DataFrame(rows).sort_values(["pf_min3", "sharpe"], ascending=False).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/XAUUSD_M5")
    ap.add_argument("--server-offset", type=int, default=7,
                    help="ore di scarto ora-server meno New York (7 per quasi tutti i broker MT5; -99 = dati gia' in UTC)")
    ap.add_argument("--out", default="results")
    ap.add_argument("--min-is-trades", type=int, default=400)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    raw = load_prices(args.data, None if args.server_offset == -99 else args.server_offset)
    split = raw.index[0] + (raw.index[-1] - raw.index[0]) * IS_FRACTION
    split = split.tz_localize(None).normalize()
    print(f"Dati: {raw.index[0]} -> {raw.index[-1]}  ({len(raw):,} barre)")
    print(f"In-Sample fino al {split.date()}, Out-of-Sample dopo.\n")

    summary = {"data": args.data, "split": str(split.date()), "strategies": {}}
    for name, (_, defaults) in STRATEGIES.items():
        bars = resample(raw, defaults["timeframe"])
        table = search_in_sample(bars, name, split)
        table.to_csv(os.path.join(args.out, f"{name}_in_sample_grid.csv"), index=False)
        eligible = table[table["trades"] >= args.min_is_trades]
        best = (eligible if len(eligible) else table).iloc[0]
        params = {k: (v.item() if hasattr(v, "item") else v) for k, v in best[list(GRIDS[name])].items()}
        print(f"=== {name}: {len(table)} combinazioni provate su IS; "
              f"{(table['profit_factor'] > 1).sum()} con PF>1, {(table['pf_min3'] > 1).sum()} con PF>1 in tutti i sotto-periodi")
        print("Parametri scelti (IS):", params)

        full = prepare(bars, name, params)
        is_m = run(full[full.index < split])
        oos_df = full[full.index >= split]
        oos_m = run(oos_df)
        oos_x2 = run(oos_df, cost_mult=2.0)
        verdict = passes(oos_m)
        for label, m in (("IS ", is_m), ("OOS", oos_m), ("OOS costi x2", oos_x2)):
            print(f"  {label}: {public(m)}")
        print("  Criteri OOS:", verdict, "=> VALIDA" if all(verdict.values()) else "=> NON VALIDA", "\n")
        oos_m["_trades"].to_csv(os.path.join(args.out, f"{name}_oos_trades.csv"), index=False)
        oos_m["_equity"].resample("1D").last().dropna().to_csv(os.path.join(args.out, f"{name}_oos_equity.csv"))
        yearly = oos_m["_trades"].groupby(oos_m["_trades"]["EntryTime"].dt.year)["PnL"].agg(["count", "sum"])
        summary["strategies"][name] = dict(
            params=params, in_sample=public(is_m), out_of_sample=public(oos_m),
            out_of_sample_costs_x2=public(oos_x2), criteria=verdict, valid=bool(all(verdict.values())),
            oos_pnl_by_year={int(k): dict(trades=int(v["count"]), pnl=round(float(v["sum"]), 0)) for k, v in yearly.iterrows()},
            grid_size=int(len(table)), grid_pf_gt_1=int((table["profit_factor"] > 1).sum()),
        )
    with open(os.path.join(args.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print("Risultati salvati in", args.out)


if __name__ == "__main__":
    main()
