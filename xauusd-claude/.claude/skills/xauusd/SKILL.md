---
name: xauusd
description: Analisi SMC di XAUUSD per scalping su M5 (contesto H1 e M30) con gli indicatori dell'utente. Reazioni alla WMA 60, rejection su massimi/minimi di sessione, zone EQH/EQL e livelli chiave, con ingresso, stop e target. Usare quando l'utente scrive "analizza l'oro", "xauusd", "gold", "cosa fa l'oro", "c'è un ingresso?", "aggiorna l'analisi" o apre la sessione di trading.
---

# Analisi XAUUSD — scalping SMC su M5

Esegui SEMPRE tutti i passi nell'ordine indicato e rispondi SEMPRE nel formato del passo 8.
Non stimare mai un livello a occhio: ogni prezzo citato deve venire dai dati dei passi 1–4.
Se un dato non è disponibile, dillo esplicitamente invece di inventarlo.

- Simbolo: `BLACKBULL:XAUUSD` (lo stesso feed dei grafici dell'utente).
- Orari: mostra sempre l'ora italiana (Europe/Rome). I timestamp `t` dei dati sono Unix UTC.
- Strumento per gli indicatori: `run-pine-indicator` del connettore TradingView.
- In ogni risposta dello strumento usa `last_values` (ultima barra CHIUSA) e abbina ogni `plot_N`
  al suo titolo tramite `metainfo.plots`. L'ultima riga di `values` è la barra in formazione: non usarla per le conferme.
- Le chiamate dei passi 1–4 sono indipendenti: lanciale in parallelo.

## Passo 1 — Livelli e contesto (script `levels.pine`)

Leggi `levels.pine` (stessa cartella di questo file) ed eseguilo: `timeframe=5m`, `return_bars=1`, `code=<contenuto del file>`.

- `wma60_m5`, `wma60_m30`, `wma60_h1` e pendenze `wma60_slope_*` (variazione su 5 barre)
- `asia_high/low`, `london_high/low`, `ny_high/low` e `*_active` (1 = sessione in corso)
- `prev_day_high/low/close`, `day_open`, `day_high/low`, `prev_week_high/low`, `week_open`
- swing confermati `h1_*`, `m30_*`, `m5_*` (`last` = più recente, `prev` = precedente)
- `atr14_m5`, `atr14_h1`
- `dxy_close`, `dxy_ema200_h1`, `dxy_wma60_h1`, `dxy_wma60_slope_h1`

Sessioni: Asia 00:00–08:00 Londra, Londra 08:00–13:00 Londra, New York 08:00–17:00 New York.

## Passo 2 — Liquidità e struttura (script `liquidity.pine`)

Leggi `liquidity.pine` ed eseguilo TRE volte: `timeframe` = `5m`, `30m`, `1h`, con `return_bars=1`.
Riproduce le zone dell'indicatore "EQH/EQL Liquidity Zones + Alerts" (pivot 10/2, soglia 0.03%) e la struttura su pivot 3.

- `eqh_nearest`, `eqh_second`: i due EQH non ancora presi più vicini (liquidità sopra il prezzo)
- `eql_nearest`, `eql_second`: i due EQL non ancora presi più vicini (liquidità sotto il prezzo)
- `eqh_last_swept_level` + `eqh_bars_since_sweep`, e gli equivalenti `eql_*`: ultimo sweep e da quante barre
- `structure_dir`: 1 rialzista, -1 ribassista
- `last_break_type`: 1 = BOS (continuazione), 2 = CHoCH (inversione); `last_break_level`, `bars_since_break`
- `swing_high_unbroken`, `swing_low_unbroken`: swing ancora intatti (vuoto = già rotto)

## Passo 3 — Indicatori dell'utente

| Indicatore | `script_id` | `inputs` | Timeframe | `return_bars` |
|---|---|---|---|---|
| WMA 60 - Prossimità + Conferme | `USER;a5fadbeb31584661b6fd8952e6fa4907` | `{"in_3": 0.03}` | 5m, 30m, 1h | 12, `format=columns` |
| HARSI (Heikin Ashi RSI Oscillator) | `PUB;vXpifAFCaQQVMY9jzPWNLH3Uzi2ThiVu` | `{"in_1": 5, "in_5": "close", "in_6": 5}` | 5m, 30m, 1h | 4, `format=columns` |
| Standardized PSAR Oscillator [AlgoAlpha] | `PUB;5989bf7ba64845d98e7683d6d9c6fba1` | nessuno (predefiniti) | 5m | 4, `format=columns` |

Se uno `script_id` non viene trovato, cercalo per nome con `search-pine-scripts` e segnala il cambio.

**WMA 60 Conf** — guarda le ultime 12 barre:
- `WMA`, `Zona superiore`, `Zona inferiore`, `Distanza % dalla WMA`
- zona di prossimità (0.03% dalla WMA, la stessa che manda la notifica all'utente), valore 1 quando vero:
  `Prezzo dentro la zona (ogni candela)`, `Prezzo tocca la WMA`,
  `Avvicinamento alla WMA da sotto`, `Avvicinamento alla WMA da sopra`
- riporta sempre, per ogni timeframe, se il prezzo è DENTRO la zona, da che lato ci è arrivato e da quante barre
- segnali (valore 1 sulla barra in cui scattano): `Breakout rialzista/ribassista` (BO),
  `Retest rialzista/ribassista` (RT), `Rigetto rialzista/ribassista` (RJ)
- riporta tipo, direzione e ora di ogni segnale recente; quelli sulle ultime 3 barre chiuse sono "freschi"

**HARSI** — candele Heikin Ashi dell'RSI centrato sullo zero:
- apertura/massimo/minimo/chiusura = `plot_1`…`plot_4`; candela verde se chiusura > apertura, rossa se minore
- `RSI Overlay` = linea RSI
- ipercomprato oltre +20 (estremo +30), ipervenduto sotto -20 (estremo -30)
- conta: colore dell'ultima candela chiusa, da quante candele dura, se è appena uscita da una zona estrema

**PSAR Oscillator** (solo M5):
- `ParabolicSAR` = oscillatore: sopra zero rialzista, sotto zero ribassista; `MA` = sua media
- `Bullish Reversal` / `Bearish Reversal`: valore presente = segnale di inversione su quella barra
- `Regular Bullish` / `Regular Bearish`: valore presente = divergenza

**Non leggibile dal connettore:** "LuxAlgo - Volumetric Order Flow Structure" (blocchi volumetrici e bolle di manipolazione).
La struttura BOS/CHoCH è sostituita dal passo 2. Per i blocchi, usa quelli che l'utente scrive o mostra in uno screenshot;
se non li fornisce, scrivi "blocchi volumetrici: non disponibili" e non inventarli.

## Passo 4 — Candele e notizie

- `get-ohlcv` su `BLACKBULL:XAUUSD`, `format=columns`: `5m` 60 barre, `30m` 40 barre, `1h` 40 barre.
- `get-economic-calendar`: `countries=US`, `min_importance=0`, oggi. Segna gli eventi ad alta importanza
  (CPI, NFP, FOMC, PCE, PIL, discorsi Fed, ISM, vendite al dettaglio).
- Regola: nessun nuovo ingresso da 15 minuti prima a 15 minuti dopo un evento ad alta importanza.

## Passo 5 — Bias (H1 poi M30)

Per ciascun timeframe:

- **Rialzista**: prezzo sopra la WMA 60, pendenza positiva, `structure_dir = 1`.
- **Ribassista**: prezzo sotto la WMA 60, pendenza negativa, `structure_dir = -1`.
- **Neutro**: condizioni miste.

Bias operativo:

- H1 e M30 concordi → si opera SOLO in quella direzione (setup A, B, C).
- H1 e M30 discordi o neutri → solo setup B (sweep di liquidità) e qualità massima "B".

**Filtro DXY** (non genera ingressi, modifica solo la qualità):
- DXY sopra `dxy_wma60_h1` con pendenza positiva = dollaro forte → sfavorevole ai long sull'oro.
- DXY sotto con pendenza negativa = dollaro debole → sfavorevole agli short sull'oro.
- Se il DXY va contro il trade, abbassa la qualità di un grado e dillo.

## Passo 6 — Mappa dei livelli

Ordina sopra e sotto il prezzo, con la distanza in dollari: WMA 60 dei tre timeframe, massimi/minimi di sessione,
livelli giornalieri e settimanali, EQH/EQL di M5, M30 e H1, swing intatti, numeri tondi (ogni 10 $; più importanti 50 $ e 100 $).

- **Confluenza** (marcala con *): livelli entro `0.5 × atr14_m5` l'uno dall'altro. Sono le zone prioritarie.
- Segna i massimi/minimi di sessione già presi e quelli ancora intatti.
- EQH/EQL di M30 e H1 pesano più di quelli di M5.

## Passo 7 — Setup (solo questi tre)

Tolleranza di "tocco" di un livello: `0.5 × atr14_m5`.

### A — Reazione alla WMA 60 (continuazione)

1. Bias H1 e M30 concordi.
2. Il prezzo ritraccia sulla WMA 60 di M30 o H1 (o di M5 se le tre WMA sono allineate nell'ordine del trend).
   "Sulla WMA" significa dentro la zona di prossimità di WMA 60 Conf (`Prezzo dentro la zona` = 1 o `Prezzo tocca la WMA` = 1
   su quel timeframe): per questo setup la zona dell'indicatore sostituisce la tolleranza generica in ATR.
   Finché il prezzo è in zona ma senza RJ/RT, lo stato è "IN FORMAZIONE".
3. Innesco: segnale `Rigetto` (RJ) o `Retest` (RT) di WMA 60 Conf su M5 nella direzione del trend,
   oppure candela M5 chiusa con ombra che tocca la WMA e chiusura dal lato del trend.
4. Conferma: `structure_dir` di M5 nella direzione del trend (BOS o CHoCH a favore entro 3 barre).

Annullato se due barre M5 consecutive chiudono dall'altra parte della WMA.

### B — Rejection su massimo/minimo di sessione o zona EQH/EQL (sweep di liquidità)

1. Il prezzo supera un massimo/minimo di Asia, Londra, New York, del giorno precedente, oppure uno sweep EQH/EQL
   è avvenuto da poco (`*_bars_since_sweep` ≤ 3 su M5, o sweep di una zona M30/H1).
2. Entro 3 barre M5 il prezzo chiude di nuovo dentro il livello (ombra oltre, chiusura dentro).
3. Conferma: CHoCH su M5 (`last_break_type = 2`) nella direzione opposta allo sweep.

Contro il bias H1 è ammesso solo come qualità "B" e con target al primo livello.

### C — Rejection su livello chiave

Stesse regole di rejection e conferma del setup B, sui livelli: `prev_day_high/low/close`, `day_open`, `week_open`,
`prev_week_high/low`, swing H1, numeri tondi da 50/100 $. Solo nella direzione del bias.

### Conferme di momentum (alzano o abbassano la qualità, non sostituiscono le regole sopra)

- **HARSI M5**: per un long, candela che torna verde dopo essere stata sotto -20; per uno short, candela che torna rossa da sopra +20.
  HARSI di M30 nella stessa direzione = conferma più forte.
- **PSAR Oscillator M5**: segnale `Reversal` o divergenza nella direzione del trade, oppure oscillatore che incrocia lo zero a favore.
- Non entrare long con HARSI M5 oltre +30, né short sotto -30 (ingresso in ritardo).

Qualità: **A** = regole del setup + bias concorde + almeno una conferma di momentum + DXY non contrario.
**B** = regole del setup soddisfatte ma manca qualcosa di quanto sopra. Sotto B non è un trade.

### Ingresso, stop, target

- **Ingresso**: alla chiusura della candela di conferma, oppure sul ritracciamento al 50% della candela di rejection.
- **Stop**: oltre l'estremo dell'ombra di rejection/sweep, più un margine di `0.3 × atr14_m5`.
- **Stop massimo**: `2.5 × atr14_m5`. Se serve di più, niente trade.
- **TP1**: primo livello opposto della mappa (WMA 60, swing M5, EQH/EQL, sessione). Al TP1 chiudere metà e stop a pareggio.
- **TP2**: livello di liquidità successivo (EQH/EQL di M30/H1, massimo/minimo di sessione).
- **R:R minimo** verso TP1: 1:1.5. Sotto questa soglia, niente trade.

### Quando NON c'è trade (dillo chiaramente)

- Prezzo lontano da ogni livello (più di `1 × atr14_m5` dal più vicino): indica dove aspettarlo.
- Rejection non ancora confermata: è un "setup in formazione", non un ingresso.
- Finestra notizie (passo 4).
- Dalle 22:45 alle 00:15 ora italiana (chiusura giornaliera, spread larghi).
- `atr14_m5` anomalo rispetto alle ultime ore (mercato fermo o impazzito): segnalalo.

Non forzare mai un ingresso: "nessun trade, aspetto X a Y" è una risposta valida e frequente.

## Passo 8 — Formato della risposta (fisso)

```
XAUUSD — <data> <ora italiana> — prezzo <close> — sessione <Asia/Londra/New York/chiusa>

BIAS: H1 <rialzista/ribassista/neutro> | M30 <...> | operativo: <solo long / solo short / solo sweep>
STRUTTURA: H1 <dir, ultimo BOS/CHoCH a prezzo> | M30 <...> | M5 <...>
WMA 60: H1 <prezzo> (<pendenza>) | M30 <prezzo> (<pendenza>) | M5 <prezzo> (<pendenza>)
ZONA WMA 60: H1 <dentro/fuori, distanza %> | M30 <...> | M5 <...>
SEGNALI WMA 60: <BO/RT/RJ recenti con timeframe e ora, oppure "nessuno">
MOMENTUM: HARSI H1 <colore, valore> | M30 <...> | M5 <...> — PSAR M5 <sopra/sotto zero, segnali>
DXY: <prezzo> <sopra/sotto> WMA 60 H1 (<pendenza>) → <favorevole / contrario / neutro> per <long/short>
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
  Motivo: <2–3 righe: quali regole e conferme sono soddisfatte, con i prezzi>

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
Se il prezzo MT5 differisce da quello di TradingView, riporta la differenza e applicala a ingresso/stop/target.
Se c'è già una posizione aperta, la risposta parte dalla sua gestione (stop, parziali) prima di nuovi setup.
Non inviare, modificare o chiudere MAI un ordine senza una conferma esplicita dell'utente in quel messaggio.

## Aggiornamenti successivi

Se l'utente chiede "aggiorna" nella stessa sessione, riesegui solo la parte M5: passo 1, `liquidity.pine` su 5m,
i tre indicatori su 5m e `get-ohlcv` 5m. Verifica se il setup precedente si è attivato, annullato o è ancora in formazione
e rispondi con lo stesso formato. Riesegui tutto (anche 30m e 1h) se è passata più di un'ora o è cambiata la sessione.
