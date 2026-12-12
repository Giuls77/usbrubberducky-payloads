# Contents of a best-in-class GOLD-specific paper trading tool (journal / planner / workbook) — research notes, as of 12 Dec 2026

Reading notes for the report writer:
- Every item under "Cited Findings" was seen in a source during this research session (Dec 2026). Items under "Inferences" are my own derivations (mostly arithmetic from cited contract sizes, or page-design conclusions) and are NOT sourced facts.
- Many sources are brokers, journal vendors or affiliate blogs. Where a number comes from a vendor or third-party aggregator rather than a primary source, it is labelled.
- Market context for 2026 (needed to read every number below): gold hit a record of about $5,405/oz on 29 Jan 2026 ([BlackRock](https://www.blackrock.com/us/financial-professionals/insights/gold-silver-prices-volatility)) — State Street gives $5,417/oz for the "late-January all-time high" ([SSGA Monthly Gold Monitor, data to 31 Oct 2026](https://www.ssga.com/library-content/products/fund-docs/etfs/us/insights-investment-ideas/monthly-gold-monitor.pdf)) — and was trading around $3,730–3,800 on 11–12 Dec 2026 ([World Gold Council Goldhub spot ticker](https://www.gold.org/goldhub/research/gold-demand-trends); [CME GC quote page](https://www.cmegroup.com/markets/metals/precious/gold)). Any dollar-denominated stop/range table printed in a book will age quickly; see ATR section.

---

## 1. Gold market mechanics a trader must track (instruments, contract specs, tick/point values, costs, sessions, benchmarks, daily range)

### Takeaway
Gold has three parallel retail venues (spot/CFD XAUUSD at 100 oz per lot, COMEX futures GC 100 oz / MGC 10 oz / 1OZ 1 oz, and ETFs) with different tick sizes, hours and costs, plus fixed daily "clock events" (Shanghai benchmark, LBMA AM/PM auctions, COMEX settlement, the 17:00 ET break) that a generic forex journal has no fields for. The average daily range roughly quadrupled in dollars between 2024 and 2026 (about $33 → about $120), so any gold tool must express stops and targets in dollars per ounce and in ATR multiples, not in fixed "pips".

### Cited Findings

**COMEX futures (primary source: CME Group)**
- Gold futures (GC): contract unit 100 troy oz; quoted in USD and cents per troy oz; minimum fluctuation 0.10 per oz = $10.00; CME Globex hours Sunday–Friday 6:00 p.m.–5:00 p.m. ET (5:00 p.m.–4:00 p.m. CT) with a 60-minute break each day beginning 5:00 p.m. ET (4:00 p.m. CT); physically deliverable, minimum 995 fineness; trading terminates 12:30 p.m. CT on the third-last business day of the contract month; monthly contracts listed for 26 consecutive months plus any Jun and Dec in the nearest 72 months — [CME Gold Futures Contract Specs](https://www.cmegroup.com/markets/metals/precious/gold/specs)
- CME states GC trades "the equivalent of nearly 27 million ounces daily", versus 0.8 million oz/day for the SPDR Gold ETF — [CME Gold product page](https://www.cmegroup.com/markets/metals/precious/gold)
- Micro Gold (MGC): 1/10 the size of GC (10 oz); same Globex hours as GC — [CME Micro Gold](https://www.cmegroup.com/markets/metals/precious/e-micro-gold). Same 0.10 increment; a tick is worth $1.00 on MGC vs $10.00 on GC; a $1.00 move = 10 ticks = $100 on one GC and $10 on one MGC — [NinjaTrader, 12 Nov 2026](https://ninjatrader.com/futures/blogs/what-are-gold-gc-futures/)
- 1-Ounce Gold (1OZ): contract unit 1 troy oz; minimum fluctuation 0.25 per oz = $0.25; financially settled; trades 24/7 on Globex except maintenance windows Saturday 2:00–4:00 a.m. CT and Monday–Friday 4:00–4:02 p.m. CT; listed for Feb, Apr, Jun, Aug, Oct, Dec in the nearest 24 months; trading terminates on the third-last business day of the month prior to the contract month — [CME 1-Ounce Gold Contract Specs](https://www.cmegroup.com/markets/metals/precious/1-ounce-gold/specs)
- CME's illustrative margin for 1OZ: "If Gold futures trade at around $5,000 per troy ounce ... roughly $390 of margin" (illustrative, margins change) — [CME 1-Ounce Gold](https://www.cmegroup.com/markets/metals/precious/1-ounce-gold)
- CME also lists E-mini Gold (QO), Shanghai Gold futures (SGC in CNH, SGU in USD) in its precious-metals menu — [CME 1OZ specs page product list](https://www.cmegroup.com/markets/metals/precious/1-ounce-gold/specs)
- COMEX gold daily settlement: the active month settles on Globex trading activity between 13:29:00 and 13:30:00 ET; calendar spreads 13:15:00–13:30:00 ET — [CME settlement procedure notice (June 2026)](https://www.cmegroup.com/content/dam/cmegroup/notices/ser/2026/06/ser-9637r.pdf); [CME Confluence: Gold](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457088147/Gold?redirect=%2Ftrading%2Fmetals%2Ffiles%2Fdaily-settlement-procedure-gold-futures.pdf)
- CME Gold CVOL index (implied volatility) read 27.94 on 11 Dec 2026 — [CME Gold product page](https://www.cmegroup.com/markets/metals/precious/gold)

**Spot / CFD XAUUSD (broker-dependent — flag in any printed page)**
- At most retail brokers 1.00 lot of XAUUSD = 100 troy oz, so a $1.00 move = $100 per 1.00 lot, $10 per 0.10 lot, $1 per 0.01 lot; a $0.01 move (smallest tick/"point") = $1 / $0.10 / $0.01 respectively — [ForexOp gold lot size calculator](https://forexop.com/gold-lot-size-calculator/); [9X Markets](https://9xmarkets.com/en-int/xauusd-pip-value-lot-size/); [TradeBB](https://www.tradebb.ai/tools/xauusd-lot-size-calculator)
- "Pip" is ambiguous on gold: some platforms call $0.01 a pip, others $0.10. Under the $0.01 convention a $1 move is 100 pips; under the $0.10 convention it is 10 pips; either way it is $100 per standard lot — [9X Markets](https://9xmarkets.com/en-int/xauusd-pip-value-lot-size/); [Grand Markets](https://www.grandmarkets.com/en-US/blog/xauusd-pip-value-and-lot-size-calculations-and-examples); [TradeBB](https://www.tradebb.ai/tools/xauusd-lot-size-calculator)
- Sources explicitly warn to check the contract size before calculating because it is a broker specification — [Grand Markets](https://www.grandmarkets.com/en-US/blog/xauusd-pip-value-and-lot-size-calculations-and-examples)
- IC Markets gold spec sheet: contract size 100 (MT4 volume 1.00), minimum lot 1 oz (volume 0.01), maximum 10,000 oz (volume 100), stops level 0, margin call 100%, stop-out 50%, max leverage 1:1000 (entity-dependent), Raw Spread commission USD 7 per round-turn lot; the same sheet lists XAUUSD minimum spread 0.00 and average 0.63 "pips" (sheet undated) — [IC Markets Commodity Specification Sheet (PDF)](https://cdn.icmarkets.com/uploads/Commodity-Specification-Sheet.pdf)
- Pepperstone: Razor account Spot Gold spreads "from 0.08pts" plus commission from $3.50 per lot per side; Standard account has costs in the spread, no commission; spot gold CFDs accrue daily swap for each night held; "forward" gold CFDs have funding built into the price and a fixed expiry; gold ETF CFDs also offered — [Pepperstone costs and fees](https://pepperstone.com/en/trading/costs-and-fees); [Pepperstone ways to trade gold](https://pepperstone.com/en-af/go/ways-to-trade-gold/)
- Margin illustration at $4,150 gold: 1.00 lot = $415,000 notional; margin $1,037.50 at 1:400, $4,150 at 1:100, $20,750 at 1:20; 0.01 lot = $10.38 / $41.50 / $207.50 — [9X Markets](https://9xmarkets.com/en-int/xauusd-pip-value-lot-size/)
- Spread cost formula: spread in points × 0.01 × 100 × lot size (e.g. 25 points on 1.00 lot = $25) — [9X Markets](https://9xmarkets.com/en-int/xauusd-pip-value-lot-size/)
- Spot gold trades from about 22:00 GMT/BST Sunday to about 22:00 GMT/BST Friday with a brief daily maintenance break near the New York close — [PU Prime](https://www.puprime.com/gold-trading-hours-sessions-and-the-best-times-to-trade/)
- Some brokers now offer 24/7 gold CFDs including weekends (e.g. "XAUUSD247" at ThinkMarkets) — [ThinkMarkets](https://www.thinkmarkets.com/en/trading-academy/commodities/gold-trading-strategy-2026/)
- MT5 stamps trades in broker server time; a common convention is New York + 7 hours (UTC+2 / UTC+3), which is off by an hour during the weeks when US and EU daylight-saving dates differ (in 2026: 8–29 March and 25 Oct–1 Nov) — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf) (article teaser on that page); the IC Markets feed uses NY+7 server time — [MQL5 blog, 28 Oct 2026](https://www.mql5.com/en/blogs/post/778649)

**Sessions and their typical gold behaviour (broker/educator sources — descriptive, not statistical)**
- Session clock in GMT/BST: Sydney from about 22:00, Tokyo from about 00:00, London 08:00–17:00, New York 13:00–22:00; London–New York overlap about 13:00–17:00 — [PU Prime](https://www.puprime.com/gold-trading-hours-sessions-and-the-best-times-to-trade/); [9X Markets](https://9xmarkets.com/en-int/best-time-to-trade-gold/)
- Overlap (13:00–17:00 GMT) described as deepest liquidity, tightest spreads, largest moves, and when most scheduled US data lands — [PU Prime](https://www.puprime.com/gold-trading-hours-sessions-and-the-best-times-to-trade/)
- Asia described as lightest/choppiest; moves made overnight in Asia "are sometimes reversed once London arrives" — [PU Prime](https://www.puprime.com/gold-trading-hours-sessions-and-the-best-times-to-trade/). A common retail teaching: "Asian session: mark it, don't trade it" — [YouTube, 27 Nov 2026](https://www.youtube.com/watch?v=LzBVB-GjN9Q)
- A scalping blog puts most of the daily range formation in 08:00–14:00 GMT and notes whipsaws after 17:00 GMT — [The Forex Scalpers](https://theforexscalpers.com/best-time-of-day-to-trade-gold-xauusd-a-scalpers-guide-to-optimal-trading-sessions/)
- Local clock times of the sessions shift when New York changes between EST (UTC−5) and EDT (UTC−4) — [ACY](https://acy.com/en/market-news/education/best-time-to-trade-gold-xauusd-r-c-133929/)

**Benchmarks / clock events**
- LBMA Gold Price: set twice daily in USD via electronic auctions run by ICE Benchmark Administration, starting 10:30 and 15:00 London time — [LBMA](https://www.lbma.org.uk/prices-and-data/lbma-gold-price/lbma-gold-price); [ICE Benchmark Administration](https://www.ice.com/iba/lbma-precious-metals) (silver 12:00; platinum/palladium 09:45 and 14:00)
- Shanghai Gold Exchange hours (Beijing time): night session 20:00–02:30; break 02:30–09:00; day session 09:00–15:30; market close 15:45; no night session before public holidays — [SGE Trading Hours](https://en.sge.com.cn/eng_trading_ProductsIntroduce)
- Shanghai Gold Benchmark Price (SHAU, CNY/gram) is published AM and PM (e.g. 10 Dec 2026: 807.39 AM / 811.49 PM) — [SGE Benchmark Price](https://en.sge.com.cn/data_BenchmarkPrice). Fixing times given as 10:15 a.m. and 2:15 p.m. Beijing time — [Kitco](https://www.kitco.com/shanghai-gold-fix?mod=article_inline); [CME education](https://www.cmegroup.com/education/lessons/shanghai-gold-exchange-sge-gold-futures-product-overview); a 2019 SGE rules PDF excerpt showed "10:15 a.m. / 3:00 p.m." for the afternoon — [SGE Detailed Rules (2019 PDF)](https://en.sge.com.cn/upload/file/201909/25/VozDetMnKpymqFjh.pdf) (conflict; the excerpt may be mis-parsed — verify before printing)

**Average daily range / ATR, 2020–2026**
- XAUUSD average daily high–low range by year (IC Markets MT5 feed): 2020 $31.08 (1.77%), 2021 $23.76 (1.32%), 2022 $25.56 (1.42%), 2023 $23.67 (1.22%), 2024 $33.02 (1.38%; median $30.43), 2025 $60.70 (1.73%; median $51.22), 2026 to 22 Oct $120.50 (2.63%; median $100.03 = 2.20%) — [MQL5 blog (Lewis Kosasih), 28 Oct 2026](https://www.mql5.com/en/blogs/post/778649)
- Same study: a band of previous close ± about 1.3 × ATR(14) (calibrated on 2020–2023 to contain 90% of days) contained both high and low of the next day on 88.6% of days Jan 2024–22 Oct 2026; band width averaged 3.62% of price in 2024, 4.44% in 2025, 7.15% in 2026 — [MQL5 blog](https://www.mql5.com/en/blogs/post/778649)
- On 27 Nov 2026 the 14-day ATR on one broker's XAUUSD page was about $102 — [FXNX](https://fxnx.com/en/blog/trading-xauusd-adr-how-master-gold-s-volatility-ceiling)
- A broker guide written while gold was above $5,000 called $150–$200 daily ranges "routine" and daily ATR "around $120" — [ThinkMarkets](https://www.thinkmarkets.com/en/trading-academy/commodities/gold-trading-strategy-2026/)
- Gold "routinely wicks 20–50 pips past the level it is reversing from" (ICT educator claim, pip convention not stated) — [Complete Trader's Edge](https://completetradersedge.com/ict-trading-gold-xauusd-kill-zones/)

### Inferences
- Quick-reference table a publisher can print (pure arithmetic from the cited 100 oz/lot and CME specs; must carry a "check your broker's contract size" note):

| Instrument / size | Ounces | P&L per $1.00 move | P&L per $10 move | Smallest tick and value |
|---|---|---|---|---|
| XAUUSD 0.01 lot | 1 | $1 | $10 | $0.01 = $0.01 |
| XAUUSD 0.10 lot | 10 | $10 | $100 | $0.01 = $0.10 |
| XAUUSD 1.00 lot | 100 | $100 | $1,000 | $0.01 = $1.00 |
| 1OZ future | 1 | $1 | $10 | $0.25 = $0.25 |
| MGC future | 10 | $10 | $100 | $0.10 = $1.00 |
| GC future | 100 | $100 | $1,000 | $0.10 = $10.00 |

- Equivalences worth a one-line box: 0.01 lot ≈ 1 × 1OZ; 0.10 lot ≈ 1 × MGC; 1.00 lot ≈ 1 × GC (in dollar exposure per $1 move; costs, hours and financing differ).
- Because "pip" has two meanings on gold, a gold journal should label columns "Stop ($/oz)" and "Move ($/oz)" and optionally give a small "my broker's pip = $__" setup box.
- Gold-specific fields a generic FX journal lacks: instrument (XAUUSD / GC / MGC / 1OZ / ETF), contract size confirmation, session tag (Asia / London / overlap / NY PM), Asian-range high/low, previous-day high/low, proximity to LBMA 10:30/15:00 auction, proximity to COMEX 13:30 ET settlement, proximity to 17:00 ET break (spread widening / swap), spread at entry, swap charged, ATR(14) at entry, stop as multiple of ATR, % of ADR already travelled at entry, broker server-time offset.
- A "gold day clock" page (one horizontal 24-hour bar with SGE day/night sessions, Shanghai benchmark, London open, LBMA AM, US data 08:30 ET, NY open, LBMA PM, COMEX settle 13:30 ET, 17:00 ET break) with blank rows for the user's local time and for DST weeks is directly buildable from the cited times.
- Since the 2026 ADR (about $100–120) is 3–4× the 2024 ADR, example stops printed as fixed dollar amounts should be presented as "fill in from current ATR" worksheets, with the 2020–2026 ADR table as dated context.

### Gaps
- Swap (overnight financing) rates for XAUUSD long/short at IG, OANDA, Pepperstone, IC Markets: no numeric values retrieved; they change daily and by entity. A printed product should provide a blank "my broker's swap long/short, triple-swap day" field rather than numbers.
- Typical/average XAUUSD spreads at IG and OANDA: not retrieved. The IC Markets live spread page returned unlabeled values (0.05 / 0.09 / 0.1 next to XAUUSD) that I could not map to columns, so they are not reported as facts. OANDA's page showed generic margin tiers (0.50% under $2M notional, BVI entity) that I could not confirm apply to gold.
- Current exchange margin for GC and MGC (CME performance bond) not retrieved; only CME's illustrative $390 for 1OZ at $5,000 gold.
- Gold ETF specifications (GLD, IAU, GLDM ounces per share, expense ratios, trading hours) not researched.
- No primary statistical source found for share of daily range/volume by session or hour for 2025–2026; session descriptions above are broker/educator narrative.
- Retail leverage caps by jurisdiction (e.g. ESMA 1:20 for gold) not verified in this session.

---

## 2. Fundamental drivers and calendar a gold planner should include

### Takeaway
A dated gold planner can be pre-filled from official schedules (FOMC, NFP, CPI, weekly COT, quarterly WGC Gold Demand Trends) and should carry weekly fields for real yields, DXY, positioning and ETF/central-bank flows; the classic gold–real-yield inverse correlation (about −0.9 in levels for 2003–2021) broke down after 2022 and seasonality is statistically weak, so both belong in the tool as "context to log", not as rules.

### Cited Findings

**Official 2027 schedule (for a dated 2027 edition)**
- FOMC 2027 (revised tentative schedule announced 12 Nov 2026): Jan 26–27, Mar 16–17, Apr 27–28, Jun 8–9, Jul 27–28, Sep 14–15, Oct 26–27, Nov 16–17; then Jan 25–26, 2028. March, June, September and November meetings carry a Summary of Economic Projections — [Federal Reserve press release, 12 Nov 2026](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm); [Fed FOMC calendars page (updated 9 Dec 2026)](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm). This replaces the September 2025 tentative schedule, which had a Dec 7–8, 2027 meeting instead of Nov 16–17 — [Fed press release, 5 Sep 2025](https://www.federalreserve.gov/newsevents/pressreleases/monetary20250905a.htm). The November 2026 release says the decision is announced "as usual on the second day of each meeting, except the October 26-27 meeting" (excerpt only; read the full release before printing).
- FOMC blackout periods 2027: Jan 16–28, Mar 6–18, Apr 17–29, May 29–Jun 10, Jul 17–29, Sep 4–16, Oct 16–28, Nov 6–18 — [Chicago Fed](https://www.chicagofed.org/utilities/about-us/federal-reserve-calendars)
- US Employment Situation (NFP) 2027, all 08:30 ET: Jan 8, Feb 5, Mar 5, Apr 2, May 7, Jun 4, Jul 2, Aug 6, Sep 3, Oct 8, Nov 5, Dec 3 — [BLS](https://www.bls.gov/schedule/news_release/empsit.htm)
- US CPI 2027, all 08:30 ET: Jan 13, Feb 11, Mar 10, Apr 13, May 12, Jun 10, Jul 14, Aug 11, Sep 14, Oct 14, Nov 10, Dec 10 — [BLS](https://www.bls.gov/schedule/news_release/cpi.htm?lv=true)
- PPI 2027 dates (08:30 ET) also published, e.g. Jan 14, Mar 12, Apr 14, May 13, Jul 15, Aug 10, Sep 10, Oct 15, Nov 12, Dec 15 — [BLS 2027 schedule](https://www.bls.gov/schedule/2027/home.htm)
- CFTC Commitments of Traders: released Fridays at 3:30 p.m. Eastern, with data as of the preceding Tuesday — [CFTC release schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm); [CFTC COT](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm). (The Disaggregated COT report, which splits managed money, swap dealers and producers/merchants for metals, was seen only in a data-catalogue description, not read on cftc.gov — verify before printing.)
- BEA publishes its release schedule (PCE / personal income) at 08:30 ET — [BEA](https://www.bea.gov/news/schedule)

**Central-bank buying and ETF flows (World Gold Council)**
- Q3 2026 Gold Demand Trends (published 3 Nov 2026): total demand 1,369t (−1% y/y) with gold averaging US$4,262/oz; value of demand US$188bn (+22% y/y); central banks net +321t (+42% y/y, highest since Q4 2024), year-to-date 675t (+6% y/y); gold ETFs +211t (reversal from Q2 outflows); OTC and other 143t; bar and coin 268t (−19% y/y); jewellery 313t (−17% y/y, weakest Q3 in the series); technology 85t (+3%) — [World Gold Council press release](https://www.gold.org/news-and-events/press-releases/central-bank-buying-and-etf-inflows-support-gold-demand-q3)
- Central banks bought more than 1,000 tonnes a year in 2022–2024 (WGC data as cited) — [Eco3min](https://eco3min.fr/en/gold-vs-real-yields-tips-inverse-correlation-history/)
- October 2026: gold fell 6.8% in the month; gold ETF outflows $0.65bn; State Street's stated bear-case range $3,750–4,500/oz (35% probability) — [SSGA Monthly Gold Monitor](https://www.ssga.com/library-content/products/fund-docs/etfs/us/insights-investment-ideas/monthly-gold-monitor.pdf) (forecast content = opinion)

**Real yields, dollar, intermarket numbers**
- PIMCO regression 2004–2025: a 100 bp rise in 10-year real yields has historically been associated with an 18% decline in the inflation-adjusted gold price ("real duration of 18 years"); May 2025-era data — [PIMCO](https://www.pimco.com/us/en/resources/education/understanding-gold-prices)
- Correlation of monthly levels, gold vs 10-year TIPS yield (FRED DFII10): −0.91 over 2003–2021; +0.46 since 2022; −0.18 from Jan 2025 to Aug 2026; range by window from −0.98 (2020) to +0.51 (2003–2007). DFII10 reached 2.93% on 30 Sep 2026, highest since Nov 2008 — [Eco3min, Oct 2026](https://eco3min.fr/en/gold-vs-real-yields-tips-inverse-correlation-history/)
- Erb and Harvey's cited correlation between real rates and gold: −0.82 — [Longtermtrends](https://www.longtermtrends.com/gold-vs-real-yields/)
- LBMA Alchemist (2018): daily correlation of gold with the US dollar index −0.75 and with the 10-year TIPS yield −0.40 for 2018 to date; regression: +100 bp in TIPS yield over 13 weeks ≈ −$173 in gold, +1 point in the dollar index ≈ −$10 (2014–2018 sample, gold near $1,300) — [LBMA Alchemist issue 90](https://www.lbma.org.uk/alchemist/issue-90/an-update-on-gold-real-interest-rates-and-the-dollar)
- Levels on 4 Dec 2026: US Dollar Index 104.80; US 10-year Treasury yield 5.01% — [MacroMicro](https://en.macromicro.me/charts/81733/Gold-Price-vs-US5-Year-Real-Yield)
- Gold/silver ratio: mostly 60–70:1 (average 63) in the recent era, averaged 60.5:1 in Dec 2025–May 2026; gold–silver price correlation mean 0.725 over 1970–2026 and about 0.795 over the last 20 years — [Silver Institute, July 2026](https://silverinstitute.org/wp-content/uploads/2026/07/Is-the-Gold-Silver-Ratio-Relevant-Today.pdf). Record high above 127:1 in March 2020; 20th-century average 47:1 — [Investopedia](https://www.investopedia.com/articles/investing/080316/historical-guide-goldsilver-ratio.asp). About 65.9 in late March 2026 (gold $4,504, silver $67.80) — [CaratX](https://caratx.com/blog/gold-vs-silver-ratio-through-history). Silver record $118.45 on 29 Jan 2026 — [BlackRock](https://www.blackrock.com/us/financial-professionals/insights/gold-silver-prices-volatility)

**Seasonality (documented, but weak and unstable)**
- Average month-end to month-end change in gold, three windows (703 months, May 1968–Nov 2026) — [Bullion Trading LLC](https://learn.bulliontradingllc.com/charts/gold-price-seasonality/):

| Month | Since 1968 (avg, % yrs up) | Since 2000 (avg, % yrs up) | Last 10 yrs (avg, yrs up) |
|---|---|---|---|
| Jan | +2.2%, 57% | +3.3%, 67% | +4.3%, 7/10 |
| Feb | +1.3%, 59% | +1.4%, 63% | +0.3%, 5/10 |
| Mar | −0.2%, 50% | −0.2%, 44% | +1.1%, 5/10 |
| Apr | +0.7%, 53% | +1.0%, 59% | +1.9%, 7/10 |
| May | +1.0%, 49% | +0.4%, 52% | +0.4%, 4/10 |
| Jun | −0.4%, 46% | −0.6%, 44% | −1.8%, 3/10 |
| Jul | +0.7%, 58% | +0.8%, 59% | +2.0%, 8/10 |
| Aug | +1.0%, 56% | +2.2%, 70% | +2.5%, 5/10 |
| Sep | +1.5%, 54% | +0.7%, 48% | −1.3%, 2/10 |
| Oct | +0.1%, 47% | −0.1%, 48% | +1.1%, 6/10 |
| Nov | +0.7%, 61% | +1.1%, 67% | −0.3%, 6/10 |
| Dec | +1.1%, 55% | +0.9%, 65% | +2.2%, 8/10 |

- On World Bank monthly data 1975–2025: January mean +2.24% (up 32 of 51; +1.32% excluding 1980; up 21 of 26 since 2000); September mean +1.72%, median +0.63%, up 27 of 51; June −0.06%, July +0.15%; a best-to-worst monthly spread this large arises by chance about 16% of the time (p ≈ 0.15), i.e. not statistically significant — [Golden Viper EA blog (vendor blog, method disclosed)](https://goldenviperea.com/blog/gold-trading/gold-seasonal-patterns)
- 2026 monthly returns of XAUUSD as displayed by one seasonality terminal: Jan +13.25%, Feb +7.83%, Mar −11.57%, Apr −0.89%, May −2.38%, Jun −11.18%, Jul +0.94%, Aug +9.99%, Sep −6.57%, Oct −6.77%, Nov −6.42%, Dec (partial) +3.52% — [Forecaster Terminal](https://terminal.forecaster.biz/instrument/forex/xauusd/seasonality) (single source; October differs slightly from SSGA's −6.8%)
- Academic-style summaries report May and September among the lowest-return months in some samples — [In Gold We Trust nuggets](https://ingoldwetrust.report/nuggets/calendar-anomalies-and-the-gold-market/) (conflicts with the long-sample September average above; depends on window)

### Inferences
- A weekly "macro dashboard" row is supported by the sources: DXY, US 10-year nominal yield, 10-year TIPS real yield (DFII10), gold/silver ratio, COT managed-money net position (Tuesday data, Friday release), ETF flow note, ATR(14), plus this week's red-flag events (CPI, NFP, FOMC, PCE) with ET and local time.
- A dated annual edition can be pre-printed with FOMC days, SEP meetings, blackout periods, NFP and CPI dates, 52 COT Fridays, and "WGC Gold Demand Trends due" markers (the Q3 2026 report came out on 3 Nov, about five weeks after quarter-end); because the Fed revised its 2027 schedule in November 2026, a dated product needs a late-year fact-check and a "schedules are tentative" note.
- The seasonality page should print the three-window table with the statistical caveat (p ≈ 0.15) and blank columns for the user to add each new year's monthly result — honest and renewable annually.
- The real-yield relationship should be presented as a "regime" check box (inverse / decoupled) rather than a rule, given −0.91 pre-2022 versus about −0.18 in 2025–2026.

### Gaps
- PCE 2027 release dates: BEA schedule page located but dates not extracted.
- No dated 2027 calendar for LBMA/COMEX/SGE holidays retrieved.
- Geopolitical risk: no quantitative index (e.g. GPR index) or documented gold reaction statistics retrieved; SSGA mentions an Iran conflict onset about one month after the January 2026 high but details were truncated.
- No 2026 numeric gold–DXY correlation found (only the 2018 LBMA figure and long-run statements).
- WGC full-year 2025 and Q1–Q2 2026 tonnages, and monthly ETF flow series, not retrieved (only Q3 2026 and the SSGA October note).
- COT: current gold managed-money positioning not pulled.

---

## 3. Popular retail gold strategies and what a trader would need to log for each

### Takeaway
Retail gold trading clusters around session structure: Asian-range marking, London-open breakout or sweep-and-reverse (ICT "Judas swing"), New York opening-range breakout and news events; the journal fields that matter are therefore time-window, reference range (Asian / previous day / opening range), sweep or close-outside confirmation, ATR-scaled stop, and R-multiple target. Published performance claims for these strategies are vendor or anonymous backtests and should not be reproduced as facts.

### Cited Findings
- London session breakout of the Asian range (one circulating rule set): mark Asian-session high/low; trade window 07:00–11:00 GMT; entry only when a 15-minute candle closes fully outside the Asian range (not on wicks); cancel if high-impact news (CPI, Core PCE, NFP) falls within 30 minutes; stop = 1.5 × ATR(H1); target 1.5R (2.0R if higher-timeframe trend aligns); risk 1.0% per trade; stop for the day after two consecutive losses; move to break-even rule. Its claimed backtest (240 trades, 68.3% win rate, profit factor 1.92, max drawdown 7.6%) is unverified — [Scribd: Gold London Breakout Strategy Report](https://www.scribd.com/document/1076034397/Gold-London-Breakout-Strategy-Report-2)
- Opening-range breakout (ORB), New York: first 15-minute candle of the New York open defines the range; trade breakouts — [Reddit r/Trading backtest post](https://www.reddit.com/r/Trading/comments/1j9q0nx/backtest_results_for_the_opening_range_breakout/). A replay-software channel ran a London-session ORB example on gold; viewer comments note entries after a retest work better and that results were better in 2024 than 2025 — [FX Replay YouTube](https://www.youtube.com/watch?v=s4BdjyeAd7A)
- Daily-bar volatility-expansion "opening range breakout" on GC futures: conditions are an inside day, a daily range smaller than the average of roughly the last 39 trading days, price above the 5-day moving average, then buy a breakout; hypothetical backtest 2001–2026 on @GC shows 531 trades, 57.1% win rate, profit factor 1.69 (author's own, sized at 7% risk — hypothetical) — [Relaxed Trader](https://relaxedtrader.com/opening-range-breakout/)
- ICT / SMC on gold: kill zones given as London 02:00–05:00 New York time, NY AM 07:00–11:00, NY PM 13:30–16:00, Asia 20:00–00:00 — [Backtrex](https://backtrex.com/en/blog/new-york-killzone-ict-liquidity-sweep-strategy-guide); other educators quote NY as 07:00–10:00 ET — [Complete Trader's Edge](https://completetradersedge.com/ict-trading-gold-xauusd-kill-zones/) — or 08:30–11:30 ET — [ACY Securities post](https://www.facebook.com/acy.securities/posts/if-you-enter-xauusd-breakouts-without-waiting-for-a-sweep-and-displacement-you-a/1653456626820535/) (definitions vary)
- ICT gold workflow as taught: pre-session mark Asian range high/low and previous-day high/low (PDH/PDL) and higher-timeframe liquidity; wait for a sweep of one extreme, then a displacement candle back inside; enter on the fair value gap (FVG) or order block left by the displacement on M15/M5; stop beyond the sweep point; target the opposing liquidity pool; minimum 1:2 risk-reward; no entries before the kill zone starts — [Backtrex](https://backtrex.com/en/blog/new-york-killzone-ict-liquidity-sweep-strategy-guide)
- Gold-specific ICT notes: AMD cycle (accumulation in Asia, manipulation at London, distribution); "London Judas Swing" said to set up 3–4 times a week; 15-minute chart as the working timeframe, 1H for structure, 5M for entries; place stops beyond the sweep because gold over-extends; risk 1% (0.5% on funded accounts); counter-trend sweeps fail more often; check daily bias and DXY direction; New York continuation = first pullback in the NY kill zone when London set the direction — [Complete Trader's Edge](https://completetradersedge.com/ict-trading-gold-xauusd-kill-zones/)
- ADR exhaustion / mean reversion: compare distance travelled from the day's low/high with the 20-day ADR; when price has used most of its ADR the "room" is slim; on days that exceed 100% ADR, trail rather than cap targets and wait for "round-number rejection" — [FXNX](https://fxnx.com/en/blog/trading-xauusd-adr-how-master-gold-s-volatility-ceiling)
- Indicators named for 2026 gold strategies: ATR for stop distance; volume above its 5-period average to validate breakouts (low-volume breakouts "frequently reverse") — [ThinkMarkets](https://www.thinkmarkets.com/en/trading-academy/commodities/gold-trading-strategy-2026/)
- News handling at the NY open and US releases (NFP, CPI, FOMC) fall almost entirely inside the NY AM window — [Backtrex](https://backtrex.com/en/blog/new-york-killzone-ict-liquidity-sweep-strategy-guide)
- Skepticism exists in the wild: an MQL5 blog post is titled "Eleven viral gold strategies on one scoreboard: ten lost as taught" (title seen in listing only; article not read) — [MQL5 blogs listing](https://www.mql5.com/en/blogs/post/784044)

### Inferences
- Strategy-to-fields map for page templates (derived from the rule sets above):

| Strategy | Key parameters to pre-print | Fields to log per trade |
|---|---|---|
| Asian-range / London breakout | Asian window used, breakout window, confirmation timeframe (M15 close), ATR stop multiple, R target, news filter minutes | Asian high, Asian low, range size ($), range as % of ADR, breakout direction, close-outside Y/N, retest Y/N, news within 30 min Y/N |
| NY opening-range breakout | Range duration (5/15/30 min), open reference (08:20 COMEX-style, 08:30 data, 09:30 equities) | OR high/low, OR size ($), breakout time, false-break first Y/N, volume confirmation |
| ICT / SMC sweep-reversal | Kill zone times in ET and local, HTF bias | Liquidity swept (Asian H/L, PDH/PDL, equal highs/lows), displacement Y/N, entry type (FVG / order block), stop beyond sweep ($), target liquidity, HTF bias aligned Y/N, DXY direction |
| London fix / benchmark moves | 10:30 and 15:00 London auction times | Minutes to/from auction, pre-auction direction, post-auction reaction |
| Round-number S/R | Step size ($50 / $100 levels) | Level, number of prior touches, rejection wick size ($) |
| News trading | Event, ET time, prop-firm restriction window | Event, forecast vs actual, spread at entry, slippage ($), time from release to entry |
| MA trend following | MA lengths and timeframe | MA alignment, pullback depth, trailing-stop method |
| Scalping | Max spread allowed, session only | Spread at entry, hold time, trades this session, costs as % of R |
| ADR exhaustion / mean reversion | ADR lookback | % ADR used at entry, distance to round number |

- Because backtest claims in this niche are unverifiable and at least one independent write-up reports most "viral" gold strategies losing as taught, a backtesting workbook (user tests the rules on their own data) is a more defensible product than printing win rates.

### Gaps
- No reliable primary source found for parameters of "London fix" trading, round-number support/resistance, moving-average trend following or gold scalping specifically on gold; rows above for those are design inferences, not documented rule sets.
- No independent, peer-reviewed performance evidence found for any of the retail strategies listed.
- The MQL5 "eleven viral strategies" article content was not read (title only).

---

## 4. Feature inventory of leading digital journals and best-selling printable/Etsy journals; what translates to paper

### Takeaway
Digital journals converge on the same core: per-trade record with setup tag, R-multiple, MAE/MFE, rule-adherence flag and mistake tag, plus session/day-of-week analytics, playbook/strategy cataloguing, checklists, daily notebook and weekly review; the pieces that translate best to paper are fixed-menu tags, R arithmetic, pre-trade checklists and a short weekly review, while auto-import, replay and large-sample analytics do not. One published printable (ProEA) shows a complete paper structure in six page types and states paper suits traders taking a few trades a day.

### Cited Findings

**Edgewonk (single plan $197/12 months or $35/month, all features)** — [Edgewonk pricing](https://edgewonk.com/pricing)
- Journal features: tagging and filtering, track setups and strategies, commissions and fees, mistake tracking, notebook, image upload, setup checklists — [Edgewonk pricing](https://edgewonk.com/pricing)
- Analysis features: time performance, psychology analysis, profit calendar, MAE and MFE, performance ratios, drawdown analysis, losing-streak analysis, risk analysis, win-rate development, trading plans — [Edgewonk pricing](https://edgewonk.com/pricing)
- Unique features: trade management optimizer, strategy testing, performance simulator, missed-trades tracking, automated edge finder (weekly Sunday scan), session report cards, Tiltmeter (how often you break rules), portfolio page — [Edgewonk pricing](https://edgewonk.com/pricing)
- Metric definitions: R-multiple (entry 100, stop 90, exit 110 = +1R; exit 95 = −0.5R); MAE = largest drawdown while the trade was open; MFE = largest favourable excursion; "Efficiency" = share of positive vs negative entry / management / exit comments assigned to trades; Gain-to-Pain — [Edgewonk statistics deep dive](https://edgewonk.com/blog/a-deep-dive-into-edgewonk-performance-statistics)
- Review workflow: Tiltmeter column (green = following rules, red = frequent violations); under/over-performers by day, instrument; up to 20 custom tags with a Custom Statistics chart — [Edgewonk review guide](https://edgewonk.com/blog/edgewonk-review-guide)
- Individual checklists per setup; integrated trading diary for insights, emotions, lessons per session — [Edgewonk features](https://edgewonk.com/features)

**TradeZella (Basic $29/mo, Premium $49/mo per its own comparison page)** — [TradeZella comparison page, updated June 2026](https://www.tradezella.com/best-trading-journal)
- Modules: automated journal (500+ brokers and prop firms, notes, screenshots, voice memos), backtesting, trade replay, AI insights, Spaces (community), prop-firm sync — [TradeZella home](https://www.tradezella.com/)
- Journal components: customizable dashboard, trade log, daily journal, notebook with templates, reports; reports cover P&L, win rate, profit factor, day/time analysis, symbol breakdown, win vs loss comparison, risk metrics, drawdown tracking, performance by strategy or custom tag; Zella Score = 0–100 composite of profitability, risk management, consistency, discipline — [TradeZella trading journal](https://www.tradezella.com/trading-journal)
- Recommended per-trade entries: strategy name ("Strategies", formerly "Playbooks"), whether rules were followed (drives a Rule Adherence Score), tags such as session/time, confluence count (1 / 2 / 3+ factors), timeframe (1M–Daily), quality grade, emotion, one lesson; screenshots; weekly review of about 15–20 minutes built on strategy comparison, tags report, P&L calendar and R-multiple view — [TradeZella blog: what to write in a trading journal](https://www.tradezella.com/blog/what-to-write-in-trading-journal)
- Offers free downloadable Trading Journal Template, Trading Checklist and Trading Plan Template — [TradeZella home FAQ](https://www.tradezella.com/)

**Tradervue, TraderSync, TradesViz**
- Tradervue: free tier 30 trades/month, Silver $29.95/mo, Gold $49.95/mo (per competitor page) — [TradeZella comparison](https://www.tradezella.com/best-trading-journal); automated trade charts, commission reports, liquidity reports; no psychology analysis and no MetaTrader sync according to a competitor-owned review — [Tradeciety (publisher of Edgewonk)](https://tradeciety.com/best-online-trading-journals)
- TraderSync: Pro $29.95/mo, Elite $79.95/mo; Cypher AI pattern analysis on Elite; trade replay — [TradeZella comparison](https://www.tradezella.com/best-trading-journal)
- TradesViz: claims 600+ statistics, custom dashboards, replay, simulators, rule-based backtester, prop-firm tracking, 250+ brokers/platforms; free plan for stock traders — [TradesViz comparisons](https://www.tradesviz.com/comparisons/). Prop-firm module tracks drawdown limits, daily loss limits (worst daily loss, breach count, per-day breakdown), profit targets and consistency rules, with a "Challenge Mode" simulator overlay showing drawdown buffer, P&L, profit target and daily loss remaining — [TradesViz prop firm journal](https://www.tradesviz.com/prop-firm-journal/)
- Note: all cross-product comparisons above come from the vendors themselves and are biased toward the publisher.

**Notion / Excel / gold-specific digital**
- A Notion creator who trades XAUUSD publishes free gold-oriented journal templates tailored to specific broker and prop-firm accounts — [Notion: Mike's Trading Journal](https://www.notion.com/@miketradingjournal)
- A free Notion "Prop Firm Challenge Tracker": enter the firm's rules once, log P&L daily, see balance and distance from profit target — [Notion template](https://www.notion.com/templates/prop-firm-challenge-tracker?srsltid=AY6E9615HW_cGEvlRAGEjXcdP2e2XwN7zhwkEswcwfDeCt5eKb6pmVVa)
- A gold trade-tracker spreadsheet circulating on Scribd uses columns: date, trade number, lot size, entry price, stop loss, take profit, exit price — [Scribd Gold Trade Tracker](https://www.scribd.com/document/859410710/Gold-Trade-Tracker)

**Printable / paper products**
- ProEA printable journal (six A4 pages, free): (1) guide with R formula, mistake tags and three filled example rows; (2) daily trade log, landscape, 18 rows; (3) "one trade, studied" page (before entry, after exit, chart sketch box, lesson) for best, worst and any rule break; (4) "ten yeses" pre-trade checklist plus setup menu and limits; (5) weekly review with five numbers, mistake tags, setups, one rule for next week; (6) month on one page (each day's R and trade count) — [ProEA Lab, 29 Oct 2026](https://proea.app/en/blog/trading-journal-pdf)
- Its 14 daily-log columns: #, date/time, symbol, long/short, setup (from a closed menu), entry, initial stop, exit, size, risk (money), result (net of commission and swap), R, plan Y/N, mistake tag (from a fixed list); the spreadsheet version adds target, win/loss, fees, notes, screenshot link — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Its 10 pre-trade checks: setup is on my menu; reason written in one line; stop where the idea is wrong; risk is my fixed amount or less; target/exit rule written; no unplanned news in next 30 minutes; under daily loss limit and not a revenge trade; spread and commission normal for this market and hour; does not double an existing risk; fine with it if it stops out. Below it: setup menu (five setups, when valid, where the stop goes) and limits (risk per trade, daily loss limit, max trades per day, action after two consecutive losses). Skipped trades are logged too — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Its weekly review's five numbers: total trades (under 20 = treat as a hint); expectancy in R per trade; average R of plan-Y vs plan-N trades; largest loss in R; profit factor — then count mistake tags, total each setup's R, and write one rule for next week — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Paper vs spreadsheet vs app per the same source: paper suits "a few trades a day"; "past about ten trades a day, the arithmetic becomes the reason the review doesn't happen"; about 28 pages a month for a weekday trader (20 daily logs, a few trade pages, four reviews, a calendar); a bound book "holds the same pages, and some traders write more in one" — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- The example gold row in that PDF shows a gold loss of −1.12R caused by $0.50/oz slippage plus $2 fees — i.e. costs and slippage are logged net in R — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Etsy has a "forex gold journal" market category; an example listing: "Forex Trading Journal Printable | Daily, Weekly, Monthly Trade Log (PDF)" at $5.63 digital download — [Etsy market page](https://www.etsy.com/market/forex_gold_journal?page=3). Etsy prop-firm items: "Printable PDF Trading Planner" tracker $7.99; "Prop Firm Trading Journal Google Sheets & Excel, Challenge Tracker, Daily Loss Limit, Lot Size Calculator, Funded Trader Spreadsheet" $12.67 sale price — [Etsy prop firm tracker](https://www.etsy.com/market/prop_firm_challenge_tracker%2C?page=2); [Etsy prop firm risk management](https://www.etsy.com/market/prop_firm_challenge_risk_management?page=2)
- Amazon paperbacks: a forex log book of 120 pages, 8.5 × 11 in, positioned for "live trading & backtest" — [Amazon B0BSJHHF2V](https://www.amazon.com/Forex-Trading-Log-Book-Backtest/dp/B0BSJHHF2V); a sibling title records 599 trades over 120 log pages, 5 trades per page with notes space — [Amazon.nl B0BLQW2884](https://www.amazon.nl/-/en/Forex-Trading-Journal-Backtest-Strategy/dp/B0BLQW2884); a multi-asset "Trading Journal: A Complete Logbook for Forex, Stock Market, Options..." — [Amazon B0DPHPX28S](https://www.amazon.com/Trading-Journal-Complete-including-trading-related/dp/B0DPHPX28S)
- A dated competitor already exists: "2027 Trader's Weekly Planner: A Dated Weekly Trade Log with U.S. Market Holidays, FOMC Meeting Dates and Monthly Performance Reviews" (Seeknoter, paperback, $12.99), seen at #27 in Amazon's New Releases in Online Trading & Investing — [Amazon new releases](https://www.amazon.com/gp/new-releases/books/886504)

### Inferences
- Translates well to paper: fixed setup menu and fixed mistake-tag list (countable by hand); risk written before entry; R-multiple; plan followed Y/N (paper equivalent of Tiltmeter / Rule Adherence Score); MAE and MFE in $/oz and in R (two extra boxes per trade); entry/management/exit grades (Edgewonk "efficiency", Elder grades); confluence count; session tag; emotion before/after; chart sketch box or "screenshot file name" line; missed/skipped-trade log; per-setup checklist; daily goal and end-of-day grade; weekly five-number review; monthly calendar of daily R; tally tables (R by setup, by session, by weekday); hand-drawn equity curve in R; drawdown and losing-streak tracker.
- Translates poorly: broker auto-sync, tick replay, automated backtests, AI summaries, large-sample filters, liquidity/commission reports, composite scores that need computation.
- No gold-specific bound journal with gold mechanics (lot/tick tables, session clock, LBMA/COMEX/SGE events, ATR-scaled stops) surfaced in searches; listings found are generic forex/multi-asset logs, and gold appears only as a keyword. This suggests the gold-specific layer is the differentiator, but absence in my searches is not proof of absence on Amazon.
- Paper capacity guidance from the ProEA numbers: 18 rows per landscape page; about 28 pages per month; so a 90-day (quarterly) book of roughly 90–120 pages is consistent with the 120-page Amazon format.

### Gaps
- Could not retrieve best-seller rankings, review counts or page-by-page contents of top Etsy printable journals or Amazon trading log books (only titles, prices and a few specs), so "best-selling" feature sets are not verified.
- Tradervue and TraderSync feature pages were not read directly; their details come from competitors' comparison pages.
- No data found on which journal features measurably improve trader results.

---

## 5. Risk management content: gold position sizing, lookup tables, prop-firm rule tracking

### Takeaway
Gold position sizing reduces to lots = risk in dollars ÷ (stop distance in $/oz × ounces per lot), which is easy to pre-compute as a paper lookup grid; prop-firm tracking needs fields for daily loss limit (equity-based, reset at a firm-specific clock time), maximum loss (static or trailing), profit target, minimum/profitable days, consistency percentage and news windows, and the rules differ by firm, program, phase and even account size, so pages must be fill-in rather than pre-printed.

### Cited Findings

**Position sizing**
- Worked examples: risking 1% ($10) with a $10 stop gives 0.01 lots (pip value per lot $10 under the $0.10 pip convention) — [ForexOp](https://forexop.com/gold-lot-size-calculator/). Risk $100 with a $5.00 stop: one lot would lose $500, so $100 ÷ $500 = 0.20 lots (20 oz) — [TradeBB](https://www.tradebb.ai/tools/xauusd-lot-size-calculator)
- R is computed net of commission and swap; risk is "the loss at the initial stop, in money", written before entry — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Tharp-style sizing: standardize risk as a fixed percent of equity (e.g. 1%) per trade; position size = amount risked ÷ risk per unit — [Van Tharp Institute](https://vantharpinstitute.com/van-tharp-teaches-position-sizing-strategies-and-risk-management/?srsltid=AY6E962KOWmKraB194NZfhyaRR4Vy11iPJRSt5LSOJLLqOraJUJMml7V)
- Elder: 2% Rule = never risk more than 2% of account equity on any single trade (a maximum; professionals risk less); 6% Rule = when losses for the month plus risk on open trades reach 6% of the equity at the start of the month, no new trades for the rest of that month — [Elder, The New Trading for a Living (PDF copy)](https://sushilparajuli.com/wp-content/uploads/2024/02/The-new-trading-for-a-living-psychology-discipline-trading-tools-and-systems-risk-control-and-trade-management.-Elder-Alexander.-John-Wiley-1991.-ISBN-9781118963685.-SA7-Unit-10.pdf); [Elder, Come Into My Trading Room (PDF copy)](https://healholistic.wordpress.com/wp-content/uploads/2013/08/come-into-my-trading-room-alexander-elder.pdf)
- ICT gold educators suggest 1% risk, 0.5% on funded accounts — [Complete Trader's Edge](https://completetradersedge.com/ict-trading-gold-xauusd-kill-zones/)

**FTMO (primary source)**
- 2-Step Challenge: profit target 10% then 5%; Maximum Daily Loss 5% and Maximum Loss 10% of initial simulated capital (e.g. $100,000 account: $5,000 daily, $10,000 total, floor $90,000) — [FTMO 2-Step](https://ftmo.com/en/2-step-challenge/); [FTMO how it works](https://ftmo.com/en/how-it-works/)
- Maximum Daily Loss is measured on equity (balance + open P/L ± swaps − commissions), so open losses, swaps and commissions count — [FTMO Trading Objectives](https://ftmo.com/en/trading-objectives/)
- 1-Step Challenge: Maximum Daily Loss 3%; Maximum Loss 10% on an end-of-day trailing basis — [FTMO blog: drawdowns](https://ftmo.com/en/blog/drawdowns/)
- News: on the funded FTMO Account (standard type) you must not open or close trades on the targeted instruments within 2 minutes before and 2 minutes after restricted releases; positions opened more than 2 minutes before may be held; the restriction does not apply to Swing-type accounts — [FTMO FAQ: Can I trade news?](https://ftmo.com/en/faq/can-i-trade-news/); [FTMO FAQ: Swing account](https://ftmo.oanda.com/faq/what-is-the-swing-account-type-and-how-does-it-work/). During Challenge and Verification the 2-minute rule can be ignored — [FTMO blog: tips](https://ftmo.com/en/blog/tips-for-completing-the-ftmo-challenge-how-to-avoid-mistakes/)
- FTMO's own advice: do not set a stop exactly at the loss limit because slippage, commissions and swaps can breach it; consider stopping at 4% when the limit is 5% — [FTMO blog: tips](https://ftmo.com/en/blog/tips-for-completing-the-ftmo-challenge-how-to-avoid-mistakes/)

**FundedNext (primary source)**
- CFD programs (Stellar): 2-Step = targets 8% then 5%, daily loss 5%, max loss 10% static from initial balance, minimum 5 trading days per phase, news trading allowed, EAs allowed; 1-Step = daily 3%, max 6%, 2 days; Lite = daily 4%, max 8%; Instant = no daily limit, max 6% — [FundedNext Stellar 2-Step (USA page)](https://fundednext.com/usa/cfds/stellar-2-step)
- Stellar Lite: daily loss tracks equity as well as balance; a 40% consistency rule applies to the on-demand payout option — [FundedNext blog: Stellar Lite](https://fundednext.com/blog/fundednext-cfds-stellar-lite-explained)
- Futures programs: dollar-based limits (e.g. Rapid Daily 50K: daily loss $1,000, max loss $2,000, profit target $3,000); daily loss limit is a soft breach on Rapid/Direct and resets 5:00 PM CT; maximum loss trails the highest end-of-day balance and locks at initial balance; consistency rule = largest single day at or under 40% of total profit (on some models); inactivity rule — [FundedNext futures trading objectives](https://fundednext.com/general-rules/futures/trading-objectives)

**The5ers (primary plus third-party trackers — conflicting details)**
- High Stakes (2-step): 5% daily loss terminates the account; 10% overall maximum loss; 3 profitable days minimum; overnight and weekend holding allowed; news trading within two minutes of high-impact events restricted — [The5ers program overview 2026](https://the5ers.com/challenge-programs-bootcamp-high-stakes-hyper-growth-explained/). The same page gives the profit targets as "8% Step 1, 5% Step 2" in a table and "10% in Phase 1 and 5% in Phase 2" in text.
- Third-party trackers explain this as two tiers: "New" 10% then 5%, "Classic" 8% then 5%; $50K and $100K accounts have 4% daily and 8% max; a profitable day = closed profit of at least 0.5% of initial balance; daily loss = 5% of the higher of start-of-day balance or equity, reset at 00:00 MT5 server time (GMT+2 / GMT+3); no order execution from 2 minutes before to 2 minutes after high-impact news, profits made there are deducted — [Consistry](https://www.consistry.com/prop-firm-rules/the5ers); [Pipster](https://www.pipster.io/research/firms/the5ers) (third-party; verify on the5ers.com)
- Hyper Growth / Bootcamp: news trading permitted but bracketing strategies around news prohibited — [Prop Firm Match rules summary](https://propfirmmatch.com/prop-firm-rules) (aggregator AI summary)

**General prop-rule facts**
- Identical terms ("daily drawdown", "consistency rule") mean different things across firms; the consistency rule is described as the most commonly violated technical requirement — [FundedFast](https://fundedfast.com/learn/prop-trading/prop-firm-rules)
- What a journal must store to model a prop account: exact firm, program, phase, reset clock and active limits; drawdown types are static, end-of-day trailing, or intraday trailing — [Traders Second Brain](https://traderssecondbrain.com/guides/prop-firm-comparison); [Prop Firm Pine Scripts rules database (June 2026)](https://propfirmpinescripts.com/compare/rules-database.html)

### Inferences
- Lookup grid (arithmetic: lots = risk $ ÷ (stop $/oz × 100); assumes 100 oz per lot; round down to 0.01):

| Risk $ \ Stop ($/oz) | $5 | $10 | $15 | $20 | $30 | $50 |
|---|---|---|---|---|---|---|
| $25 | 0.05 | 0.02 | 0.01 | 0.01 | — | — |
| $50 | 0.10 | 0.05 | 0.03 | 0.02 | 0.01 | 0.01 |
| $100 | 0.20 | 0.10 | 0.06 | 0.05 | 0.03 | 0.02 |
| $250 | 0.50 | 0.25 | 0.16 | 0.12 | 0.08 | 0.05 |
| $500 | 1.00 | 0.50 | 0.33 | 0.25 | 0.16 | 0.10 |
| $1,000 | 2.00 | 1.00 | 0.66 | 0.50 | 0.33 | 0.20 |

- Futures equivalents: contracts = risk $ ÷ (stop $/oz × ounces per contract), i.e. ÷ stop for 1OZ, ÷ (stop × 10) for MGC, ÷ (stop × 100) for GC. With 2026's median daily range near $100, a $10 stop is about one-tenth of a typical day — worth a caution box.
- A second grid converting account size × risk % into risk dollars (e.g. $5k / $10k / $25k / $50k / $100k × 0.25% / 0.5% / 1% / 2%) lets the reader chain two lookups without a calculator.
- Prop-challenge logbook page fields supported by the rule pages: firm / program / phase / account size; profit target $; daily loss limit $ and how it is calculated (balance vs equity; of initial vs of day-start); daily reset clock (server time and local); max loss floor and type (static / EOD trailing / intraday trailing); minimum days / profitable days (with threshold); consistency % and "largest day so far ÷ total profit"; news window and which account types; weekend/overnight permission; max risk per trade. Daily row: start equity, today's limit level, low-water equity, closed P&L, distance to target, distance to max-loss floor, rule check Y/N.
- A personal buffer line ("I stop at __% of the daily limit") reflects FTMO's own 4%-of-5% advice.

### Gaps
- FundedNext news-trading restrictions on funded (as opposed to challenge) accounts and for non-US entities were not verified; the "news trading allowed" line is from the USA Stellar 2-Step page only.
- The5ers details beyond the program overview come from third-party trackers; the5ers.com High Stakes page itself returned only fragments.
- Futures prop firms (Topstep, Apex, etc.) rules appear only in a third-party table and were not verified against primary pages; not reported in detail.
- No source found for typical retail leverage/margin-call practice specifically on gold beyond the IC Markets sheet.

---

## 6. Trading psychology / performance literature: what to journal and how to review (frameworks usable as page structures)

### Takeaway
The literature gives directly printable structures: Steenbarger's goal-first daily journal with an end-of-day grade; Douglas's five truths and seven principles plus thinking in fixed trade samples; Tharp's R-multiples and expectancy; Elder's 2% and 6% rules and entry/exit/trade grades with before-and-after charts; and Bellafiore's PlayBook template of market context, setup variables, trade management and trade review.

### Cited Findings
- Steenbarger, journal format: common faults are vague intentions without a concrete action and journals that only vent negatives; recommended format: (1) write trading rules in advance (sizing, entries, exits, stops, scaling); (2) start each day's entry with specific goal(s) drawn from the previous day's or week's trading and from the rules — either fixing a mistake or building on something done right; (3) rehearse the goal before the open; (4) at day end give yourself a grade on the goals and the reason; (5) record daily P/L next to the grade so you can see how performance moves with grades. The journal should also capture what was done right, not only mistakes — [TraderFeed, March 2008](http://traderfeed.blogspot.com/2008/03/formatting-your-trading-journal-for.html)
- Steenbarger also lists inconsistency (entries sometimes detailed, sometimes sketchy) among common journaling mistakes — [TraderFeed, May 2019](http://traderfeed.blogspot.com/2019/05/trading-psychology-techniques-1-keeping.html)
- Douglas, Five Fundamental Truths: (1) anything can happen; (2) you don't need to know what is going to happen next to make money; (3) there is a random distribution between wins and losses for any given set of variables that define an edge; (4) an edge is nothing more than an indication of a higher probability of one thing happening over another; (5) every moment in the market is unique — [ForexMentor quoting Trading in the Zone](https://www.forexmentor.com/forex-trading-articles/trading-consistently.html)
- Douglas, Seven Principles of Consistency: I objectively identify my edges; I predefine the risk of every trade; I completely accept the risk or I am willing to let go of the trade; I act on my edges without reservation or hesitation; I pay myself as the market makes money available to me; I continually monitor my susceptibility for making errors; I understand the absolute necessity of these principles and therefore never violate them — [ForexMentor](https://www.forexmentor.com/forex-trading-articles/trading-consistently.html). One summary maps them to moments: before the session, before entry, at entry, during the trade, after the trade (journal), always — [XBTFX summary](https://xbtfx.com/blog/trading-in-the-zone-summary/)
- Thinking in sample sizes of 20 trades (monitoring the result of the last 20 trades instead of the day or week) as a Douglas-derived practice — [EminiMind](https://eminimind.com/think-like-a-trader-7-principles-of-consistency/) (secondary source)
- Tharp: R-multiple = result ÷ initial risk; Expectancy = (win rate × average win) − (loss rate × average loss), or in R: p × average win R − (1 − p) × average loss R — [PnL Ledger](https://www.pnlledger.com/expectancy-r-multiples-the-plain-english-guide/); [CrossTrade](https://crosstrade.io/learn/performance-metrics/r-multiple); position sizing standardizes R across trades — [Van Tharp Institute](https://vantharpinstitute.com/van-tharp-teaches-position-sizing-strategies-and-risk-management/?srsltid=AY6E962KOWmKraB194NZfhyaRR4Vy11iPJRSt5LSOJLLqOraJUJMml7V)
- Elder: 2% Rule and 6% Rule (see section 5); a trader's spreadsheet with an exit grade that rates the exit as a percentage, and a trade rating expressed as the share of the channel captured (example in the book: "Trade rating 45%") — [Elder, Come Into My Trading Room (PDF copy)](https://healholistic.wordpress.com/wp-content/uploads/2013/08/come-into-my-trading-room-alexander-elder.pdf)
- Bellafiore, The PlayBook: chapter structure and trade template built on The Big Picture, Intraday Fundamentals, Technical Analysis, Reading the Tape, Intuition, then Trade Management and Trade Review; motto "One Good Trade"; getting bigger in A+ setups — [Pearson sample pages of The PlayBook](https://ptgmedia.pearsoncmg.com/images/9780132937641/samplepages/0132937646.pdf). SMB's video on the PlayBook scorecard covers a variable checklist, bigger picture, technical analysis, trade management, trade review and a "PlayBook Report Card" — [SMB Capital YouTube](https://www.youtube.com/watch?v=AxRH21WmVP4). SMB states decisions rest on reading the tape, technical analysis and intraday fundamentals — [SMB Training blog](https://www.smbtraining.com/blog/what-is-your-big-picture)
- Practitioner echo of these ideas in a paper tool: plan-followed Y/N split of results, one rule for next week, logging skipped trades — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)

### Inferences
- Page structures derivable from the sources:
  - "My rules" page (Steenbarger prerequisite; Douglas principle 1): sizing, entry, exit, stop, scaling, daily limits — filled once.
  - Daily page: today's one or two process goals (from yesterday / from rules) → pre-open rehearsal tick → trades → end-of-day grade A–F with reason → daily P/L and R next to the grade → one thing done right → tomorrow's goal.
  - Douglas card: five truths and seven principles as a printed pre-session read-through with a seven-box self-check keyed to before session / before entry / at entry / during / after.
  - 20-trade sample sheets: rows 1–20 with R result and plan Y/N, footer with win rate, average win R, average loss R, expectancy, largest loss; the next sample starts on a new sheet.
  - Elder risk ledger: monthly page with start-of-month equity, 2% and 6% dollar lines, running month loss plus open risk, "stop trading" trigger; trade grade boxes (entry, exit, overall % of range/channel captured).
  - PlayBook (setup catalogue) page adapted to gold: Big Picture (DXY, real yields, event risk, HTF trend), Intraday Fundamentals (today's catalyst: data, Fed speaker, geopolitics), Technical Analysis (levels, Asian range, PDH/PDL, round numbers), Reading the Tape (how price behaved at the level: sweep, displacement, spread), Trade Management (stop, scale, trail rules), Trade Review (what I did well / would do better), plus chart sketch box and an A+/A/B grade.
- Mapping Bellafiore's equity-oriented "intraday fundamentals" and "reading the tape" to gold is my adaptation; the book's own examples are stocks.

### Gaps
- Steenbarger's "report card" and "solution-focused" templates from The Daily Trading Coach were not retrieved; only blog posts were read.
- Tharp's SQN formula and his full trade-log recommendations were not retrieved from a primary source.
- Elder's exact definitions of entry grade and exit grade (position within the day's range) were only partially visible in the PDF excerpt; verify against the book before printing formulas.
- Douglas's own 20-trade exercise text was not retrieved from the book; the sample-size idea is cited from a secondary blog.

---

## 7. Complementary tools beyond a journal that exist in other niches and could be adapted to gold

### Takeaway
Evidence was found for five adjacent product types already sold or given away — dated trader planners with FOMC dates, backtest log books, prop-firm challenge trackers, checklist/trading-plan templates and "filled-in examples" playbooks — none of which appeared in gold-specific paper form; flashcards, 90-day challenge trackers and tax ledgers were not evidenced in this research and remain ideas only.

### Cited Findings
- Dated annual planner: "2027 Trader's Weekly Planner: A Dated Weekly Trade Log with U.S. Market Holidays, FOMC Meeting Dates and Monthly Performance Reviews", paperback $12.99, ranked #27 in Amazon New Releases (Online Trading & Investing) when seen — [Amazon new releases](https://www.amazon.com/gp/new-releases/books/886504)
- Backtest log books: 120-page 8.5 × 11 in forex log book marketed for live trading and backtesting — [Amazon B0BSJHHF2V](https://www.amazon.com/Forex-Trading-Log-Book-Backtest/dp/B0BSJHHF2V); 599 trades over 120 pages at 5 trades per page — [Amazon.nl B0BLQW2884](https://www.amazon.nl/-/en/Forex-Trading-Journal-Backtest-Strategy/dp/B0BLQW2884)
- Digital backtesting/replay is a standard journal add-on (TradeZella backtesting and trade replay; Edgewonk strategy testing and performance simulator; FX Replay) — [TradeZella](https://www.tradezella.com/); [Edgewonk pricing](https://edgewonk.com/pricing); [FX Replay YouTube](https://www.youtube.com/watch?v=s4BdjyeAd7A)
- A do-it-yourself data method exists for gold statistics: export XAUUSD D1 bars from MetaTrader 5 (View → Symbols → Bars → Export), compute high−low, group by year, add ATR(14) — [MQL5 blog](https://www.mql5.com/en/blogs/post/778649)
- Prop-challenge trackers: Etsy printable PDF tracker $7.99 and Google Sheets/Excel prop journal with daily-loss-limit tracker and lot-size calculator $12.67 — [Etsy](https://www.etsy.com/market/prop_firm_challenge_tracker%2C?page=2), [Etsy](https://www.etsy.com/market/prop_firm_challenge_risk_management?page=2); free Notion tracker — [Notion](https://www.notion.com/templates/prop-firm-challenge-tracker?srsltid=AY6E9615HW_cGEvlRAGEjXcdP2e2XwN7zhwkEswcwfDeCt5eKb6pmVVa); a free template where "you type your firm's four limits once" and each session shows target remaining, drawdown headroom and daily-limit status — [RizeTrade](https://rizetrade.com/trading-journal-template); a free Excel prop journal adding six columns (account, daily loss limit, day's figures) — [ProEA prop firm journal](https://proea.app/en/blog/prop-firm-trading-journal)
- Trading-plan / checklist templates offered as free lead magnets: Trading Journal Template, Trading Checklist, Trading Plan Template — [TradeZella](https://www.tradezella.com/)
- "Worked examples" guide as a paid companion: The Trading Journal Playbook, 30-page PDF, $19, with 13 filled-in entries across forex, gold, an index CFD, a partial close, a prop-firm evaluation day, a skipped trade and a backtest, plus the pre-trade checklist and weekly/monthly review arithmetic — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Monthly "month on one page" calendar of daily R and trade count as a standalone sheet — [ProEA Lab](https://proea.app/en/blog/trading-journal-pdf)
- Missed-trades tracking and session report cards exist as digital features — [Edgewonk pricing](https://edgewonk.com/pricing)

### Inferences
- Product-line candidates and the gold-specific content each could carry (design proposals built from sections 1–6):
  1. Gold Trading Journal (undated, quarterly, about 120 pages): setup pages (instrument, contract size, pip convention, broker server time, swap), gold day clock, lot/tick tables, position-size grids, daily goal + trade log + grade, one-trade study pages, weekly five-number review, month-on-a-page.
  2. Gold Backtesting Workbook: strategy definition sheet (parameters from section 3 table), 20-trade or 100-trade sample logs in R, session and weekday tally grids, ADR/ATR recording sheet with the MT5 export method, results summary (win rate, expectancy, profit factor, max drawdown, longest losing streak).
  3. Gold Trading-Plan Builder: rules pages (Steenbarger), Douglas principles card, Elder 2%/6% ledger, PlayBook pages adapted to gold, setup menu and per-setup checklists.
  4. Prop-Challenge Logbook for gold traders: rule sheet per account/phase, daily equity/limit rows, consistency calculator, news-window planner keyed to CPI/NFP/FOMC.
  5. Dated Yearly Gold Macro Planner (renewable annually): 2027 FOMC/SEP/blackout, NFP, CPI, COT Fridays, WGC quarterly report markers, monthly seasonality table with user-updated column, weekly macro dashboard row, LBMA/SGE/COMEX clock page. Must be re-verified each autumn because the Fed revised the 2027 schedule in November 2026.
  6. Quick-reference card / flashcards: lot and tick values, session clock, kill-zone times, checklist — compact versions of the reference tables.
- A direct dated competitor (generic, not gold-specific) already exists at $12.99, so the dated gold planner's differentiation would rest on gold-specific data (COT, LBMA/SGE/COMEX clock, WGC releases, seasonality table), not on FOMC dates alone.

### Gaps
- No evidence gathered on chart-pattern flashcards, 90-day challenge trackers or tax/performance ledgers as existing products (no listings retrieved); they are untested ideas here.
- No sales volumes, review counts or pricing distributions for any of these product types; the Amazon rank cited is a single snapshot.
- Tax-ledger content would be jurisdiction-specific (not researched).
- 2027 market-holiday calendars for COMEX, LBMA and SGE (needed for a dated planner) not retrieved.
