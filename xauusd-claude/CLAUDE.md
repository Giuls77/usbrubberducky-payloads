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
- Feed TradingView: OANDA:XAUUSD
