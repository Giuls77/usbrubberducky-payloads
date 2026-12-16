# Strategia algoritmica XAUUSD: ricerca, backtest e validazione

**Esito: nessuna delle due strategie testate supera i criteri di validazione. Non vanno usate con denaro reale.**

## Risultati

Dati: barre M5 XAUUSD da export MT5, 2014-01 → 2026-12 (905.652 barre).
In-Sample (70%): fino al 16/01/2023. Out-of-Sample (30%): dal 16/01/2023 al 01/12/2026.
Costi: spread 0,25 USD (o 1 bp del prezzo se maggiore), slippage 0,05 USD per lato, commissione 7 USD/lotto.
Rischio 1% per trade, stop giornaliero al -2%.

| | A — Breakout range asiatico (M15) | B — Trend + candela d'impulso (H1) | Soglia |
|---|---|---|---|
| Combinazioni IS con Profit Factor > 1 | 0 su 108 | 0 su 108 | |
| Profit Factor OOS | 1,00 | 1,08 | > 1,3 |
| Sharpe OOS | 0,11 | 0,38 | > 1,0 |
| Max drawdown OOS | 46,9% | 19,0% | < 15% |
| Trade OOS | 923 | 474 | ≥ 200 |
| Profit Factor OOS a costi doppi | 0,89 | 0,98 | |
| **Verdetto** | **non valida** | **non valida** | |

A costi zero, sui dati In-Sample, il Profit Factor sale a 1,08 (A) e 1,15 (B): un piccolo vantaggio lordo c'è,
ma i costi di transazione lo annullano perché gli stop intraday sono stretti rispetto allo spread.

Dettagli in `results/` (griglie In-Sample, trade ed equity Out-of-Sample, `summary.json`).

## Le due strategie

**A — Breakout del range asiatico (M15, 1 indicatore: ATR)**
1. Range asiatico = massimo/minimo 00:00–06:00 UTC.
2. Filtro volatilità: ampiezza del range fra `range_min` e `range_max` volte l'ATR.
3. Ingresso alla prima chiusura M15 oltre il range fra le 07:00 e le 16:00 UTC, un trade al giorno.
4. Stop = `sl_atr` × ATR, target = `rr` × stop, chiusura forzata alle 20:00 UTC.

**B — Trend following (H1, 2 indicatori: EMA e ATR)**
1. Trend: chiusura sopra (long) o sotto (short) l'EMA.
2. Solo sovrapposizione Londra/New York, 12:00–16:00 UTC.
3. Ingresso su candela d'impulso nel verso del trend (corpo ≥ `impulse` × ATR), un trade al giorno.
4. Stop = `sl_atr` × ATR, target = `rr` × stop, chiusura forzata alle 20:00 UTC.

## File

| File | Contenuto |
|---|---|
| `data_loader.py` | Carica CSV esportati da MT5 o Parquet e converte l'ora server in UTC |
| `strategies.py` | Regole di segnale, condivise da backtest e live |
| `backtest.py` | Ricerca parametri su In-Sample, validazione Out-of-Sample, stress a costi doppi |
| `live_trader.py` | Esecuzione MT5: `PAPER_TRADING = True` di default, riconnessione, log su file, stop giornaliero, chiusura prima del weekend |
| `fetch_sample_data.py` | Scarica il dataset pubblico usato qui |

## Uso

```bash
pip install -r requirements.txt
python fetch_sample_data.py                                   # dati di esempio in data/XAUUSD_M5
python backtest.py --data data/XAUUSD_M5 --server-offset 5    # circa 15 minuti
python backtest.py --data mio_export.csv --server-offset 7    # export del proprio broker MT5
python live_trader.py --replay data/XAUUSD_M5 --replay-offset 5 --replay-days 20   # prova a secco senza MT5
python live_trader.py                                         # paper trading su MT5 (solo Windows)
```

`--server-offset` è lo scarto fra ora server e New York: 7 per quasi tutti i broker MT5, 5 per il dataset di esempio.

## Limiti

- Il dataset è pubblico e di terzi: i prezzi del proprio broker possono differire. Ripetere il backtest sul proprio export.
- Lo spread è modellato, non storico. Le barre non contengono bid/ask.
- `live_trader.py` è stato provato solo in modalità replay: l'adattatore MetaTrader5 non è eseguibile su Linux e non è stato collaudato contro un terminale.
- L'Out-of-Sample è già stato consultato una volta: ogni nuova variante valutata sugli stessi dati lo consuma.
