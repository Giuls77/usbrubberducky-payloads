"""Logica di segnale condivisa da backtest ed esecuzione live.

Ogni funzione riceve barre OHLC indicizzate in UTC e restituisce lo stesso
indice con le colonne:
  signal   +1 long / -1 short / 0 niente, valutato sulla CHIUSURA della barra
           (l'ordine parte all'apertura della barra successiva)
  sl_dist  distanza dello stop loss in USD (multiplo dell'ATR)
  tp_dist  distanza del take profit in USD
  flat     True sull'ultima barra della giornata operativa: chiudere tutto
Tutti i calcoli sono causali (nessun dato futuro).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def atr(df: pd.DataFrame, n: int) -> pd.Series:
    """Average True Range di Wilder."""
    pc = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def _first_per_day(sig: pd.Series) -> pd.Series:
    """Tiene solo il primo segnale non nullo di ogni giornata UTC."""
    fired = (sig != 0).astype(int)
    nth = fired.groupby(sig.index.date).cumsum()
    return sig.where((fired == 1) & (nth == 1), 0)


def _flat_flag(index: pd.DatetimeIndex, exit_hour: int) -> np.ndarray:
    """True sull'ultima barra prima di exit_hour, o prima di un salto di giornata/weekend.

    Per l'ultima barra disponibile (caso live) la barra successiva e' quella attesa
    in base al timeframe.
    """
    step = pd.Series(index).diff().median()
    nxt = index[1:].append(pd.DatetimeIndex([index[-1] + step]))
    hours = index.hour
    crosses = (hours < exit_hour) & (nxt.hour >= exit_hour)
    day_ends = index.date != nxt.date
    return np.asarray(crosses | day_ends | (hours >= exit_hour))


# --------------------------------------------------------------------------- #
# Strategia A - Breakout del range asiatico (M15), 1 indicatore: ATR
# --------------------------------------------------------------------------- #
ASIA_BREAKOUT_DEFAULTS = dict(
    timeframe="15min",
    atr_n=96,          # ATR su 96 barre M15 = 24 ore
    asia_end=6,        # range asiatico = 00:00-06:00 UTC
    entry_start=7,     # ingressi da apertura Londra...
    entry_end=16,      # ...fino a fine sovrapposizione Londra/New York (UTC)
    exit_hour=20,      # chiusura forzata a fine giornata
    range_min=3.0,     # filtro volatilita': ampiezza range >= range_min * ATR
    range_max=12.0,    #                     e <= range_max * ATR
    sl_atr=4.0,        # stop loss = sl_atr * ATR
    rr=1.5,            # take profit = rr * stop
)


def asia_breakout(df: pd.DataFrame, **p) -> pd.DataFrame:
    p = {**ASIA_BREAKOUT_DEFAULTS, **p}
    a = atr(df, p["atr_n"])
    hour, day = df.index.hour, df.index.date
    in_asia = hour < p["asia_end"]
    hi = df["high"].where(in_asia).groupby(day).transform("max")
    lo = df["low"].where(in_asia).groupby(day).transform("min")
    n_asia = pd.Series(in_asia, index=df.index).groupby(day).transform("sum")
    width = hi - lo
    ok_range = (width >= p["range_min"] * a) & (width <= p["range_max"] * a) & (n_asia >= 12)
    in_window = (hour >= p["entry_start"]) & (hour < p["entry_end"])
    raw = pd.Series(0, index=df.index)
    raw[in_window & ok_range & (df["close"] > hi)] = 1
    raw[in_window & ok_range & (df["close"] < lo)] = -1
    out = pd.DataFrame(index=df.index)
    out["signal"] = _first_per_day(raw)
    out["sl_dist"] = p["sl_atr"] * a
    out["tp_dist"] = p["rr"] * out["sl_dist"]
    out["flat"] = _flat_flag(df.index, p["exit_hour"])
    out.loc[out["sl_dist"].isna(), "signal"] = 0
    return out


# --------------------------------------------------------------------------- #
# Strategia B - Trend following H1, 2 indicatori: EMA + ATR
# --------------------------------------------------------------------------- #
TREND_IMPULSE_DEFAULTS = dict(
    timeframe="1h",
    ema_n=100,         # filtro di trend
    atr_n=14,
    entry_start=12,    # solo sovrapposizione Londra/New York: barre 12:00-15:59 UTC
    entry_end=16,
    exit_hour=20,
    impulse=0.8,       # candela d'impulso: |close-open| >= impulse * ATR
    sl_atr=1.5,
    rr=1.5,
)


def trend_impulse(df: pd.DataFrame, **p) -> pd.DataFrame:
    p = {**TREND_IMPULSE_DEFAULTS, **p}
    a = atr(df, p["atr_n"])
    ema = df["close"].ewm(span=p["ema_n"], adjust=False, min_periods=p["ema_n"]).mean()
    hour = df.index.hour
    in_window = (hour >= p["entry_start"]) & (hour < p["entry_end"])
    body = df["close"] - df["open"]
    raw = pd.Series(0, index=df.index)
    raw[in_window & (df["close"] > ema) & (body >= p["impulse"] * a)] = 1
    raw[in_window & (df["close"] < ema) & (body <= -p["impulse"] * a)] = -1
    out = pd.DataFrame(index=df.index)
    out["signal"] = _first_per_day(raw)
    out["sl_dist"] = p["sl_atr"] * a
    out["tp_dist"] = p["rr"] * out["sl_dist"]
    out["flat"] = _flat_flag(df.index, p["exit_hour"])
    out.loc[out["sl_dist"].isna() | ema.isna(), "signal"] = 0
    return out


STRATEGIES = {
    "asia_breakout": (asia_breakout, ASIA_BREAKOUT_DEFAULTS),
    "trend_impulse": (trend_impulse, TREND_IMPULSE_DEFAULTS),
}
