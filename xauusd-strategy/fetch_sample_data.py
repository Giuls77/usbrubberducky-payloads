"""Scarica le barre M5 di XAUUSD (export MT5, dataset pubblico Hugging Face
bnq-ii/MT5_MetaQuotes-Demo_XAUUSD) in data/XAUUSD_M5. Orari = New York + 5h,
quindi usare --server-offset 5 nel backtest."""
import os
import sys
import time
import urllib.request

BASE = "https://huggingface.co/datasets/bnq-ii/MT5_MetaQuotes-Demo_XAUUSD/resolve/main/5m/{}-{:02d}.parquet"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "XAUUSD_M5")


def main(start: int = 2014, end: int = 2026) -> None:
    os.makedirs(OUT, exist_ok=True)
    for y in range(start, end + 1):
        for m in range(1, 13):
            dst = os.path.join(OUT, f"{y}-{m:02d}.parquet")
            if os.path.exists(dst):
                continue
            for attempt in range(4):
                try:
                    urllib.request.urlretrieve(BASE.format(y, m), dst)
                    break
                except Exception as e:  # mese non ancora pubblicato o errore di rete
                    if getattr(e, "code", None) == 404:
                        break
                    time.sleep(2 ** attempt)
        print(y, "ok")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:3]))
