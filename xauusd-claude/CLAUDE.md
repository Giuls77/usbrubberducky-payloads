# Trading XAUUSD

Questa cartella serve solo per l'analisi di XAUUSD (oro spot) con TradingView e MT5.

## Come lavoro

- Scalping su M5, con contesto da H1 e M30. Metodo: Smart Money Concepts.
- Mi concentro su tre cose: reazioni alla WMA 60, rejection sui massimi/minimi di sessione, rejection sui livelli chiave.
- Quando chiedo un'analisi dell'oro (o scrivo `/xauusd`), usa la skill `xauusd` e segui tutti i suoi passi e il suo formato di risposta.
- Rispondi in italiano, con orari in ora italiana.

## Regole fisse

- Ogni prezzo deve venire dai dati degli strumenti, mai da stime o dalla memoria.
- Se non c'è un setup valido, dì "nessun trade" e indica cosa aspettare. Non forzare ingressi.
- Conferme solo su candele M5 chiuse.
- Mai inviare, modificare o chiudere ordini su MT5 senza la mia conferma esplicita.
- Niente previsioni generiche o commenti macro lunghi: voglio livelli, condizioni e numeri.

## I miei parametri (da modificare)

- Rischio per trade: 0.5% del conto
- R:R minimo: 1:1.5
- Massimo trade al giorno: 3; stop alla giornata dopo 2 perdite consecutive
- Sessioni in cui opero: Londra e New York
- Feed TradingView: BLACKBULL:XAUUSD

## I miei indicatori su TradingView

- WMA 60 - Prossimità + Conferme (segnali BO / RT / RJ) su H1, M30 e M5
- EQH/EQL Liquidity Zones + Alerts
- LuxAlgo - Volumetric Order Flow Structure (non leggibile da Claude: i blocchi li indico io o mando uno screenshot)
- HARSI su H1, M30 e M5
- AlgoAlpha PSAR Oscillator su M5
- DXY su H1 con EMA 200 e WMA 60, come contesto
