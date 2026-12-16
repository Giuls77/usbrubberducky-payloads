# Strategie Quantitative Automatizzabili — Python + MetaTrader 5 + Telegram

*Report di ricerca — 16 dicembre 2026*

> **Avvertenza metodologica.** Le metriche riportate (win rate, profit factor, drawdown) provengono dalle fonti citate, non da backtest eseguiti da me. Quasi tutte sono misurate su ETF o futures (QQQ, SPY, GC), non sui CFD del tuo broker: spread, swap overnight, orari delle barre e slippage sono diversi. Dove ho adattato o aggiunto una regola rispetto alla fonte lo segnalo con **[adattamento]**. Nessuna strategia va messa su conto reale prima del protocollo di validazione del §5. Questo documento è ricerca, non consulenza finanziaria.

---

## 0. Sintesi e processo di selezione

### Le 3 strategie selezionate

| # | Strategia | Tipo | Asset / TF | Win rate (fonte) | Profit factor (fonte) | Solidità dell'evidenza |
|---|---|---|---|---|---|---|
| 1 | **IBS + Lower Band Pullback** | Mean reversion | NAS100, US500 — barre giornaliere di sessione cash | 71–77% | 2.1–2.6 | Alta: paper + più repliche indipendenti |
| 2 | **Pairs trading cointegrato su FX** | Statistical arbitrage | AUDUSD/NZDUSD, EURUSD/GBPUSD e altre major — D1 | ~60–65% (stima, vedi nota) | **non documentato** | Media: 2 paper SSRN con walk‑forward, ma riportano Sharpe, non WR/PF |
| 3 | **Volatility‑Contraction Breakout sull'oro** | Breakout con filtro di regime | XAUUSD — setup D1, ingresso intraday | 57.1% | 1.69 | Medio‑alta: 531 trade, regole invariate dal 2016 (10 anni out‑of‑sample), ma fonte singola e commerciale |

Solo la **1** e la **3** hanno win rate > 55% **e** PF > 1.4 documentati. La **2** è inclusa perché è l'unica famiglia realmente decorrelata dalle altre due e ha la base accademica più solida, ma il PF > 1.4 è un'ipotesi da verificare, non un dato.

### Strategie esaminate e scartate

| Candidata | Fonte | Motivo dello scarto |
|---|---|---|
| Opening Range Breakout 5 min (QQQ) | Zarattini & Aziz, SSRN 4416622 | Win rate ~24%, 0.13R medio per trade; una replica indipendente con costi trova ~0.002R. Edge reale ma opposto al profilo richiesto. |
| Intraday momentum "Noise Area" (SPY/ES/NQ) | Zarattini, Aziz, Barbon, SSRN 4824172; replica Quantitativo | Edge statisticamente significativo (p < 0.05), ma win rate 36–39% con payoff ~2:1. Molto sensibile allo slippage; piatta dal 2010 al 2017. |
| London breakout su XAUUSD "68% WR" | PDF anonimo su Scribd | Nessun dato verificabile, nessun autore, nessun codice. |
| Asian range breakout + retest (EURJPY) | Articolo Medium | 56% WR con R:R 1:1 ⇒ PF ≈ 1.27, sotto soglia; parametri scelti sul miglior asset (selection bias dichiarato dall'autore stesso). |
| Donchian breakout su oro (D1) | Substack | Win rate 40%, ~4 trade/anno: campione troppo piccolo. |
| RSI(2) su singole azioni S&P 500 | SetupAlpha (RealTest, 2015–2025) | WR 61% ma PF solo 1.26 con costi realistici. Utile come controllo: l'edge è più debole sulle azioni che sugli indici. |
| Night scalper / mean reversion sessione asiatica | Blog di vendor EA | Solo materiale commerciale; edge interamente dipendente da spread raw; nessun backtest indipendente. |
| Griglie e martingale | — | Escluse a priori (nessuno stop, rischio di rovina). |

**Nota sul compromesso win rate / payoff.** Win rate alto e PF alto insieme si trovano quasi solo nella mean reversion, che paga con perdite rare ma grandi (coda sinistra). I breakout seri hanno quasi sempre win rate < 45%. La strategia 3 è un'eccezione perché esce a tempo (fine giornata) invece che su stop stretto.

---

## 1. Strategia 1 — IBS + Lower Band Pullback (Mean Reversion su indici)

### 1.1 Nome, tipologia, asset e timeframe

- **Tipologia:** mean reversion di breve periodo, long‑only (short opzionale e meno supportato).
- **Asset:** NAS100 (principale), US500 (secondario). US30 solo dopo backtest dedicato.
- **Timeframe:** barre giornaliere **della sessione cash USA** (09:30–16:00 New York), ricostruite da barre M5/M15. Durata media del trade: 2–5 giorni. Esposizione a mercato: ~12–20% del tempo.

### 1.2 Razionale matematico/statistico

- Gli indici azionari mostrano autocorrelazione negativa dei rendimenti giornalieri: Pagonidis (2013) misura un rendimento medio del giorno successivo di **+0.35%** quando IBS < 0.20 e **−0.13%** quando IBS > 0.80, effetto presente dagli anni '90 e confermato su dati recenti da un paper arXiv del 2023.
- **Perché esiste:** chi vende in chiusura dopo più giorni di ribasso (stop, margin call, ribilanciamenti, de‑risking) paga un premio di liquidità a chi compra. Il premio è maggiore quando la chiusura è vicina al minimo di giornata (IBS basso) e il prezzo è già lontano dai massimi recenti (banda inferiore).
- **Perché il win rate è alto:** l'uscita è una condizione facile da raggiungere (una chiusura sopra il massimo del giorno prima) e gli indici hanno drift positivo. Il prezzo da pagare è che le perdite, quando arrivano, sono più grandi del guadagno medio.
- **Robustezza all'overfitting:** tre parametri in tutto (10, 25, 2.5 + soglia IBS), effetto replicato da autori diversi con indicatori diversi (IBS, RSI(2), RSI(3), Williams %R) che misurano la stessa cosa. Un confronto controllato su 7 oscillatori mette IBS al primo posto per profitto netto e Sharpe.

### 1.3 Regole esatte

**Costruzione dei dati [adattamento critico].** Le barre D1 di un CFD su indice coprono ~23 ore e non coincidono con le barre degli ETF usate nelle fonti. Vanno costruite barre sintetiche: per ogni giorno, `O/H/L/C` = aggregazione delle barre M5 tra 09:30 e 16:00 America/New_York.

**Indicatori** (su barre di sessione, `t` = giorno appena chiuso):

```
IBS_t        = (C_t − L_t) / max(H_t − L_t, ε)
RangeMedio_t = media(H − L, 25 giorni)
BandaInf_t   = max(H, 10 giorni) − 2.5 × RangeMedio_t
BandaSup_t   = min(L, 10 giorni) + 2.5 × RangeMedio_t
SMA200_t     = media(C, 200 giorni)
ATR14_t      = ATR di Wilder a 14 giorni
```

**Filtri:**

| Filtro | Regola |
|---|---|
| Regime | Long solo se `C_t > SMA200_t` |
| Orario | Valutazione del segnale alle 16:00 NY; ordine inviato entro 16:05 NY |
| Spread | `(ask − bid) ≤ 1.5 ×` mediana dello spread delle ultime 20 sedute alla stessa ora; altrimenti riprova ogni 30 s fino alle 16:15, poi rinuncia |
| Posizioni | Max 1 posizione per simbolo; max 2 totali |
| Volatilità estrema **[adattamento]** | Nessun nuovo ingresso se `ATR14_t / C_t` > 95° percentile degli ultimi 500 giorni |

**Trigger di ingresso:**

- **Long:** `C_t < BandaInf_t` **e** `IBS_t < 0.3` **e** filtro di regime vero → BUY a mercato.
- **Short (opzionale, disattivato di default):** `C_t < SMA200_t` **e** `C_t > BandaSup_t` **e** `IBS_t > 0.7` → SELL a mercato. La fonte lo implementa comprando l'ETF inverso in mercato orso; il lato short è strutturalmente più debole per via del drift positivo degli indici.

**Variante documentata del trigger (per test A/B):** `RSI(2)_t < 10` al posto della coppia banda + IBS.

**Uscite:**

| Uscita | Regola |
|---|---|
| Take profit dinamico | Long: chiudi alla prima chiusura di sessione con `C_t > H_{t−1}`. Short: `C_t < L_{t−1}`. |
| Stop di regime | Chiudi se `C_t < SMA200_t` (long). |
| Time stop **[adattamento]** | Chiudi dopo 10 sedute. |
| Stop loss catastrofico **[adattamento]** | `SL = prezzo_ingresso − 3.0 × ATR14` inviato al server insieme all'ordine. Serve per il sizing e per i gap, non per "tagliare" il trade. |
| Trailing stop | **Non usato.** L'autore della fonte ha testato gli stop stretti: tagliano i vincenti quanto i perdenti e peggiorano il risultato. Vale lo stesso per i trailing. |

**Money management:**

```
perdita_per_lotto = |order_calc_profit(BUY, simbolo, 1.0, ingresso, SL)|
lotti = floor( (equity × r) / perdita_per_lotto / volume_step ) × volume_step
r = 0.75% (range consigliato 0.5–1.0%)
```

Vincoli: `volume_min ≤ lotti ≤ volume_max`; se `lotti < volume_min` il trade viene saltato e notificato.

### 1.4 Metriche attese e rischi

| Metrica | Valore dalle fonti | Note |
|---|---|---|
| Win rate | 71% (RSI(2) su QQQ, 321 trade) – 77% (RSI(3) su SPY, 388 trade) | Uscita su chiusura > massimo precedente |
| Profit factor | 2.1 – 2.6 | Senza stop; con SL a 3×ATR atteso leggermente inferiore |
| Guadagno medio/trade | 0.8–0.9% | Sul nozionale |
| Sharpe (banda + IBS su QQQ, 1999–2024) | 1.83 base; 2.11 con uscita sotto SMA; 2.25 con filtro di regime | Dati giornalieri ETF |
| Max drawdown | −20% / −25% base; −11.7% con filtro di regime | Con 100% del capitale per trade |
| Payoff implicito | vincita media ≈ 0.9 × perdita media | Da WR 70% e PF 2.1 |

Con rischio dello 0.75% su stop a 3×ATR l'esposizione nozionale è molto inferiore al 100% usato nelle fonti: drawdown e rendimenti scalano di conseguenza.

**Quando soffre:**

- **Crolli a cascata** (2008, marzo 2020, 2022): ogni rimbalzo fallisce. Mitigazioni: filtro SMA200, filtro di volatilità estrema, stop a 3×ATR, limite di 2 posizioni.
- **Decadimento dell'edge:** Kinlay segnala un possibile indebolimento dell'effetto IBS dopo il 2013 (non confermato al 99%); sulle singole azioni il PF 2015–2025 è 1.2–1.4. Mitigazione: monitorare il PF mobile sugli ultimi 50 trade e sospendere sotto 1.1.
- **Costi CFD:** lo swap long sugli indici erode il guadagno medio. Verificare `symbol_info().swap_long` e includerlo nel backtest.
- **Rischio di esecuzione:** il segnale si conosce solo alla chiusura cash; alle 16:00 NY il CFD segue il future con spread normale, ma alle 17:00 NY c'è la pausa giornaliera. Mai inviare ordini tra le 16:55 e le 18:05 NY.

### 1.5 Architettura specifica

**Dati MT5:** `copy_rates_range(simbolo, TIMEFRAME_M5, ...)` per ~320 giorni (serve SMA200) → conversione dell'ora server in New York → resample a barre di sessione. Spread live da `symbol_info_tick()`.

```python
class IbsPullback(Strategy):
    magic = 1001
    schedule = "16:00 America/New_York, lun-ven"

    def on_schedule(self):
        bars = self.data.session_bars(self.symbol, "09:30", "16:00", days=320)
        if bars.index[-1].date() != today_ny():
            return self.notify("Barra di sessione incompleta: salto")   # festivi, mezze sedute
        ind = compute_indicators(bars)             # IBS, bande, SMA200, ATR14
        pos = self.broker.position(self.symbol, self.magic)

        if pos:
            held = sessions_since(pos.time, bars)
            if (ind.close > ind.prev_high) or (ind.close < ind.sma200) or held >= 10:
                self.broker.close(pos, reason="exit rule")
            return

        if self.state.halted or not spread_ok(self.symbol):
            return
        if ind.close > ind.sma200 and ind.close < ind.lower_band and ind.ibs < 0.3 \
           and ind.atr_pct < ind.atr_pct_p95:
            entry = self.broker.ask(self.symbol)
            sl = entry - 3.0 * ind.atr14
            lots = self.risk.size(self.symbol, entry, sl, risk_pct=0.0075)
            self.broker.market_buy(self.symbol, lots, sl=sl, magic=self.magic)
```

Notifica Telegram a ogni valutazione (anche "nessun segnale"), con grafico delle ultime 40 barre di sessione, banda inferiore e valore IBS.

### 1.6 Fonti

- Pagonidis, A. S. (2013), *The IBS Effect: Mean Reversion in Equity ETFs* — https://www.naaim.org/wp-content/uploads/2014/04/00V_Alexander_Pagonidis_The-IBS-Effect-Mean-Reversion-in-Equity-ETFs-1.pdf
- *Using Internal Bar Strength as a Key Indicator for Trading Country ETFs* (2023) — https://arxiv.org/pdf/2306.12434
- Quantitativo, *A Mean Reversion Strategy with 2.11 Sharpe* (regole banda + IBS, varianti e drawdown) — https://www.quantitativo.com/p/a-mean-reversion-strategy-with-211
- Quantified Strategies, *12 RSI Trading Strategies: Backtested Rules and Results* — https://quantifiedstrategies.substack.com/p/rsi-trading-strategies-backtested-rules
- SetupAlpha, *7 Mean‑Reversion Indicators Ranked in RealTest* (confronto controllato con costi) — https://setupalpha.com/blogs/learn/realtest-7-mean-reversion-indicators-compared-rsi2-ibs-williams-r-code
- Jonathan Kinlay, *The Internal Bar Strength Indicator* (possibile decadimento post‑2013) — https://jonathankinlay.com/2019/07/the-internal-bar-strength-indicator/
- Cesar Alvarez, *Internal Bar Strength for Mean Reversion* — https://alvarezquanttrading.com/blog/internal-bar-strength-for-mean-reversion/
- r/algotrading, *Backtest Results for Connors RSI2 Strategy* — https://www.reddit.com/r/algotrading/comments/1fm5lfj/backtest_results_for_connors_rsi2_strategy/

---

## 2. Strategia 2 — Pairs Trading cointegrato su Forex (Statistical Arbitrage)

### 2.1 Nome, tipologia, asset e timeframe

- **Tipologia:** statistical arbitrage market‑neutral su spread cointegrato.
- **Asset:** universo delle 7 major contro USD (EUR, GBP, AUD, NZD, CAD, CHF, JPY — tutte espresse con USD come denominatore comune) ⇒ 21 coppie candidate. Le più stabili per fondamentali comuni: **AUDUSD/NZDUSD** ed **EURUSD/GBPUSD**.
- **Timeframe:** D1. Durata media del trade: da giorni a 2–3 settimane.

### 2.2 Razionale matematico/statistico

- Due serie I(1) sono **cointegrate** se esiste β tale che `s_t = y_t − β·x_t` è stazionaria. Lo spread si comporta allora come un processo di Ornstein‑Uhlenbeck: `ds = −θ(s − μ)dt + σdW`, con tempo di dimezzamento `ln(2)/θ`.
- **Perché esiste:** economie con ciclo delle materie prime, partner commerciali e politica monetaria simili (Australia/Nuova Zelanda, Eurozona/UK) hanno valute legate da un equilibrio di lungo periodo; le deviazioni nascono da flussi temporanei e vengono riassorbite.
- **Evidenza:** Lemishko, Landi e Caicedo‑Llano (SSRN 4771108) testano le 7 major su 2007–2025 con finestre mobili 257/21 giorni: il filtro di cointegrazione Engle‑Granger batte la regola "trada sempre" su Sharpe, Sortino e Calmar a ogni soglia di z‑score, anche con costi fino a 5 bp. Il paper successivo (SSRN 5068086) applica walk‑forward optimization e riduce i drawdown.
- **Perché il win rate tende a essere alto:** si esce al ritorno alla media, evento più probabile della divergenza fino allo stop. Sulle azioni USA, Rad, Low e Faff (2016) misurano ~61–62% di trade che convergono.
- **Robustezza:** la selezione delle coppie è interamente out‑of‑sample (stima su 257 giorni, trading sui 21 successivi), e la classifica dei risultati non cambia con i costi.

### 2.3 Regole esatte

**Ciclo di ricalibrazione** (ogni 21 giorni di borsa, per ogni coppia `(y, x)`), su `ln` dei prezzi di chiusura D1 degli ultimi 257 giorni:

```
1. OLS:            ln(y_t) = α + β·ln(x_t) + u_t
2. Engle‑Granger:  test ADF sui residui u_t → p‑value
3. Half‑life:      Δu_t = λ·u_{t−1} + ε_t  →  HL = −ln(2) / λ
4. Parametri:      μ = media(u),  σ = dev.std(u)
```

La coppia è **attiva** per i 21 giorni successivi solo se:

| Filtro | Regola |
|---|---|
| Cointegrazione | p‑value Engle‑Granger < 0.05 |
| Velocità di ritorno **[adattamento]** | 2 ≤ HL ≤ 30 giorni |
| Hedge ratio sensato **[adattamento]** | 0.3 ≤ β ≤ 3.0 |
| Spread | Spread di ciascuna gamba ≤ 1.5 × mediana a 20 giorni |
| Orario | Segnale sulla barra D1 chiusa; esecuzione almeno 60 min dopo il rollover delle 17:00 NY |
| Concorrenza | Max 3 coppie aperte; ogni valuta in una sola coppia aperta |

**Segnale giornaliero** (con α, β, μ, σ congelati dall'ultima calibrazione):

```
s_t = ln(y_t) − α − β·ln(x_t)
z_t = (s_t − μ) / σ
```

**Trigger:**

- **Long spread:** `z_t ≤ −2.0` → BUY `y`, SELL `x`.
- **Short spread:** `z_t ≥ +2.0` → SELL `y`, BUY `x`.

Il paper testa ±1, ±2, ±3: il vantaggio di Sharpe maggiore è a ±1, ma ±2 riduce il numero di trade e il peso dei costi. Soglia da confermare con walk‑forward.

**Uscite:**

| Uscita | Regola |
|---|---|
| Take profit dinamico | `z_t` attraversa 0 (ritorno alla media) |
| Stop di divergenza **[adattamento]** | `|z_t| ≥ 4.0` |
| Time stop **[adattamento]** | `giorni_in_posizione ≥ 2 × HL` |
| Stop strutturale | Alla ricalibrazione la coppia perde la cointegrazione (p ≥ 0.05) → chiudi alla prima barra |
| Stop lato server **[adattamento]** | Su ogni gamba un SL molto largo (5 × ATR14 D1) come sola protezione da disconnessione. Lo stop vero è sullo z‑score, gestito dal bot. |
| Trailing **[adattamento, opzionale]** | Dopo che `|z|` è rientrato sotto 1.0, lo stop di divergenza passa da 4.0 al livello di ingresso (±2.0): breakeven sullo spread |

**Money management.** Lo spread è in log‑prezzi, quindi una variazione Δs equivale a un rendimento sul nozionale della gamba `y`:

```
perdita_allo_stop  = (4.0 − 2.0) × σ          (in rendimento logaritmico)
nozionale_y        = (equity × r) / perdita_allo_stop
nozionale_x        = β × nozionale_y
lotti_y            = nozionale_y / (contract_size × prezzo_y_in_valuta_conto)
lotti_x            = nozionale_x / (contract_size × prezzo_x_in_valuta_conto)
r = 0.5% per coppia
```

Arrotondare i lotti al `volume_step`; se l'arrotondamento altera il rapporto tra le gambe di oltre il 10% il trade viene saltato.

### 2.4 Metriche attese e rischi

| Metrica | Valore | Fonte / stato |
|---|---|---|
| Sharpe, Sortino, Calmar | Superiori al benchmark a ogni soglia, 2007–2025, costi 2–5 bp | SSRN 4771108 (i valori puntuali sono nel PDF) |
| Win rate | ~60–65% | **Stima** per analogia con la letteratura azionaria; il paper FX non lo riporta |
| Profit factor | 1.2–1.6 | **Ipotesi da verificare** — non documentato |
| Payoff | ~0.7–1.0 | Ingresso a 2σ, target a 0, stop a 4σ: distanze uguali, ma il time stop accorcia i vincenti |

**Quando soffre:**

- **Rottura della cointegrazione** per divergenza delle banche centrali o shock idiosincratici (Brexit per EUR/GBP). È il rischio principale: lo spread non torna più. Mitigazioni: ri‑test ogni 21 giorni, stop a 4σ, time stop.
- **Regimi di trend dello spread:** z resta a lungo tra 2 e 4 → swap accumulato su due gambe. Verificare `swap_long`/`swap_short` e scartare le coppie con carry netto molto negativo.
- **Falsi positivi statistici:** con 21 coppie testate al 5% ci si aspetta ~1 coppia "cointegrata" per puro caso. Mitigazioni: filtro half‑life, preferenza per coppie con legame economico, oppure soglia p < 0.01.
- **Rischio di gamba singola:** una gamba eseguita e l'altra rifiutata lascia un'esposizione direzionale non voluta (gestito in §2.5).

### 2.5 Architettura specifica

**Dati MT5:** `copy_rates_from_pos(simbolo, TIMEFRAME_D1, 1, 260)` per ogni major (la barra 0 è quella in formazione, va esclusa). Test con `statsmodels.tsa.stattools.coint` e `adfuller`.

```python
class FxPairs(Strategy):
    magic_base = 2000                       # magic = 2000 + indice della coppia
    schedule = "18:05 America/New_York, lun-ven"

    def on_schedule(self):
        closes = self.data.daily_closes(MAJORS, n=260)          # DataFrame di ln(prezzi)
        if self.state.days_since_calibration >= 21:
            self.state.models = {p: calibrate(closes[p[0]], closes[p[1]]) for p in PAIRS}
            self.state.days_since_calibration = 0
            self.notify_calibration_report()                    # tabella p-value / HL / β

        for pair, m in self.state.models.items():
            y, x = pair
            z = (closes[y].iloc[-1] - m.alpha - m.beta * closes[x].iloc[-1] - m.mu) / m.sigma
            legs = self.broker.positions(magic=self.magic_of(pair))

            if legs:
                side = self.state.side[pair]                    # +1 long spread, −1 short spread
                stop_z = self.state.stop_z[pair]                # 4.0, poi 2.0 dopo il trailing
                if abs(z) < 1.0:
                    self.state.stop_z[pair] = 2.0
                if (side * z >= 0) or (abs(z) >= stop_z) \
                   or self.state.days_held[pair] >= 2 * m.half_life or not m.active:
                    self.close_pair(pair)
                continue

            if not m.active or self.state.halted or not self.capacity_ok(pair):
                continue
            if abs(z) >= 2.0 and spread_ok(y) and spread_ok(x):
                self.open_pair(pair, side=-1 if z > 0 else +1, model=m)

    def open_pair(self, pair, side, model):
        lots_y, lots_x = self.risk.size_pair(pair, model, risk_pct=0.005)
        r1 = self.broker.market(pair[0], side, lots_y, magic=self.magic_of(pair))
        if not r1.ok:
            return self.notify(f"Gamba 1 rifiutata: {r1.comment}")
        r2 = self.broker.market(pair[1], -side, lots_x, magic=self.magic_of(pair))
        if not r2.ok:                                           # rollback atomico
            self.broker.close(r1.position)
            self.notify(f"⚠️ Gamba 2 rifiutata ({r2.comment}): gamba 1 chiusa")
```

Il comando `/status` mostra per ogni coppia attiva: z corrente, β, half‑life, giorni in posizione, P&L combinato delle due gambe.

### 2.6 Fonti

- Lemishko, Landi, Caicedo‑Llano, *Cointegration‑Based Strategies in Forex Pairs Trading* — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4771108
- Landi, Lemishko, *Real‑World Viability of Cointegration‑Based Forex Pairs Trading Strategy with Walk‑Forward Optimization* — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5068086
- Gatev, Goetzmann, Rouwenhorst (2006), *Pairs Trading: Performance of a Relative‑Value Arbitrage Rule*, Review of Financial Studies 19(3)
- Rad, Low, Faff (2016), *The profitability of pairs trading strategies: distance, cointegration and copula methods* — https://pure.bond.edu.au/ws/portalfiles/portal/36339487/AM_The_profitability_of_pairs_trading_strategies.pdf
- Ernest Chan, *When cointegration of a pair breaks down* (half‑life OU, USDCAD vs AUDUSD) — http://epchan.blogspot.com/2011/06/when-cointegration-of-pair-breaks-down.html
- QuantInsti, *Pairs Trading Basics* (spread logaritmico, z‑score) — https://blog.quantinsti.com/pairs-trading-basics/
- Repo di riferimento: https://github.com/pandeyyyy/Pairs_Tradind_and_CoIntegration_Strategy

---

## 3. Strategia 3 — Volatility‑Contraction Breakout sull'oro

### 3.1 Nome, tipologia, asset e timeframe

- **Tipologia:** breakout da contrazione di volatilità con filtro di trend, long‑only. Discende dall'Opening Range Breakout di Toby Crabel (ingresso a una distanza fissa, lo "stretch", dal riferimento di prezzo dopo una giornata compressa).
- **Asset:** XAUUSD.
- **Timeframe:** setup su D1; ingresso tramite ordine stop pendente valido per la sola giornata successiva; uscita a fine giornata. Frequenza: ~21 trade/anno nella fonte.

### 3.2 Razionale matematico/statistico

- **Clustering della volatilità:** la volatilità è autocorrelata e ciclica; a giornate di range compresso seguono con frequenza superiore al caso giornate di espansione (stesso principio di NR4/NR7 e dello squeeze di Bollinger).
- **Persistenza direzionale dell'oro:** l'oro è uno degli asset con trend più persistenti; un'espansione che parte nella direzione del micro‑trend (prezzo sopra la media a 5 giorni) tende a proseguire fino a fine giornata.
- **Perché il win rate supera il 55% pur essendo un breakout:** non c'è uno stop stretto che trasformi il rumore in perdite; si entra solo se il mercato dimostra la direzione (ordine stop) e si esce a tempo. Il payoff implicito è ~1.27 (da WR 57.1% e PF 1.69).
- **Robustezza:** tre condizioni semplici, parametri non ottimizzati finemente (39 giorni ≈ due mesi, media a 5 giorni), 531 trade, regole dichiarate invariate dal 2016 con dieci anni di trading in tempo reale successivi.

### 3.3 Regole esatte

**Allineamento delle barre [adattamento critico].** Il setup della fonte usa barre giornaliere del future GC (sessione 18:00→17:00 New York). Le barre D1 del broker coincidono solo se l'ora server è GMT+2/+3 (mezzanotte server = 17:00 NY). In caso contrario vanno ricostruite da H1.

**Indicatori** sulla barra D1 appena chiusa `t`:

```
Range_t  = H_t − L_t
ATR39_t  = ATR di Wilder a 39 giorni
SMA5_t   = media(C, 5 giorni)
```

**Condizioni di setup** (tutte vere alla chiusura di `t`):

| Condizione | Regola |
|---|---|
| Giornata laterale | `L_{t−1} < C_t < H_{t−1}` (chiusura dentro il range del giorno precedente) |
| Contrazione | `Range_t < ATR39_t` |
| Micro‑trend | `C_t > SMA5_t` |

**Filtri operativi [adattamento]:**

| Filtro | Regola |
|---|---|
| Orario di piazzamento | Dopo la riapertura delle 18:00 NY, quando lo spread è ≤ 1.5 × mediana a 20 giorni (tipicamente entro 18:30) |
| Spread massimo | Nessun ordine se lo spread supera il 5% di `k × ATR39` |
| Finestra | Niente ordini il venerdì se l'uscita cadrebbe oltre la chiusura settimanale |
| Notizie (da testare A/B) | Opzione per saltare i giorni di FOMC/NFP/CPI. La fonte non li filtra, e le giornate di notizia possono essere proprio quelle di espansione |

**Trigger di ingresso:**

- **Long:** ordine **BUY STOP** a `Ingresso = C_t + k × ATR39_t`, scadenza a fine giornata `t+1`. Se non viene toccato, nessun trade.
- **Parametro `k`:** la fonte non lo pubblica ("a little bit", calcolato con l'ATR). **[adattamento]** Valore iniziale `k = 0.3`; va verificato che il risultato sia stabile su tutto l'intervallo 0.2–0.6 (plateau, non picco). Mark Fisher usa uno stretch del 20% dell'ATR a 30 giorni, coerente con il limite inferiore.
- **Short (disattivato di default):** speculare (`C_t < SMA5_t`, SELL STOP a `C_t − k × ATR39_t`). La fonte è long‑only e l'oro ha drift positivo: attivare solo se il backtest proprio dà PF > 1.3 sul lato short isolato.

**Uscite:**

| Uscita | Regola |
|---|---|
| Uscita a tempo (principale) | Chiusura a mercato alle 16:55 NY del giorno di ingresso, prima della pausa giornaliera. Variante della fonte da testare: uscita alla riapertura della sessione successiva (tenuta media 1.5 giorni) |
| Stop loss **[adattamento]** | `SL = Ingresso − 1.5 × ATR39_t`, lato server. La fonte non usa stop: questo è volutamente largo (~1.5 range giornalieri) per intervenire solo sugli eventi estremi |
| Take profit | Nessun TP fisso: il profitto è la distanza percorsa fino all'uscita a tempo |
| Trailing stop **[adattamento, opzionale]** | Quando il prezzo raggiunge `Ingresso + 1.0 × ATR39`, SL spostato a `Ingresso`; oltre, `SL = max(SL, massimo_intraday − 1.0 × ATR39)`. Da confrontare con la versione senza trailing: può ridurre il PF |

**Money management:**

```
perdita_per_lotto = |order_calc_profit(BUY, "XAUUSD", 1.0, Ingresso, SL)|
lotti = floor( (equity × r) / perdita_per_lotto / volume_step ) × volume_step
r = 0.75% (range 0.5–1.0%)
```

La fonte usa il 7% di rischio per trade senza stop: livello non replicabile in modo responsabile.

### 3.4 Metriche attese e rischi

| Metrica | Valore | Fonte |
|---|---|---|
| Win rate | 57.1% | Future GC, 2001–2026, 531 trade |
| Profit factor | 1.69 | Con commissioni e slippage (10 $/contratto) |
| Max drawdown | −19.6% | Con rischio 7% per trade e capitalizzazione composta |
| Payoff implicito | ~1.27 | — |
| Out‑of‑sample | 2016–2026 | Sviluppo su 2001–2015 |

**Limiti dell'evidenza:** fonte unica, che vende il codice (incentivo commerciale); le statistiche pubblicate sono della versione "uscita alla sessione successiva", non della versione intraday; `k` non è pubblicato; il periodo coincide con un forte mercato toro dell'oro, che favorisce una strategia long‑only.

**Quando soffre:**

- **Falsi breakout in fasi laterali prolungate** (es. 2013–2018): l'ordine viene eseguito e il prezzo rientra. Mitigazioni: filtro SMA5, uscita a tempo; opzionale filtro `C_t > SMA200` D1.
- **Mercato orso dell'oro:** una long‑only perde il vento a favore.
- **Costi su CFD:** lo spread di XAUUSD si allarga alla riapertura e sulle notizie; un buy stop può essere eseguito con slippage in un picco. Mitigazione: filtro spread, monitoraggio dello slippage medio (alert se > 10% di `k × ATR39`).
- **Frequenza bassa:** ~2 trade al mese; servono anni per giudicarla dal vivo.

### 3.5 Architettura specifica

**Dati MT5:** `copy_rates_from_pos("XAUUSD", TIMEFRAME_D1, 1, 60)`; verifica dell'allineamento con `symbol_info_tick().time` rispetto a UTC. Ordine pendente con `TRADE_ACTION_PENDING` / `ORDER_TYPE_BUY_STOP` e `type_time = ORDER_TIME_SPECIFIED`.

```python
class GoldVCB(Strategy):
    magic = 3001
    K, SL_MULT = 0.3, 1.5

    @scheduled("18:10 America/New_York, dom-gio")          # dopo la riapertura
    def place(self):
        d = self.data.daily_bars("XAUUSD", n=60)           # solo barre chiuse
        t, p = d.iloc[-1], d.iloc[-2]
        atr39, sma5 = atr(d, 39).iloc[-1], d.close.tail(5).mean()
        setup = (p.low < t.close < p.high) and ((t.high - t.low) < atr39) and (t.close > sma5)
        if not setup or self.state.halted:
            return self.notify(f"XAU nessun setup (inside={p.low < t.close < p.high}, "
                               f"range/ATR={(t.high - t.low) / atr39:.2f})")
        self.wait_until(lambda: spread_ok("XAUUSD"), timeout_min=30)
        entry = t.close + self.K * atr39
        if entry <= self.broker.ask("XAUUSD") + self.broker.stops_level("XAUUSD"):
            return self.notify("XAU: prezzo già oltre l'ingresso, salto")
        sl = entry - self.SL_MULT * atr39
        lots = self.risk.size("XAUUSD", entry, sl, risk_pct=0.0075)
        self.broker.buy_stop("XAUUSD", lots, entry, sl=sl, magic=self.magic,
                             expiration=ny_time("16:50", next_day=True))
        self.state.atr39 = atr39

    @scheduled("ogni 60 s")
    def manage(self):                                      # solo se il trailing è attivo
        pos = self.broker.position("XAUUSD", self.magic)
        if pos and self.cfg.trailing:
            hi = self.data.high_since("XAUUSD", pos.time)
            if hi >= pos.price_open + self.state.atr39:
                new_sl = max(pos.sl, pos.price_open, hi - self.state.atr39)
                if new_sl > pos.sl:
                    self.broker.modify_sl(pos, new_sl)

    @scheduled("16:55 America/New_York, lun-ven")
    def flat(self):
        self.broker.cancel_pending("XAUUSD", self.magic)
        pos = self.broker.position("XAUUSD", self.magic)
        if pos:
            self.broker.close(pos, reason="time exit")
```

### 3.6 Fonti

- RelaxedTrader, *An Opening Range Breakout Strategy for Day Trading Gold* (regole e statistiche) — https://relaxedtrader.com/opening-range-breakout/
- RelaxedTrader, *Gold Trading Strategies I've Actually Tested* (confronto con trend following e anomalia del weekend) — https://relaxedtrader.com/gold-trading-strategies/
- Toby Crabel (1990), *Day Trading with Short Term Price Patterns and Opening Range Breakout*
- StockCharts ChartSchool, *Narrow Range Day NR7* — https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7
- Trade2Win, *Opening Range Breakout Intraday System* (discussione su stretch come % dell'ATR) — https://www.trade2win.com/threads/opening-range-breakout-intraday-system.60886/
- QuantInsti, *Opening Range Breakout: Behind the 1484% Backtest* (lettura critica degli ORB intraday) — https://www.quantinsti.com/articles/opening-range-breakout-strategy/

---

## 4. Architettura tecnica comune (Python + MT5 + Telegram)

### 4.1 Verifica di fattibilità con il pacchetto `MetaTrader5`

| Esigenza | Funzione | Note |
|---|---|---|
| Candele OHLCV | `copy_rates_from_pos`, `copy_rates_range` | Restituisce `time, open, high, low, close, tick_volume, spread, real_volume`; `None` in caso di errore → controllare `last_error()` |
| Tick volume | campo `tick_volume` | `real_volume` è quasi sempre 0 su CFD e FX |
| Spread in tempo reale | `symbol_info_tick()` → `ask − bid` | Il campo `spread` delle candele è storico, in punti |
| Specifiche simbolo | `symbol_info()` | `point`, `volume_min/step/max`, `trade_stops_level`, `filling_mode`, `swap_long/short`, `trade_contract_size` |
| Rischio in valuta di conto | `order_calc_profit()` | Evita di gestire a mano la conversione valutaria |
| Ordini | `order_send()` | Mercato: `TRADE_ACTION_DEAL`; pendenti: `TRADE_ACTION_PENDING`; modifica SL: `TRADE_ACTION_SLTP` |
| Posizioni e storico | `positions_get()`, `orders_get()`, `history_deals_get()` | Filtrare per `magic` |
| Stato connessione | `terminal_info().connected`, `account_info()` | — |
| Screenshot del grafico | **non disponibile** | `ChartScreenShot` esiste solo in MQL5. Soluzione: disegnare il grafico con `mplfinance` e inviarlo con `send_photo` |

**Vincoli da conoscere:**

- Il pacchetto funziona **solo su Windows** con il terminale MT5 installato e avviato (VPS Windows per l'operatività 24/5).
- Gli orari delle candele sono in **ora del server del broker**, non UTC. L'offset si ricava da `symbol_info_tick().time − ora UTC`, arrotondato all'ora, e cambia con l'ora legale.
- Le chiamate sono **sincrone e non thread‑safe**: vanno serializzate su un unico thread.
- I nomi dei simboli variano per broker (`NAS100`, `USTEC`, `US100.cash`, `XAUUSD.r`…): mappatura in configurazione.

### 4.2 Librerie

```
MetaTrader5            # API ufficiale del terminale
pandas, numpy          # dati e indicatori
statsmodels            # coint, adfuller, OLS (strategia 2)
python-telegram-bot    # v20+ asincrona, con JobQueue
mplfinance             # grafici da inviare su Telegram
tzdata                 # fusi orari su Windows (zoneinfo)
pydantic / pyyaml      # configurazione validata
```

`pandas_ta` e `ta-lib` sono facoltativi: gli indicatori usati qui (SMA, ATR di Wilder, IBS, RSI, z‑score) sono poche righe di pandas e scriverli in proprio elimina una dipendenza e ogni dubbio sulla formula.

### 4.3 Struttura dei moduli

```
bot/
├── config.yaml            # simboli, rischio, orari, chat_id autorizzati
├── main.py                # avvio, scheduler, ciclo di vita
├── mt5_client.py          # connessione, riconnessione, dati, ordini (unico punto di accesso a MT5)
├── data.py                # barre di sessione, resample, conversione fusi orari
├── indicators.py          # sma, atr_wilder, ibs, rsi, zscore, half_life
├── risk.py                # sizing, limiti giornalieri, kill switch
├── state.py               # persistenza su SQLite (stato strategie, modelli pairs, flag halted)
├── charts.py              # mplfinance → PNG in memoria
├── telegram_bot.py        # comandi, notifiche, autorizzazione
└── strategies/
    ├── base.py            # classe Strategy: schedule, notify, accesso a broker/data/risk/state
    ├── ibs_pullback.py    # strategia 1 (magic 1001)
    ├── fx_pairs.py        # strategia 2 (magic 2000+)
    └── gold_vcb.py        # strategia 3 (magic 3001)
```

### 4.4 Connessione MT5 e gestione degli errori

```python
import MetaTrader5 as mt5, time, threading

class MT5Client:
    RETRYABLE = {mt5.TRADE_RETCODE_REQUOTE, mt5.TRADE_RETCODE_PRICE_CHANGED,
                 mt5.TRADE_RETCODE_PRICE_OFF, mt5.TRADE_RETCODE_CONNECTION,
                 mt5.TRADE_RETCODE_TIMEOUT}

    def __init__(self, cfg, alert):
        self.cfg, self.alert, self.lock = cfg, alert, threading.RLock()

    def connect(self):
        for attempt in range(1, 11):
            if mt5.initialize(path=self.cfg.path, login=self.cfg.login,
                              password=self.cfg.password, server=self.cfg.server):
                return True
            err = mt5.last_error()
            mt5.shutdown()
            time.sleep(min(2 ** attempt, 300))             # backoff esponenziale, max 5 min
        self.alert(f"🚨 MT5 non raggiungibile dopo 10 tentativi: {err}")
        return False

    def ensure(self):
        with self.lock:
            ti = mt5.terminal_info()
            if ti is None or not ti.connected:
                self.alert("⚠️ Connessione MT5 persa: riconnessione…")
                mt5.shutdown()
                ok = self.connect()
                if ok: self.alert("✅ MT5 riconnesso")
                return ok
            return True

    def rates(self, symbol, timeframe, start_pos, count):
        with self.lock:
            if not self.ensure(): raise ConnectionError("MT5 offline")
            mt5.symbol_select(symbol, True)
            r = mt5.copy_rates_from_pos(symbol, timeframe, start_pos, count)
            if r is None or len(r) < count * 0.9:
                raise RuntimeError(f"Dati insufficienti {symbol}: {mt5.last_error()}")
            return r

    def send(self, request, retries=3):
        with self.lock:
            for i in range(retries):
                if not self.ensure(): break
                info = mt5.symbol_info(request["symbol"])
                tick = mt5.symbol_info_tick(request["symbol"])
                if request["action"] == mt5.TRADE_ACTION_DEAL:   # prezzo sempre aggiornato
                    request["price"] = tick.ask if request["type"] == mt5.ORDER_TYPE_BUY else tick.bid
                request.setdefault("type_filling", self.filling(info))
                res = mt5.order_send(request)
                if res is not None and res.retcode == mt5.TRADE_RETCODE_DONE:
                    return res
                code = None if res is None else res.retcode
                if code not in self.RETRYABLE:               # 10016 stop non validi, 10018 mercato
                    break                                    # chiuso, 10019 fondi insufficienti…
                time.sleep(1 + i)
            self.alert(f"❌ Ordine fallito {request['symbol']}: "
                       f"{getattr(res, 'retcode', None)} {getattr(res, 'comment', mt5.last_error())}")
            return res
```

**Regole di sicurezza del ciclo:**

- Ogni ordine di ingresso porta con sé lo SL lato server: una caduta del bot o del VPS non lascia mai posizioni senza protezione.
- All'avvio il bot **riconcilia** lo stato salvato con `positions_get()` e `orders_get()` filtrati per `magic`, e segnala ogni discrepanza.
- Prima di ogni invio: controllo di `trade_stops_level` e normalizzazione del prezzo al `tick_size` e dei lotti al `volume_step`.
- Idempotenza: una strategia non invia un secondo ingresso se esiste già una posizione o un pendente con il suo `magic`.

### 4.5 Bot Telegram

```python
from telegram.ext import Application, CommandHandler
import asyncio

ALLOWED = set(cfg.telegram.chat_ids)

def restricted(fn):                                  # solo i chat_id autorizzati
    async def wrapper(update, ctx):
        if update.effective_chat.id not in ALLOWED:
            return
        return await fn(update, ctx)
    return wrapper

async def mt5_call(fn, *a):                          # MT5 è bloccante: thread dedicato
    return await asyncio.get_running_loop().run_in_executor(MT5_EXECUTOR, fn, *a)

@restricted
async def status(update, ctx):
    acc = await mt5_call(mt5.account_info)
    pos = await mt5_call(mt5.positions_get)
    await update.message.reply_text(format_status(acc, pos, state))

@restricted
async def stop(update, ctx):                         # blocca i nuovi ingressi, tiene le posizioni
    state.set_halted(True, reason="manuale")
    await update.message.reply_text("⏸ Nuovi ingressi bloccati. Posizioni aperte invariate.")

@restricted
async def closeall(update, ctx):                     # emergenza, con conferma esplicita
    if ctx.args != ["CONFERMA"]:
        return await update.message.reply_text("Invia: /closeall CONFERMA")
    state.set_halted(True, reason="closeall")
    report = await mt5_call(broker.close_everything)
    await update.message.reply_text(report)

@restricted
async def chart(update, ctx):
    png = await mt5_call(charts.render, ctx.args[0])
    await update.message.reply_photo(png)

app = Application.builder().token(cfg.telegram.token).build()
for name, fn in [("status", status), ("stop", stop), ("resume", resume), ("closeall", closeall),
                 ("positions", positions), ("pnl", pnl), ("chart", chart), ("risk", risk)]:
    app.add_handler(CommandHandler(name, fn))

app.job_queue.run_repeating(heartbeat, interval=3600)          # "sono vivo" + stato connessione
app.job_queue.run_repeating(risk_guard, interval=30)           # kill switch automatico
app.job_queue.run_daily(strategy1.on_schedule, time=ny("16:00"), days=WEEKDAYS)
app.job_queue.run_daily(strategy2.on_schedule, time=ny("18:05"), days=WEEKDAYS)
app.job_queue.run_daily(strategy3.place,       time=ny("18:10"), days=SUN_THU)
app.job_queue.run_daily(strategy3.flat,        time=ny("16:55"), days=WEEKDAYS)
app.run_polling()
```

| Comando | Effetto |
|---|---|
| `/status` | Equity, margine libero, P&L del giorno, posizioni per strategia, stato connessione, flag halted |
| `/stop` | Blocca i nuovi ingressi; le uscite continuano a funzionare |
| `/resume` | Riattiva gli ingressi |
| `/closeall CONFERMA` | Chiude tutte le posizioni e cancella i pendenti del bot, poi blocca |
| `/positions` | Dettaglio posizioni con SL, P&L, giorni in posizione, z‑score (pairs) |
| `/pnl [giorni]` | Statistiche realizzate: win rate, PF, P&L per strategia |
| `/chart SIMBOLO` | Grafico con indicatori e livelli della strategia |
| `/risk` | Rischio aperto totale e distanza dai limiti |

**Notifiche automatiche:** segnale valutato (con esito e motivazione), ordine eseguito (prezzo, slippage rispetto al prezzo richiesto, lotti, SL, rischio in valuta), uscita (motivo, P&L, R realizzato), errori d'ordine, perdita e ripristino della connessione, ricalibrazione pairs, riepilogo giornaliero, heartbeat orario.

**Sicurezza:** token e credenziali MT5 in variabili d'ambiente, mai nel codice; whitelist di `chat_id`; nessun comando che permetta di aprire posizioni manualmente.

### 4.6 Controlli di rischio a livello di portafoglio

| Controllo | Soglia iniziale | Azione |
|---|---|---|
| Perdita giornaliera | −2% dell'equity di inizio giornata | Halt automatico fino al giorno dopo + alert |
| Drawdown dal picco | −10% | Halt permanente, riattivabile solo con `/resume` |
| Rischio aperto totale | ≤ 2.5% dell'equity | Nuovi ingressi rifiutati |
| Margine libero | < 200% del margine usato | Nuovi ingressi rifiutati |
| Degrado dell'edge | PF mobile su 50 trade < 1.1 per una strategia | Strategia sospesa + alert |
| Slippage anomalo | Media su 10 trade > soglia per strategia | Alert |

Le tre strategie sono poco correlate per costruzione (mean reversion azionaria, spread FX market‑neutral, breakout su oro) e operano in momenti diversi della giornata.

---

## 5. Protocollo di validazione prima del conto reale

1. **Backtest proprio** con i dati del tuo broker (`copy_rates_range`) o dati tick Dukascopy, includendo spread storico, commissioni, swap e uno slippage prudenziale. Obiettivo: ritrovare l'ordine di grandezza delle metriche delle fonti.
2. **Test di stabilità dei parametri:** variare ogni parametro del ±30% (soglia IBS, moltiplicatore 2.5, `k`, soglia z). Il risultato deve degradare gradualmente; un picco isolato indica overfitting.
3. **Walk‑forward:** ottimizzare su una finestra, verificare sulla successiva, senza mai riusare i dati di test.
4. **Verifica di allineamento dei dati:** confrontare le barre di sessione ricostruite (strategia 1) e le barre D1 (strategia 3) con quelle di QQQ e del future GC per almeno 50 giorni.
5. **Conto demo per almeno 3 mesi** (o 30+ trade per la strategia 1, 6 mesi per la 3 data la bassa frequenza), confrontando ogni trade reale con quello teorico del backtest.
6. **Conto reale con rischio dimezzato** (0.25–0.35% per trade) per i primi 50 trade complessivi.

**Criteri di abbandono:** PF del backtest proprio < 1.2 dopo i costi; differenza sistematica tra trade demo e teorici; per la strategia 2, meno di 2 coppie mediamente attive o PF < 1.2 nel walk‑forward.
