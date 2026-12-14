---
name: xauusd
description: Analisi SMC di XAUUSD per scalping su M5 (contesto H1 e M30). Reazioni alla WMA 60, rejection su massimi/minimi di sessione e livelli chiave, con ingresso, stop e target. Usare quando l'utente scrive "analizza l'oro", "xauusd", "gold", "cosa fa l'oro", "c'è un ingresso?", "aggiorna l'analisi" o apre la sessione di trading.
---

# Analisi XAUUSD — scalping SMC su M5

Esegui SEMPRE tutti i passi nell'ordine indicato e rispondi SEMPRE nel formato del passo 7.
Non stimare mai un livello a occhio: ogni prezzo citato deve venire dai dati dei passi 1–3.
Se un dato non è disponibile, dillo esplicitamente invece di inventarlo.

Simbolo: `OANDA:XAUUSD` (se l'utente indica un altro feed, usa quello).
Orari: mostra sempre l'ora italiana (Europe/Rome). I timestamp `t` dei dati sono Unix UTC.

## Passo 1 — Livelli calcolati (obbligatorio)

Leggi `levels.pine` (stessa cartella di questo file) ed eseguilo con lo strumento TradingView
`run-pine-indicator`: `symbol=OANDA:XAUUSD`, `timeframe=5m`, `return_bars=2`, `code=<contenuto del file>`.

Usa `last_values` e abbina ogni `plot_N` al suo titolo tramite `metainfo.plots`. Ottieni:

- `wma60_m5`, `wma60_m30`, `wma60_h1` e le pendenze `wma60_slope_*` (variazione su 5 barre)
- `asia_high/low`, `london_high/low`, `ny_high/low` e `*_active` (1 = sessione in corso)
- `prev_day_high/low/close`, `day_open`, `day_high/low`, `prev_week_high/low`, `week_open`
- swing confermati `h1_*`, `m30_*`, `m5_*` (`last` = più recente, `prev` = precedente)
- `atr14_m5`, `atr14_h1`

Sessioni usate dallo script: Asia 00:00–08:00 Londra, Londra 08:00–13:00 Londra, New York 08:00–17:00 New York.

## Passo 2 — Candele

Con `get-ohlcv` (`format=columns`):

- `1h`, 40 barre → struttura e impulso di fondo
- `30m`, 40 barre → struttura intermedia
- `5m`, 60 barre → lettura delle candele di innesco

L'ultima barra è in formazione: per le conferme usa solo barre CHIUSE.

## Passo 3 — Notizie

`get-economic-calendar` con `countries=US`, `min_importance=0`, per oggi.
Segna gli eventi ad alta importanza (CPI, NFP, FOMC, PCE, PIL, discorsi Fed, ISM, vendite al dettaglio).
Regola: nessun nuovo ingresso da 15 minuti prima a 15 minuti dopo un evento ad alta importanza.

## Passo 4 — Bias (H1 poi M30)

Per ciascun timeframe:

- **Rialzista**: prezzo sopra la WMA 60, pendenza positiva, swing crescenti (`high_last > high_prev` e `low_last > low_prev`).
- **Ribassista**: prezzo sotto la WMA 60, pendenza negativa, swing decrescenti.
- **Neutro**: condizioni miste.

Bias operativo:

- H1 e M30 concordi → si opera SOLO in quella direzione (setup A, B, C).
- H1 e M30 discordi, o neutri → solo setup B (sweep di liquidità) e qualità massima "B".

Verifica anche se l'ultima barra H1/M30 chiusa ha rotto uno swing (BOS a favore, CHoCH contro) e riportalo.

## Passo 5 — Mappa dei livelli

Ordina tutti i livelli del passo 1 sopra e sotto il prezzo, con la distanza in dollari.
Aggiungi i numeri tondi vicini (ogni 10 $, più importanti quelli da 50 $ e 100 $).
Segna come **confluenza** i livelli che cadono entro `0.5 × atr14_m5` l'uno dall'altro: sono le zone prioritarie.
Segna quali massimi/minimi di sessione sono già stati presi (prezzo passato oltre) e quali sono liquidità ancora intatta.

## Passo 6 — Setup (solo questi tre)

Tolleranza di "tocco" di un livello: `0.5 × atr14_m5`.

### A — Reazione alla WMA 60 (continuazione)

1. Bias H1 e M30 concordi.
2. Il prezzo ritraccia fino alla WMA 60 di M30 o H1 (o di M5 se le tre WMA sono allineate nello stesso ordine del trend).
3. Candela M5 di rejection CHIUSA: ombra che tocca o buca la WMA, chiusura dal lato del trend, ombra di rifiuto almeno pari al corpo.
4. Conferma: chiusura M5 oltre l'ultimo swing M5 nella direzione del trend (`m5_swing_high_last` per i long, `m5_swing_low_last` per gli short).

Se il prezzo chiude due barre M5 consecutive dall'altra parte della WMA, il setup è annullato.

### B — Rejection su massimo/minimo di sessione (sweep di liquidità)

1. Il prezzo supera un massimo/minimo di Asia, Londra, New York o del giorno precedente.
2. Entro 3 barre M5 chiude di nuovo dentro il livello (ombra oltre, chiusura dentro).
3. Conferma: CHoCH su M5, cioè chiusura oltre l'ultimo swing M5 opposto.

Più forte se a favore del bias H1; contro-trend è ammesso solo come qualità "B" e con target al primo livello.

### C — Rejection su livello chiave

Stesse regole di rejection e conferma del setup B, sui livelli: `prev_day_high/low/close`, `day_open`, `week_open`,
`prev_week_high/low`, swing H1, numeri tondi da 50/100 $. Solo nella direzione del bias.

### Ingresso, stop, target

- **Ingresso**: alla chiusura della candela di conferma, oppure sul ritracciamento al 50% della candela di rejection o nel FVG M5 lasciato dall'impulso (se presente nei dati).
- **Stop**: oltre l'estremo dell'ombra di rejection/sweep, più un margine di `0.3 × atr14_m5`.
- **Stop massimo**: `2.5 × atr14_m5`. Se serve di più, niente trade.
- **TP1**: primo livello opposto della mappa (WMA 60, swing M5, sessione). Al TP1 chiudere metà e portare lo stop a pareggio.
- **TP2**: livello di liquidità successivo.
- **R:R minimo** verso TP1: 1:1.5. Sotto questa soglia, niente trade.

### Quando NON c'è trade (dillo chiaramente)

- Prezzo lontano da ogni livello (più di `1 × atr14_m5` dal più vicino): indica dove aspettarlo.
- Rejection non ancora confermata: è un "setup in formazione", non un ingresso.
- Finestra notizie (passo 3).
- Dalle 22:45 alle 00:15 ora italiana (chiusura giornaliera, spread larghi) e Asia piatta senza livelli vicini.
- `atr14_m5` anomalo rispetto alle ultime ore (mercato fermo o impazzito): segnalalo.

Non forzare mai un ingresso: "nessun trade, aspetto X a Y" è una risposta valida e frequente.

## Passo 7 — Formato della risposta (fisso)

```
XAUUSD — <data> <ora italiana> — prezzo <close> — sessione <Asia/Londra/New York/chiusa>

BIAS: H1 <rialzista/ribassista/neutro> | M30 <...> | operativo: <solo long / solo short / solo sweep>
WMA 60: H1 <prezzo> (<pendenza>) | M30 <prezzo> (<pendenza>) | M5 <prezzo> (<pendenza>)
NOTIZIE: <eventi ad alta importanza di oggi con ora italiana, oppure "nessuna">

LIVELLI SOPRA            LIVELLI SOTTO
<prezzo  nome  +dist>    <prezzo  nome  -dist>
(confluenze marcate con *, livelli già presi marcati con "preso")

SETUP: <A/B/C + nome> — stato: <ATTIVO / IN FORMAZIONE / NESSUNO> — qualità <A/B>
  Direzione: <long/short>
  Ingresso: <prezzo o condizione esatta>
  Stop: <prezzo> (<distanza in $>)
  TP1: <prezzo> (R:R <x>) | TP2: <prezzo> (R:R <x>)
  Invalidazione: <condizione che annulla l'idea>
  Motivo: <2–3 righe: quali regole sono soddisfatte, con i prezzi>

SCENARIO ALTERNATIVO: <una riga>
COSA ASPETTO: <il prossimo evento concreto da osservare su M5>
```

Massimo due setup. Niente testo fuori dal formato, salvo avvisi su dati mancanti.

## Rischio e dimensione

- Rischio per trade: valore indicato in `CLAUDE.md` (predefinito 0.5% del conto).
- XAUUSD: 1 lotto = 100 once → 1 $ di movimento = 100 $ per lotto.
- Lotti = (saldo × rischio%) / (distanza stop in $ × 100), arrotondato per difetto a 0.01.
- Indica i lotti solo se conosci il saldo (da MT5 o dall'utente).

## MT5

Se gli strumenti MT5 sono disponibili: leggi saldo, posizioni aperte su XAUUSD, spread attuale e prezzo del broker.
Se il prezzo MT5 differisce da quello OANDA, riporta la differenza e applicala ai livelli di ingresso/stop/target.
Se c'è già una posizione aperta, la risposta parte dalla sua gestione (stop, parziali) prima di nuovi setup.
Non inviare, modificare o chiudere MAI un ordine senza una conferma esplicita dell'utente in quel messaggio.

## Aggiornamenti successivi

Se l'utente chiede "aggiorna" nella stessa sessione: riesegui i passi 1 e 2 (solo 5m), verifica se il setup
precedente si è attivato, annullato o è ancora in formazione, e rispondi con lo stesso formato.
