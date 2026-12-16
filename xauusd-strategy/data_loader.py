"""Caricamento e normalizzazione dei dati storici XAUUSD.

Formati accettati:
  * export CSV di MetaTrader 5 (colonne <DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> ...)
  * CSV generico con colonne time/open/high/low/close[/volume]
  * file o cartella Parquet con le stesse colonne (time = epoch in secondi)

Gli orari MT5 sono in "ora server". Quasi tutti i broker usano New York + 7h
(UTC+2 in inverno, UTC+3 in estate) cosi' che la candela giornaliera chiuda alle
17:00 di New York. `server_minus_ny_hours` descrive questo scarto e permette di
riportare tutto in UTC reale, gestendo l'ora legale.
"""
from __future__ import annotations

import glob
import os

import pandas as pd

NY = "America/New_York"


def server_to_utc(index: pd.DatetimeIndex, server_minus_ny_hours: int | None) -> pd.DatetimeIndex:
    """Converte timestamp naive in ora server in UTC. None = i dati sono gia' in UTC."""
    if index.tz is not None:
        index = index.tz_localize(None)
    if server_minus_ny_hours is None:
        return index.tz_localize("UTC")
    ny_naive = index - pd.Timedelta(hours=server_minus_ny_hours)
    ny = ny_naive.tz_localize(NY, ambiguous="NaT", nonexistent="NaT")
    return ny.tz_convert("UTC")


def _read_csv(path: str) -> pd.DataFrame:
    with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
        head = fh.readline()
    sep = "\t" if "\t" in head else (";" if head.count(";") > head.count(",") else ",")
    df = pd.read_csv(path, sep=sep, encoding="utf-8-sig")
    df.columns = [c.strip().strip("<>").lower() for c in df.columns]
    if "date" in df.columns and "time" in df.columns:
        ts = pd.to_datetime(df["date"].astype(str) + " " + df["time"].astype(str))
    elif "date" in df.columns:
        ts = pd.to_datetime(df["date"])
    else:
        col = "time" if "time" in df.columns else df.columns[0]
        ts = pd.to_datetime(df[col], unit="s") if pd.api.types.is_numeric_dtype(df[col]) else pd.to_datetime(df[col])
    vol = next((c for c in ("tickvol", "tick_volume", "volume", "vol") if c in df.columns), None)
    out = df[["open", "high", "low", "close"]].astype(float)
    out["volume"] = df[vol].astype(float) if vol else 0.0
    out.index = pd.DatetimeIndex(ts.values)
    return out


def _read_parquet(path: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(path, "*.parquet"))) if os.path.isdir(path) else [path]
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    ts = pd.to_datetime(df["time"], unit="s") if pd.api.types.is_numeric_dtype(df["time"]) else pd.to_datetime(df["time"])
    out = df[["open", "high", "low", "close"]].astype(float)
    out["volume"] = df["volume"].astype(float) if "volume" in df.columns else 0.0
    out.index = pd.DatetimeIndex(ts.values)
    return out


def load_prices(path: str, server_minus_ny_hours: int | None = 7) -> pd.DataFrame:
    """Restituisce un DataFrame OHLCV indicizzato in UTC, ordinato e senza duplicati."""
    df = _read_csv(path) if path.lower().endswith((".csv", ".txt")) else _read_parquet(path)
    df.index = server_to_utc(df.index, server_minus_ny_hours)
    df = df[df.index.notna()]
    df = df[~df.index.duplicated(keep="first")].sort_index()
    df = df[(df["high"] >= df["low"]) & (df["low"] > 0)]
    df.index.name = "time"
    return df


def resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Aggrega a un timeframe superiore (es. '15min', '1h'). Etichetta = apertura barra."""
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    return df.resample(rule, label="left", closed="left").agg(agg).dropna(subset=["open"])
