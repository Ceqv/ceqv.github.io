# Round 2: 15 new project ideas (ranked by wow per effort)

Written 2026-12-17 by the idea lead. Every data source below was fetched from this sandbox on 2026-12-17. The sample line is what came back. House structure, as in `docs/review/fresh-eyes.md` §1.3: **one question → one toy → "So…?" answer card**.

**What is reachable** (checked): `api.statbank.dk/v1` (all 2,297 tables), `opendataapi.dmi.dk/v2` (climateData countryValue only goes back to 1991–2011, so DMI is weak for new ideas), `raw.githubusercontent.com`, PyPI and npm, and `api.github.com`.
**What is blocked** (proxy 403): `dst.dk` web, `api.energidataservice.dk`, `nationalbanken.dk`, `stooq`, Yahoo Finance, `data.ecb.europa.eu`.
**Dead ends:**
- StatBank has **no names tables** (Noah, Maria and so on live on dst.dk/navne, which is blocked, and I found no GitHub mirror).
- The DMI sunshine series starts in 2011.
- Energinet data is blocked.

**Already used by existing projects, so avoid duplicates:** PRIS01, PRIS111 and PRIS113 (Christmas food CPI is already inside julefrokost and risalamande), DNRENTM, DNVALM, MPK3, and the DMI snow data.

StatBank call pattern for every idea:
`https://api.statbank.dk/v1/data/<TABLE>/CSV?lang=en&<VAR>=<codes>&Tid=<periods>`
Codes can be `*` and the response is `;`-separated. Percent-encode Danish variable names (`OMRÅDE` → `OMR%C3%85DE`). Cells hold `..` when a value is suppressed, so parse with `pd.to_numeric(errors="coerce")`.

## Ranked list

| # | slug | category | question | data | effort |
|---|------|----------|----------|------|--------|
| 1 | christmas-birthdays | Danish Christmas | Is Christmas Eve the worst day to be born in Denmark? | StatBank FODDAG + BEV3A | S |
| 2 | black-friday-vs-christmas | Danish Christmas | Has Black Friday stolen Christmas? | StatBank DETA212A | S |
| 3 | christmas-trade-balance | Danish Christmas | Is Denmark a net exporter of Christmas? | StatBank KN8Y + KN8MEST (CN 06042020 etc.) | S–M |
| 4 | julerally | Finance | Does the Danish stock market leave a present under the tree? | StatBank MPK13 | S |
| 5 | wedding-dates | Free choice | Will Danes stampede to the altar on 26-06-26? | StatBank VIEDAG | S–M |
| 6 | last-petrol-car | Free choice | When will the last petrol car leave Danish roads? | StatBank BIL51 + BIL10 | M |
| 7 | lyset-vender | Danish Christmas | When do Danish afternoons actually start getting lighter? | Astronomy (NOAA solar algorithm), no data | S |
| 8 | juleferie-optimizer | Danish Christmas | How few vacation days buy you the longest juleferie? | Calendar computation, no data | S |
| 9 | nissevenner-hat | Danish Christmas | What are the odds someone draws their own name from the nissevenner hat? | Simulation + exact maths | S |
| 10 | flat-vs-stocks | Finance | Would a Copenhagen flat have beaten Danish stocks? | StatBank EJ56 + MPK13 + PRIS8 | M |
| 11 | julebonus-tax | Finance | How much of your Christmas bonus do you keep, and does your kommune matter? | StatBank PSKAT + 2026 state rates from skat.dk | M |
| 12 | coalition-builder | Free choice | How small a swing would have flipped the 2026 Folketing election? | StatBank FVPANDEL + FV26TOT | M |
| 13 | salary-guess | Finance | Can you guess what Danes earn? | StatBank LONS20 | S–M |
| 14 | julehjerter | Danish Christmas | How many different flettede julehjerter can you weave, and which ones fall apart? | Combinatorics, no data | M–L |
| 15 | christmas-hot100 | Free choice | When did Christmas songs take over the charts? | tidytuesday Billboard 2021-09-14 + 2019-12-24 | M |

Mix: 7 Danish Christmas/winter (1, 2, 3, 7, 8, 9, 14), 4 Finance (4, 10, 11, 13) and 4 Free choice (5, 6, 12, 15).
Suggested build order: 1–9 tonight, all of which are S or S–M. Then 10–13. Then 14 and 15 if time is left.

---

## 1. christmas-birthdays
# Is Christmas Eve the worst day to be born in Denmark?
**Oneliner:** "I counted every Danish birth since 2007: 24 December is the rarest birthday after 29 February."
**Category:** Danish Christmas · **Data:** real · **Effort:** S

**Toy:** "Your birthday" date picker over a 12×31 heatmap of births per day (2007–2025, indexed to 100 = average day). It returns:
- your rank out of 365;
- "X % more/fewer babies than an average day";
- a second line: "you were probably conceived around …" (birth date minus 38 weeks), with the monthly conception curve highlighted.

**Why charts:**
1. **"Doctors take Christmas off"**: the 20 rarest days are all holidays (24/12, 25/12, 1/1, 26/12, 31/12, 1/5, Easter-adjacent days), against an average day.
2. **"Danes are conceived in the dark months, but not at Christmas itself"**: the monthly birth index (BEV3A, days-in-month adjusted) for 1901–30, 1950–79 and 1995–2025. The peak moved from spring births (summer conceptions) to July–August births, i.e. October–November conceptions. September, the month of "Christmas babies", is only slightly above average.
3. Optional: weekday effect, if derived. FODDAG has no weekday, so derive it from the date and year, because FODDAG is per year.

**Answer card (likely):** "Yes. Over 2007–2025, 24 December had 2,094 births, 67 % of an average day (3,086), the rarest real birthday in Denmark. 25 Dec (70 %), 1 Jan (73 %) and 26 Dec (74 %) follow. That is not because nobody conceives in March. Planned C-sections and inductions avoid holidays. What would change this: more spontaneous births, e.g. if fewer births were scheduled."

**Data (verified):**
- `https://api.statbank.dk/v1/data/FODDAG/CSV?lang=en&FDAG=D01,…,D31&FMAANED=001,…,012&Tid=*` (FDAG = day 1–31, FMAANED = month, Tid 2007–2025). Sample: `24.;December;2024;76` / `1.;December;2024;141`.
- `https://api.statbank.dk/v1/data/BEV3A/CSV?lang=en&BEVÆGELSEV=B02&Tid=*` (monthly live births 1901M01–2026M09). Sample: `Livebirths;1950M09;6322`.

**Risks:** FODDAG summed over years mixes weekdays. That is fine for a ranking, but say so. Exclude 29 Feb or normalise it by 1/4.

---

## 2. black-friday-vs-christmas
# Has Black Friday stolen Christmas?
**Oneliner:** "I compared November and December shop sales since 2015: for electronics, Black Friday already won."
**Category:** Danish Christmas (alternatively Finance) · **Data:** real · **Effort:** S

**Toy:** shop-type selector (all retail, electronics, clothing, cultural/leisure i.e. toys and books, supermarkets, …) plus a year slider. It shows a tug-of-war bar: "November X % above a normal month vs December Y %". A "crossover forecast" KPI fits a linear trend to (Dec − Nov) and says when November overtakes December: "already happened in 2025" or "around 20xx".

**Why charts:**
1. Nov and Dec index ÷ annual mean, 2015–2025, for the chosen shop type (two lines converging).
2. The December premium by shop type, 2015 vs 2025 (dumbbell chart).
3. The monthly profile of a "Christmas year": the whole 12-month index, to show that money moved from December to November rather than growing.

**Answer card (likely):**
- For electronics, yes: in 2025 November was 1.45× a normal month vs December 1.40×. In 2015 it was 1.11 vs 1.66.
- Toys and books lost most of their December spike (1.62 → 1.29).
- All retail: December's premium fell from 1.23 to 1.15 while November's rose from 1.02 to 1.11.
- Caveat: the index is nominal value, so price inflation affects both months equally.

**Data (verified):** `https://api.statbank.dk/v1/data/DETA212A/CSV?lang=en&BRANCHEDB25UDVALG=*&INDEKSTYPE=VAERDI&Tid=*` (2015M01–2026M10, 9 shop types; INDEKSTYPE VAERDI/MAENGDE plus seasonally adjusted variants). Computed sample, electronics G47003: `nov 2015 1.11 → 2025 1.45; dec 1.66 → 1.40`.

**Risks:** The series is short (11 Christmases). Online shops (G47009 / web) may not be included in all categories, so check what G47 covers. 2026 November lands around 10 Jan.

---

## 3. christmas-trade-balance
# Is Denmark a net exporter of Christmas?
**Oneliner:** "Denmark ships about 8 million Christmas trees a year and imports the lights to put on them: I did the Christmas trade balance."
**Category:** Danish Christmas · **Data:** real · **Effort:** S–M

**Toy:** "Pack the sleigh": a checklist of Christmas goods (trees, conifer branches/pyntegrønt, LED tree lights, glass baubles, other Christmas articles, Christmas stollen-type bakery). Each tick adds the item to export and import bars and a big KPI: "Christmas trade balance: +X mio. kr."

Second control, a country picker: "Danish trees sold in Germany: 3.2 million, ~Y per 100 inhabitants, Z kr. per tree".

**Why charts:**
1. Exported trees per year 2012–2025 (pieces) and the average export price per tree.
2. Top destination countries per 100 inhabitants vs total (the bar ranking changes, which is the fun part).
3. The shipping calendar: monthly exports 2016–2026 (all trees leave in Nov: 5.46 M of them in Nov 2024).

**Answer card (likely):** "Yes, by a mile. In 2025 Denmark exported 7.9 M Christmas trees (892 mio. kr., ~113 kr. each at the border) plus 183 mio. kr. of pyntegrønt. It imported about 53 mio. kr. of trees, ~50 mio. kr. of tree lights and ~215 mio. kr. of other Christmas articles. Net: about +750 mio. kr. of Christmas."

**Data (verified):**
- `https://api.statbank.dk/v1/data/KN8Y/CSV?lang=en&INDUD=1,2&VARE=06042020,06042040,94053100,94053900,95051010,95051090&LAND=*&ENHED=97,98,99&Tid=*`. INDUD 1 = imports, 2 = exports. ENHED 97 = pieces ("supplementary unit"), 98 = kg, 99 = DKK. Annual 1988–2025, but CN 06042020 "Fresh Christmas trees" only has data from 2012.
  Sample: `Exports;06042020 Fresh Christmas trees;Germany;Supplementary unit;2025;3152468`
- Monthly: `KN8MEST` (2016M01–2026M10, extra variable `DATAKILDE=TOT`). Sample: `Exports;06042020 …;Total;Supplementary unit;2024M11;5463457`.
- Populations for per-capita figures: `https://raw.githubusercontent.com/datasets/population/main/data/population.csv` (sample `Denmark,DNK,2025,6009169`).

**Risks:**
- Before 2012 the tree code was different (06049110/2x, mostly empty in the API), so start in 2012.
- Use DKK and pieces as published, and say "at the border (export value)", not the retail price.
- "Christmas articles" excludes candles. Keep the item list explicit.

---

## 4. julerally
# Does the Danish stock market leave a present under the tree?
**Oneliner:** "December was the Danish stock market's best month 73 % of the time since 1996. I checked whether that's a gift or a coincidence."
**Category:** Finance · **Data:** real · **Effort:** S

**Toy:** a 12-month toggle strip: "I only own Danish stocks in …" (default: December only; preset buttons "Sell in May", "Only Christmas", "Always"). It shows wealth from 100 kr. vs buy-and-hold, and a live **"Luck test"**: a permutation p-value, i.e. the share of 10,000 random sets of the same number of months that did at least as well.

**Why charts:**
1. Average return and hit rate by calendar month (bars with 95 % CI whiskers). December has the best hit rate, but every CI overlaps.
2. The 30 Decembers ranked as a strip (2008 and other bad ones visible).
3. The permutation distribution histogram with your strategy marked.

**Answer card (likely):**
- OMXC all-share, monthly 1996–2026: December averaged +1.7 % (log) vs +0.6 % for other months and was positive in 22 of 30 years.
- But the gap has a t-statistic of ~1.45. Random 1-month choices beat it often enough that it is a nice story, not a strategy.
- "What would change this: 30 more Decembers."

**Data (verified):** `https://api.statbank.dk/v1/data/MPK13/CSV?lang=en&TYPE=10&Tid=*` (TYPE 10 = OMXC total, end-1995 = 100, 1996M01–2026M10; also 60 = OMXC20, 85 = OMXC25, and sector codes, e.g. 35 = Health Care). Sample: `1996M01;106 / 2008M12;228 / 2026M10;1358`.

**Risks:**
- These are price indices without dividends. OMXC20 2024M12 = 2102 matches the known price index. Say so, or add ~2 %/yr dividend yield as a slider.
- Month-end values give monthly returns only, so no daily "Santa rally" window.
- Do not duplicate time-in-the-market. This one is about seasonality only.

---

## 5. wedding-dates
# Will Danes stampede to the altar on 26-06-26?
**Oneliner:** "On 12-12-12, 1,382 couples married in Denmark. I built a model that predicts how many will say yes on any date."
**Category:** Free choice · **Data:** real · **Effort:** S–M

**Toy:** pick any date, past or future up to 2030. A Poisson/negative-binomial GLM trained on 2007–2025 daily weddings predicts the count. The features are year, month, weekday, holiday, and "pretty date" flags (repeating digits, dd = mm, dd-mm = yy, palindromes). The toy explains the prediction as a waterfall: "Saturday ×4.1, August ×2.3, pretty date ×3.0 …". Past dates show the actual count next to it.

**Why charts:**
1. Leaderboard of the 15 busiest wedding days since 2007, nearly all pretty dates: 7-7-07 (1,992), 18-8-18 (1,949), 10-10-20 (1,804), 24-8-24 (1,602), 8-8-08 (1,396), 12-12-12 (1,382).
2. A pretty date on a weekday still beats a normal Saturday (22-02-22 was a Tuesday: 944).
3. Christmas corner: weddings on 24 Dec (avg 16/yr, max 77 in 2024).

**Answer card (likely):** "Yes. Friday 26-06-2026 is a midsummer Friday and a 'dd-mm-yy' date. The model says ~N weddings, about X× a normal June Friday. The prettiness premium is worth roughly a weekday-to-Saturday upgrade."

**Data (verified):** `https://api.statbank.dk/v1/data/VIEDAG/CSV?lang=en&VDAG=D01,…,D31&VIMDR=001,…,012&Tid=*` (2007–2025, per day of month × month × year, i.e. per calendar date). Sample: `12.;December;2012;1382` / `24.;December;2024;77`.

**Risks:**
- 7 Sep 2013 has 3,136 weddings with no obvious pretty-date reason (possibly wedding tourism or a registration artefact). Flag it as an outlier and find out (WebSearch) before writing anything.
- The counts include foreign couples marrying in Denmark (wedding tourism), so say "weddings registered in Denmark".
- Bonus side quest: FLYDAG, Danes move on the 1st (35,517 moves on 1 Aug 2024).

---

## 6. last-petrol-car
# When will the last petrol car leave Danish roads?
**Oneliner:** "9 in 10 new cars sold in Denmark are now electric, yet the petrol fleet barely shrank. I modelled when the last one rolls off the road."
**Category:** Free choice · **Data:** real · **Effort:** M

**Toy:** a fleet-turnover simulator. Sliders:
- the EV share of new sales from now on (default: current trend, logistic fit);
- the average car lifetime / scrappage rate (calibrated from the stock and sales data);
- the total fleet growth.

Output: the year the fleet is 50 % electric, the year 90 % electric, and the year petrol falls below 100,000 cars. The chart is a stacked area of fleet by fuel, 2011 → 2050.

**Why charts:**
1. The logistic S-curve of the EV share of new registrations, monthly 2011–2026 (fit plus data).
2. New sales vs stock: EV share of sales (90 %) vs EV share of the fleet (~19 %).
3. Implied scrappage by fuel: petrol stock 1.667 M (2016) → 1.665 M (2026), despite collapsing sales.

**Answer card (likely):** "The fleet lags sales by ~15 years. With current EV sales and a ~16-year car life, Denmark's fleet passes 50 % electric around 203x, and petrol cars hang on into the 2040s. A faster scrappage rate moves the date more than any sales target."

**Data (verified):**
- `https://api.statbank.dk/v1/data/BIL51/CSV?lang=en&EJER=1000&DRIV=*&Tid=*` (monthly new registrations by fuel, 2011M01–2026M11). Sample: `Total;Electricity;2026M11;19630` vs `Total;Petrol;2026M11;1619` (total 21,756).
- `https://api.statbank.dk/v1/data/BIL10/CSV?lang=en&DRIV=*&EGEN=0000&Tid=*` (stock 1 Jan by fuel, 1993–2026). Sample: `Electricity;2026;540980`, `Petrol;2026;1664721`, `Total;2026;2914000`.

**Risks:**
- Hybrids are coded oddly (plug-in hybrids are mostly counted under petrol/diesel), so explain this.
- Lifetime is a modelling assumption. Expose it as a slider and calibrate it honestly. A cohort model needs car age, so look for BIL tables with `ALDER` if wanted, or keep a simple stock-flow model.

---

## 7. lyset-vender
# When do Danish afternoons actually start getting lighter?
**Oneliner:** "'Lyset vender' on 21 December, but the afternoons turn about a week earlier and the mornings about a week later. I did the astronomy for every Danish town."
**Category:** Danish Christmas (winter) · **Data:** computed (no data, pure astronomy) · **Effort:** S

**Toy:** pick a town (Skagen, Aalborg, Aarhus, Odense, København, Gedser, Bornholm, plus Tórshavn and Nuuk for fun) and drag a date scrubber through Nov–Feb. A sun-clock bar shows sunrise, sunset and day length. KPIs:
- "Sunset today vs yesterday: +38 s";
- "Earliest sunset: 1x Dec";
- "Latest sunrise: ~29 Dec".

A second mode: "When is it light at 16:00 / at 8:00 again?"

**Why charts:**
1. Sunrise and sunset times through Dec–Jan for the chosen town, showing the asymmetry. The two curves bottom out on different days.
2. Day length by town on 21 Dec (Skagen ~6 h 30 vs Gedser ~7 h 15 vs Nuuk ~4 h).
3. Equation of time, the "why": solar noon drifts ~30 s later per day around Christmas.

**Answer card (likely):** "The afternoons already get lighter from around 13–16 December, before the solstice. The mornings keep getting darker until about 29 December–1 January. In Copenhagen the shortest day is ~7 h 0 m, and Skagen loses another ~30 min."

**Data:** none. Use the full NOAA solar position algorithm (or PyPI `astral`, which is reachable, to cross-check). I verified with a low-precision formula that Copenhagen's earliest sunset lands in mid-December and its latest sunrise around 28–29 Dec. Use the precise algorithm for the final dates.

**Risks:** Refraction and horizon definitions give ±1–2 min. State "sunrise = upper limb at −0.833°". Show times in CET.

---

## 8. juleferie-optimizer
# How few vacation days buy you the longest juleferie?
**Oneliner:** "Some years five feriedage get you 16 days off over Christmas, some years they get you 11. I optimised every year until 2040."
**Category:** Danish Christmas · **Data:** computed (calendar + Danish holiday rules) · **Effort:** S

**Toy:** pick a year, the number of feriedage (0–10), and whether 24/12 and 31/12 count as off (toggle, because they are common practice but not public holidays). It shows a calendar strip from mid-December to mid-January with the optimal days to book highlighted, and a KPI "N days off in a row for K feriedage". A side toggle runs the same optimiser for the whole year: Easter, Kristi himmelfart and pinse, after store bededag was abolished from 2024.

**Why charts:**
1. "Juleferie value" (max consecutive days off for 3 feriedage) for every year 2020–2040: weekday placement drives it.
2. Days off vs feriedage used (diminishing returns curve) for this year and next.
3. Whole-year "best bridges" table.

**Answer card (likely):** "In 2026, 24 Dec is a Thursday: book 28–30 Dec (3 days) and you get 24 Dec–3 Jan, 11 days off. Years where 24 Dec falls on a Saturday are the worst for Christmas bridging. Most of the value comes from where the weekend falls, not from how many days you have."

**Data:** none. Easter via the Anonymous Gregorian algorithm (or PyPI `holidays` with `country="DK"` as a cross-check; it is reachable via PyPI). The store bededag abolition from 2024 is a law change; verify with WebSearch.

**Risks:** "Usual" days off (24/12, 31/12, 5 June Grundlovsdag half-day) vary by employer. Make them toggles.

---

## 9. nissevenner-hat
# What are the odds someone draws their own name from the nissevenner hat?
**Oneliner:** "In a group of eight, the hat fails about 63 % of the time. I worked out why the answer barely depends on group size."
**Category:** Danish Christmas · **Data:** simulated + exact · **Effort:** S

**Toy:** an animated hat draw with N people (2–30). Press "Draw" and watch slips being pulled. Toggles:
- "no drawing your own partner" (couples constraint);
- "redraw until valid" vs "swap fix".

KPIs: "Chance the first draw works", "Expected number of redraws", and "Is the 'redraw until valid' result fair?" (all valid derangements are equally likely: yes, for full redraws; no, for the common "just swap with your neighbour" fix).

**Why charts:**
1. P(no one draws themselves) vs N, converging to 1/e = 36.8 % by N ≈ 6.
2. Expected redraws, with and without couples.
3. Fairness check: the distribution of "who gives to whom" under the swap fix vs a proper redraw (a heatmap showing bias).

**Answer card (likely):** "From about 5 people upwards, the hat works only ~37 % of the time, so expect almost 3 draws. Couples make it worse. The lazy swap fix makes some pairings about twice as likely. Proper fix: redraw everything, or use a random cycle."

**Data:** none (derangement maths plus Monte Carlo in JS with `DS.rng`).

**Risks:** Too close to pakkeleg? No: pakkeleg is a dice game. Keep it light, a quick fun win.

---

## 10. flat-vs-stocks
# Would a Copenhagen flat have beaten Danish stocks?
**Oneliner:** "A Copenhagen flat rose about 15× since 1992. I raced it against the Danish stock market, with and without a realkredit loan."
**Category:** Finance · **Data:** real · **Effort:** M

**Toy:** choose a region/province and property type (flat, house, sommerhus), plus a buy quarter (1996–2024) and a sell quarter. Slider: loan-to-value 0–80 % (financed at a simple fixed rate assumption). It shows real (CPI-deflated) wealth multiples for the property vs OMXC, plus a KPI "winner" and "by how much".

**Why charts:**
1. Index race from the chosen start (property vs OMXC vs CPI).
2. Heatmap of "start year × holding period → which won" for the chosen region.
3. All provinces ranked by real price growth since 1992.

**Answer card (likely):** "Unlevered, Copenhagen flats roughly matched the stock market price index since 1996, and most provinces lagged it. Leverage is what makes housing look spectacular, and it also made 2007–2012 buyers miserable. Rent saved and dividends are not included (say how this tilts things)."

**Data (verified):**
- `https://api.statbank.dk/v1/data/EJ56/CSV?lang=en&OMR%C3%85DE=*&EJENDOMSKATE=0111,0801,2103&TAL=100&Tid=*` (quarterly 1992Q1–2026Q2, 17 regions/provinces). Sample: `Province Byen København;Owner-occupied flats, total;Index;1992Q1;9.3` → `2026Q2;141.5`.
- `MPK13` (as in #4).
- `https://api.statbank.dk/v1/data/PRIS8/CSV?lang=en&Tid=*` (CPI 1900–2025).

**Risks:**
- No rent or dividends, so be explicit. Some cells are `..` (e.g. Bornholm flats).
- Don't overlap danish-mortgage: no F-kort here, just a single LTV slider.

---

## 11. julebonus-tax
# How much of your Christmas bonus do you keep, and does your kommune matter?
**Oneliner:** "A 20,000 kr. julebonus is worth anywhere from ~8,800 to ~11,000 kr. depending on your salary and kommune. I built the calculator."
**Category:** Finance · **Data:** real (municipal rates) + rules · **Effort:** M

**Toy:** inputs are annual salary, bonus amount, kommune (98 options) and a church-member toggle. Outputs:
- "You keep X kr. of the bonus" plus the marginal tax rate;
- a waterfall: AM-bidrag 8 % → bundskat → kommuneskat → kirkeskat → mellem-/topskat;
- "Move to the cheapest kommune and keep Y kr. more per year".

**Why charts:**
1. Marginal tax rate curve over income for the chosen kommune (jumps at the mellemskat, topskat and toptopskat thresholds, which are new in 2026).
2. All 98 kommuner ranked by kommuneskat + kirkeskat 2026 (and 2027).
3. Kommuneskat over time 2007–2027 for a picked kommune vs the national average.

**Answer card (likely):** "For a typical salary the marginal rate on a bonus is ~38–42 %, and above the new 2026 mellemskat threshold ~45–50 %. The kommune difference is about 2–3 percentage points: noticeable, but much smaller than which bracket you're in."

**Data (verified):** `https://api.statbank.dk/v1/data/PSKAT/CSV?lang=en&OMR%C3%85DE=*&SKATPCT=KOM,KIRKE&Tid=*` (2007–2027). Sample: `Copenhagen;Municipal tax rate;2026;23.39`, `Aalborg;Municipal tax rate;2026;25.60`, `Gentofte;Church tax rate;2026;0.38`.

State rates and thresholds (bundskat, mellemskat, topskat, toptopskat, personfradrag, beskæftigelsesfradrag, skatteloft) are **not** in StatBank. Take them from skat.dk "Bundskat, mellemskat, topskat og toptopskat" (https://skat.dk/hjaelp/bundskat-mellemskat-topskat-og-toptopskat) or SKM's fact sheet (https://skm.dk/media/xpxn1uqs/faktaark-10-aendringer-i-satser-og-beloebsgraenser.pdf). I found both via WebSearch but did not fetch them. Hard-code them as a clearly labelled, editable assumptions table.

**Risks:**
- Getting the 2026 reform wrong would be embarrassing. Verify each number and cite it.
- Ignore jobfradrag and other deductions, or make them a single "deductions" input.
- Not tax advice: say so.

---

## 12. coalition-builder
# How small a swing would have flipped the 2026 Folketing election?
**Oneliner:** "I rebuilt the 2026 seat count from the vote shares and searched for the smallest number of voters that changes who can form a government."
**Category:** Free choice · **Data:** real · **Effort:** M

**Toy:** drag party chips into "government" or "support" boxes. A seat bar shows the 90-seat majority line. A swing slider moves X % of votes from party A to party B and recalculates seats live (largest-remainder allocation over 175 seats, with the 2 % threshold). KPI: "Smallest swing that gives bloc Y 90 seats: Z votes (≈ N per kommune)".

**Why charts:**
1. Seats vs vote share (computed vs actual, to validate the method).
2. The "threshold drama": parties near 2 % (H at 2.1 %, Å at 2.6 % in 2026). What if they had dropped below?
3. Map-free regional view: kommuner ranked by a party's share (FVPANDEL by OMRÅDE).

**Answer card (likely):** "The seat maths is close to proportional, so flips come from small parties near the 2 % line and from the 90-seat boundary. The minimal flip is a few tens of thousands of votes (to be computed)."

**Data (verified):**
- `https://api.statbank.dk/v1/data/FVPANDEL/CSV?lang=en&VALRES=*&OMR%C3%85DE=000&Tid=2026` (vote %, elections 2007, 2011, 2015, 2019, 2022 and 2026, ~100 areas). Sample: `A. The Social Democratic Party;All Denmark;2026;21.8`, `H. The Citizens' Party …;2026;2.1`.
- Absolute votes: `FV26TOT` (VALRES incl. `GYLD_IALT` valid votes, 106 areas down to nomination districts).

My quick Hare/largest-remainder over the 12 parties above 2 % gave A 38, F 20, V 18, I 16, O 16, M 14, C 13, Ø 11, B 10, Æ 10, Å 5, H 4. **Check this against the official result** (FVKAND may hold elected candidates) before publishing.

**Risks:**
- Politically sensitive: stay strictly neutral, use no bloc labels with value judgements, and let the user define the blocs.
- The 4 North Atlantic seats are outside StatBank; state that they're excluded or added as fixed inputs.
- The real Danish method (kreds and tillægsmandater) can differ by ±1 seat from plain Hare.

---

## 13. salary-guess
# Can you guess what Danes earn?
**Oneliner:** "Guess the hourly pay of a doctor, a cook and a software developer. Most people miss by 30 %. I scored myself against StatBank."
**Category:** Finance · **Data:** real · **Effort:** S–M

**Toy:** a guessing game. Five random occupations (from ~400 DISCO 4-digit codes with enough employees). Drag a slider to guess the hourly earnings, then reveal. Score = mean absolute % error, plus a "you over-/underestimate manual jobs" diagnosis. A free search mode for any job is a side quest.

**Why charts:**
1. Your guesses vs truth (scatter on log axes, 45° line).
2. Earnings by major DISCO group with the spread (box plots of 4-digit occupations within each group).
3. The gender gap within the same occupation, top/bottom 10 (KØN = M/K).

**Answer card (likely):** "Danish pay is compressed: a general practitioner earns ~640 kr./h and a cleaner ~258 kr./h, a ratio of only ~2.5. People overestimate top jobs and underestimate trades."

**Data (verified):** `https://api.statbank.dk/v1/data/LONS20/CSV?lang=en&ARBF=*&SEKTOR=1000&AFLOEN=TIFA&LONGRP=LTOT&L%C3%98NM%C3%85L=FORINKL,ANTAL&K%C3%98N=MOK,M,K&Tid=2025` (2013–2025). Sample: `2211 Generalist medical practitioners;…;EARNINGS IN DKK PER HOUR WORKED;Sex, total;2025;640.04`, `2512 Software developers;…;520.57`, `5120 Cooks;…;263.99`, `9112 Cleaners …;257.76`.

**Risks:** "Earnings per hour worked" includes pension and benefits: explain this, or also show `FORINKL` vs monthly. Filter out occupations with small ANTAL. Use Danish occupation names (lang=da) as a toggle for local charm.

---

## 14. julehjerter
# How many different flettede julehjerter can you weave, and which ones fall apart?
**Oneliner:** "With 4 strips per side, there are 65,536 ways to weave a julehjerte. I counted how many actually hold together."
**Category:** Danish Christmas · **Data:** computed (combinatorics) · **Effort:** M–L

**Toy:** an interactive heart weaver. Click cells in an n×n grid to toggle over/under and the heart renders live in red and white. A "Will it hold?" verdict comes from a structural check: a strip that never crosses over and under is loose, and the heart falls apart if one strip can be lifted out. Buttons: "Random heart", "Classic checkerboard", "Symmetric only".

**Why charts:**
1. Total patterns vs patterns that hold, for n = 2…6 (log scale).
2. Distinct designs up to the heart's mirror symmetry (Burnside count).
3. A "gallery" of the 12 rarest-looking valid hearts.

**Answer card (likely):** "2^(n²) raw patterns, but only a fraction hold: the rule is that every strip must switch at least once (to be computed exactly). The classic checkerboard is the most robust, not the only one."

**Data:** none. Avoid historical claims (H.C. Andersen origin) unless sourced via WebSearch.

**Risks:**
- Defining "holds together" rigorously needs thought. Keep a simple, stated rule (every row strip and column strip has both an over and an under).
- Rendering the heart shape (two rotated squares with lobes) in SVG takes the effort; Plotly is not needed.

---

## 15. christmas-hot100
# When did Christmas songs take over the charts?
**Oneliner:** "Mariah Carey's 'All I Want for Christmas Is You' hit #1 25 years after release. I tracked every holiday song on the Billboard Hot 100 since 1958."
**Category:** Free choice · **Data:** real (US) · **Effort:** M

**Toy:** a "Christmas creep" slider: pick a week of the year (from 1 Nov) and a year. It shows how many holiday songs were in the Hot 100 that week, and which ones. A song picker draws its chart trajectory across every December it charted (a ridgeline of years).

**Why charts:**
1. Holiday songs in the Hot 100 per December week, 1958–2020: near zero for decades, then a jump when streaming started counting (2012–13 rule changes).
2. Age of charting Christmas songs (release year → chart year): the charts are full of 1950s–90s songs.
3. Mariah's yearly peak position.

**Answer card (likely):** "Christmas songs barely charted between the 1960s and 2010, because Billboard rules excluded old songs and recurrents. Since streaming counts, December charts are full of 30–60-year-old songs. The jump is a measurement change, not a taste change."

**Data (verified):**
- `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2021/2021-09-14/billboard.csv` (45.8 MB, weekly Hot 100 1958 – mid-2021; cache it in `analysis/.cache`). Sample: `All I Want For Christmas Is You` at `1/2/2021 1`.
- Holiday song list: `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2019/2019-12-24/christmas_songs.csv` (63 KB, 1958–2017). Sample: `…1958-12-13,12/13/1958,83,RUN RUDOLPH RUN,Chuck Berry,…`.

**Risks:**
- US data on a Danish-heavy site, which is fine for Free choice.
- The holiday-song list stops in 2017, so match the 2018–21 songs by title keywords and a manual check.
- The data ends in 2021 (state this). The Billboard recurrent-rule history needs a WebSearch citation.

---

## Rejected or parked (and why)
- **Danish baby names (Noah, Maria, Jesper, Nikolaj…):** not in StatBank. dst.dk/navne is blocked and I found no GitHub mirror. Revisit if a CSV turns up.
- **Christmas Eve electricity (Energinet):** `api.energidataservice.dk` is blocked.
- **Christmas basket inflation:** PRIS01 works, but julefrokost and risalamande already use the Christmas CPI items. It would be a duplicate.
- **"Darkest December ever" (DMI sunshine):** the DMI countryValue sunshine series starts only in 2011, and station sunshine returned nothing.
- **Christmas deaths (DODDAG), julefrokost sick days (FRA tables are annual):** morbid or not daily.
- **Church resignations (KM2) around Christmas:** quarterly only, weak story.
- **Alcohol at Christmas (ALKO6):** annual only (1921–2025). It could be a side quest in a "J-dag" page, not a project.
