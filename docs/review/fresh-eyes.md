# Fresh-eyes review: stress test + content pass (2026-12-17)

Reviewer: a new agent, with no edits to site files. Everything below was found by `scripts/stress_test.mjs` (re-runnable) or by targeted CDP probes in headless Chrome at 1280 px and 390 px (mobile emulation).
Screenshots from the last full run are in `/tmp/stress3/` (`<slug>-first.png`, `-full.png`, `-after.png`, `-dark-first.png`, `-m-first.png`, `-m-full.png`, `report.json`).

Tags: **[bug]** broken behaviour · **[ui]** layout or visual · **[content]** copy, numbers or statistics. Severity: **P1** fix before showing anyone · **P2** fix this pass · **P3** polish.

---

## 0. Stress test summary

```
node scripts/stress_test.mjs                    # all pages, ~10 min
node scripts/stress_test.mjs kyudo-simulator    # one or more slugs ("home" = homepage)
```
For each page the script sets every range and number input to min, max, middle and back, tries every select option, toggles checkboxes, types into text inputs ("Catan", "Pandemic", nonsense, empty), clicks every button twice, toggles dark mode, opens every `<details>`, then reloads at 390 px with mobile emulation. It records uncaught exceptions, console errors, HTTP ≥ 400, NaN/undefined/Infinity/null text, empty or NaN Plotly traces, and horizontal overflow. The exit code is non-zero when any exception occurs.

| page | controls | exceptions | other findings |
|---|---|---|---|
| home | – | 0 | favicon 404; "catan" search finds nothing |
| time-in-the-market | 7 | 0 | empty histogram when start year ≥ 2017 (window < holding period) |
| cape-valuation | 4 | 0 | – |
| stocks-vs-bonds | 6 | 0 | empty rolling-10y chart when start ≥ 2017 |
| fire-monte-carlo | 14 | 0 | – |
| danish-mortgage | 21 | 0 | **NaN kr.** in payment-path text at start-month slider = 0 |
| risalamande-almond | 28 | **8** | crash on cherry-sauce price 0; crash on "Clear tally" |
| pakkeleg-simulator | 12 | 0 | – |
| white-christmas-odds | 7 | 0 | – |
| julefrokost-optimizer | 22 | 0 | validation text stalls at "90 done" of 300 (see page notes) |
| julekalender-history | 8 | 0 | – |
| candy-power-ranking | 22 | 0 | – |
| spotify-genre | 17 | 0 | – |
| boardgame-recommender | 11 | 0 | typing "Catan" silently clears all results (see page notes) |
| global-temperature | 8 | 0 | **mobile overflow**: page 396 px wide at 390 (KPI values `#k2`, `#d2`) |
| kyudo-simulator | 16 | 0 | – |

Separate probe, a **render-function leak**: `DS.onRender` is called inside update functions on three pages, so every slider move registers another renderer that is never removed. After 30 slider moves:

| page | renderers after load → after 30 moves | theme toggle cost |
|---|---|---|
| risalamande-almond | 5 → 125 | 473 ms |
| pakkeleg-simulator | 3 → 63 | 365 ms |
| julefrokost-optimizer | 3 → 63 | 481 ms |
| every other page | stays constant | 12–70 ms |

The cost grows without limit as the visitor keeps playing. Stale closures also redraw old data: after "Clear tally" on risalamande, a theme toggle brings the purged chart back.

Not covered by the script: Plotly hover tooltips, drag on canvases, and real touch gestures. Kyudo click-to-place was only exercised through its buttons.

---

## 1. Site-wide

### 1.1 What works
- The visual system is consistent and good. Every h1 is already phrased as a question ("Fifteen questions I asked the data" on the homepage is a great frame), and every page has a "Play with it" toy above the fold.
- Method sections are unusually honest: caveats, out-of-sample checks, parity tests and data badges. Keep all of that.
- No exceptions on 14 of 16 pages under a fairly brutal stress run.

### 1.2 The real problem behind "dull / muddled"
The owner's instinct is right, but the diagnosis is narrower than "add a conclusion". The pages do not lack text. They lack **one** question, and they keep adding second and third analyses:

- **Two or more toys per page**: kyudo (practice mode plus simulator), board games (blend plus single-game recommender), danish-mortgage (backtest plus Vasicek simulator), risalamande (almond game plus a CPI price index), julefrokost (optimizer plus a CPI price index), stocks-vs-bonds (US plus a Danish leg), fire (US plus DKK and tax). Each extra section answers a different question, so the reader never gets a clean answer to the one in the h1.
- **The hero number often isn't what the toy shows at its default settings** (fire 96 % vs 92.8 %, kyudo 19 points vs 3.6, risalamande 21 % vs Python 18.4 %, cape's "1 %" vs the 0.8 % KPI). The reader's first interaction then contradicts the first sentence.
- **"What the data says"** is used as the label above purely simulated sections (kyudo, pakkeleg, risalamande). Call it "What the model says" there.
- **The headline lever is sometimes hidden in "More knobs"**: time-in-the-market's holding-period slider drives the page's strongest finding but sits in a collapsed panel.

### 1.3 Recommended standard structure: Question → Toy → Answer
Each page should have, in this order:

1. **Kicker + h1 = the question** (keep). Add one plain sentence under it saying *why it matters* (who would ask this).
2. **Lede = the short answer, with exactly one number, and that number must be what the toy shows at its default state.** If it comes from a different model (e.g. historical vs bootstrap), say so in the same sentence.
3. **Toy (one)**: 1–3 controls that move *the* answer, plus one KPI that is literally the answer to the h1 (e.g. "Chance you lose money: 11 %"). Add a one-line live verdict under it that restates the answer for the current settings (several pages already do this well: pakkeleg, white Christmas).
4. **"Why" charts** (2–3 max) that explain the answer. Each chart title states its takeaway (already the house style).
5. **Answer card** (new, short, styled like `.insight` but full width, labelled "So, …?"): restate the question, give a 2–3 sentence answer with live numbers, and one line on "what would change this answer". Put it *before* "Going deeper", so a skimmer reads question → toy → answer and can stop there.
6. **Going deeper / side quests**: collapsed or visually demoted. The second toys move here: Danish leg, CPI price indexes, Vasicek simulator, single-game recommender.
7. Method & data (keep as is).

I'd push back on writing a long "Conclusion" essay at the bottom: nobody scrolls 6,000 px to read it. The answer card belongs right after the toy.

### 1.4 Cross-cutting issues
- **[bug] P2: render-function leak** in risalamande, pakkeleg and julefrokost (table above). Fix: register `DS.onRender` once at init, and have it read the current state from a variable.
- **[ui] P2: homepage on mobile**: the "🎲 Surprise me" topbar button wraps into a three-line pill (see `/tmp/stress3/home-m-first.png`). Use an icon-only button under 480 px.
- **[ui] P2: card grids leave orphans**: 9 or 10 cards in a 4-column grid (board games). Use counts that fill the grid (8 or 12), or an auto-fill grid.
- **[content] P2: pager and homepage titles differ from the h1s**, e.g. "Time in the market vs timing the market" vs h1 "Can you time the market?", or "Kyudo simulator: bias or spread?" vs "Fix your aim or your grouping?". Use the question everywhere: homepage list, pager and `<title>`. The homepage promise is "fifteen questions", so list questions.
- **[content] P3: homepage lede** says "a playground first and an analysis second". That contradicts the question-first direction. Suggest: "Every one starts with a question, lets you poke at it, and ends with what the data said."
- **[content] P3: kicker badge clutter**: risalamande shows four badges ("Simulated · GAME MODEL · Real data · PRICE SECTION BELOW"), fire and julefrokost three each. Use one badge for the main toy; put provenance of side sections next to those sections (already done).
- **[content] P3: mixed number locales on the same page**: danish-mortgage has "2.000.000 kr.", "1,65 m kr." and "29.8193 kr."; julefrokost has "2,199 kcal" next to "2.200". Pick one (Danish style for kr. amounts is fine) and use it everywhere on the page.
- **[bug] P3: favicon.ico 404** on every page.
- **[ui] P3: empty states**: charts that become empty when the window is too short (time-in-the-market histogram, stocks-vs-bonds rolling chart) should show "Window shorter than N years" text instead of blank axes.
- **[content] P3: grammar templates**: "1 player(s)", "2 alcoholic drink(s)", "Tags shared by all 2 favourites", "fixed 231.025 kr.." (double period).

---

## 2. Homepage

- Search, chips, hover preview (thumbnail loads, 640 px wide) and "Surprise me" (navigates to a random project) all work. No exceptions.
- **[content] P3**: search covers title, oneliner, tagline and tags only, so "catan", "almond", "F-kort", "Monte Carlo" and similar find nothing or less than they should. Add a `keywords` field to meta.json with 5–10 searchable terms per project.
- **[ui] P2**: mobile "Surprise me" pill wraps (see 1.4).
- **[content] P3**: list titles are statements; make them the h1 questions (see 1.4).

---

## 3. Per project

### 3.1 time-in-the-market
**Proposed question:** *How long do you have to hold US stocks before losing money becomes unlikely?*
(That is already the homepage oneliner: "how long you have to hold stocks before you can't lose".)

**Proposed conclusion (current numbers, real terms, 1871–2026):** "Over one year, stocks lost money in about 3 of 10 windows; over 10 years in 11 %; over 20 years in practically none (0.1 %). The price of staying in is enduring drops like 1929's -77 %, which took 7 years to recover from. Trying to dodge them is a bet on a handful of months: miss the 20 best and 7.1 % a year becomes 5.3 %, but miss the 20 worst as well and you end up roughly where you started (7.5 %)."

I agree with the owner that the hero is muddled. The h1 asks about *timing*, the lede jumps to *loss probability by horizon*, and the toy shows *missed months*. Pick the horizon question. It is the honest, robust result, and the "missed best months" framing is a well-known rhetorical trick that the page itself debunks (missing both tails ≈ buy and hold). Keep the missed-months toy as a side quest titled "What if you panic-sell?".

- **[content] P1**: the hero question and the toy answer different questions (above). Make the holding-period slider plus the "share of windows with a loss" KPI the main toy. That slider is currently hidden in "More knobs".
- **[content] P2**: Insight 4 says "a handful of *days*". The data is monthly, so say months. "So the cost of mistiming comes from being wrong about which months, not from the average month" is hard to parse; cut it.
- **[content] P3**: Insight 3 refers to "the orange dot", a colour reference that breaks in dark mode and for colour-blind readers.
- **[bug] P3**: start year 2025 (or any window shorter than the holding period) gives an empty histogram with no message (`#start` = 2025).
- **[content] P3**: "$1 becomes $42,176" here vs "all stocks 42182" on stocks-vs-bonds: same data, different end month or method. Align them.

### 3.2 cape-valuation
**Proposed question:** *Does today's expensive market (CAPE 38) predict poor returns for the next decade?*

**Proposed conclusion:** "History says yes, roughly. At a CAPE of 38.3 (98th percentile since 1881) the fitted line implies about 0.8 % a year real over the next 10 years, with a 95 % range of -7.9 % to +9.6 %. But only refitting with data available at the time is honest, and that version beats a plain historical average by just 2 % of squared error at 10 years (it only really holds at 15 years, R²OS 0.25). Treat CAPE as a reason to expect less, not as a timing signal."

This is the best-framed page on the site. Just add the answer card.
- **[content] P2**: the lede says "near 1 %" while the KPI says 0.8 %. Use the KPI number.
- **[content] P2**: the 95 % prediction band uses an iid formula on heavily overlapping windows, so it is too narrow. Method says so, but the chart band should be labelled "naive" or widened (e.g. with Newey-West or a block bootstrap).
- **[content] P3**: insight 1 says "R² about 4 %" while the meta tagline says "under 4 %". Pick one.

### 3.3 stocks-vs-bonds
**Proposed question:** *What mix of stocks and bonds gave the best ride since 1871?*

**Proposed conclusion:** "Stocks returned about 7.1 % a year after inflation and bonds about 2.3 %. Per unit of volatility, 40 % stocks was best (ratio 0.65), and 40–50 % stocks had the shallowest drawdowns. Bonds were not safe: they lost 64 % in real terms from the 1940s to 1981, and every mix had a 10-year stretch of about -4 % to -7 % a year."

- **[content] P2**: the "Sharpe" is real return / volatility with no risk-free rate subtracted. That favours low-volatility bond-heavy mixes, so the "40 % optimum" is partly an artefact. Either subtract a T-bill or real cash proxy, or rename it "return/risk ratio" and say why the optimum may shift towards stocks.
- **[content] P3**: the toy title "Real growth of 1: 60% stocks ends at 3622…" has no unit. Write "$1 → $3,622".
- **[content] P3**: the Danish leg is a separate question. Move it to "Going deeper" (it already partly is) and drop it from the kicker badges.
- **[bug] P3**: start year ≥ 2017 gives an empty rolling chart with no message (`#start` = 2021).

### 3.4 fire-monte-carlo
**Proposed question:** *How much can you spend each year without running out of money?*

**Proposed conclusion (defaults: 5 M kr., 60/40, 30 years, 0.30 % fees, bootstrap):** "Spending 200,000 kr. a year (4 %) survives in 92.8 % of 8,000 simulated retirements. The 95 %-safe rate is 3.75 % (187,500 kr.). Failures come late and mostly from a bad first decade (1965–69 starts in real history). Fees and how Danish tax is levied move the safe rate by more than half a percentage point."

- **[content] P1**: the lede says "survived a 4 % withdrawal rate **96 %** of the time", but the toy at defaults shows **92.8 %** (575 of 8,000 fail). The 96 % appears to be the historical-window number without fees. Make the lede quote the default toy, or say "96 % of historical start years (no fees)".
- **[content] P2**: "I ran 8,000 retirements through 150 years of real market history" is not what happens: they are block-bootstrapped paths. Say "8,000 retirements resampled from 150 years of history".
- **[ui] P3**: the four "Sequence risk / Bootstrap / Tax / Fees" insights appear after the "How it works" label in the text flow. Check the section-label order.

### 3.5 danish-mortgage
**Proposed question:** *Would an F-kort have beaten a fixed-rate loan, and when did it not?*

**Proposed conclusion:** "Replaying every start month since 2003 with Statistics Denmark rates, the F-kort-like loan was cheaper after 5 years in 89 % of start months (median saving 231,646 kr. on 2 M kr.) and cheaper after 10 years in all of them. The losers cluster around 2021: a loan from January 2021 ended 111,983 kr. behind when 2022's rate shock hit, and this comparison doesn't even count the kursgevinst fixed-rate borrowers could lock in."

- **[bug] P1**: the page publicly prints **"Parity check: JS backtest vs the Python reference… max deviation 29.8193 kr. per million (MISMATCH)"** in the method text. Either fix the JS/Python divergence or remove the self-test from the public page. A visible "MISMATCH" undermines trust in everything else on the page.
- **[bug] P2**: the start-month slider at its minimum (`#bt-S` = 0) prints "Interest paid to date: F-kort **NaN kr.**, fixed **NaN kr.**".
- **[content] P2**: this page is two projects. Move the Vasicek simulator (with its calibration table) under a clearly separate "Your own loan" section, or onto its own page.
- **[content] P3**: locales are mixed ("1,65 m kr." vs "2.000.000 kr." vs "29.8193"), and "fixed 231.025 kr.." has a double period.

### 3.6 risalamande-almond
**Proposed question:** *Can you cheat your way to the almond?*

**Proposed conclusion (defaults: 8 guests, seat 4, bowl 40):** "Only by eating more. Following the crowd gives you the fair 12.5 %; a double first serving 21 %, going for seconds 16 %, digging deep 13 %. With a well-mixed bowl the almond lands on whoever takes the most rice; only if the almond sinks does digging deep pay. And a 200-replay tally of 'normal' play is indistinguishable from fair."

- **[bug] P1**: setting any recipe price to 0 (e.g. `#bp-cherry` = 0) throws `TypeError: Cannot read properties of undefined (reading 'label')` at index.html:345. The cause is 0/0 = NaN in the "rose most" computation, giving `indexOf(NaN)` = -1. It also kills the rest of that render.
- **[bug] P1**: **"Clear tally"** (`#rclear`) throws `Cannot read properties of undefined (reading '_plots')` from Plotly. `Plotly.purge` runs while a stale `onRender` closure and transition still target `#atally`. After clearing, a theme toggle redraws the old tally.
- **[bug] P2**: render-function leak (5 → 125 renderers after 30 moves).
- **[content] P2**: JS says big first serving = **21.0 %** at defaults, while the Python table in Method says **18.4 %** for "defaults (8 guests, bowl 40, 3 spoons, seat 4)". Either the defaults differ or the engines disagree. Reconcile and state one number.
- **[content] P2**: the CPI "what a bowl costs" section is a different project (dessert inflation). Collapse it into a side quest and drop its badge from the hero.

### 3.7 pakkeleg-simulator
**Proposed question:** *If every roll is fair, why does someone always go home empty-handed?*

**Proposed conclusion:** "Because phase 2 is plunder. With random thieves about 21 % of players end with nothing, against 9 % if the game stopped when the pile ran out, and 26 % after 20 minutes of stealing. Who thieves target matters far more than seat (±0.07 gifts): stealing from the richest keeps inequality low (Gini 0.18, 1 % empty-handed), stealing from the poorest is brutal (Gini 0.56, 41 %)."

- **[content] P1**: the tournament insight contradicts itself: "an **all-poorest** table is the fairest (Gini 0.18) and an **all-poorest** table the cruellest (Gini 0.56)". The first one should be all-richest.
- **[bug] P2**: render-function leak (3 → 63).
- **[content] P3**: "1 player(s) empty-handed".

### 3.8 white-christmas-odds
**Proposed question:** *What are the odds of a white Christmas in Denmark this year?* The page is live on 17 Dec, which is the hook. "When was the last one?" is trivia, answered in one word.

**Proposed conclusion:** "Low: about 9 % for 2026 from the 1996–2025 record (2 white Christmases in 30 years), and no model beats simply quoting the past frequency (Brier skill +0.5 %). Snow somewhere is common, snow everywhere is rare: at the official 90 % station coverage only 4 of 55 Christmases since 1971 qualify, the last in 2010. The data hint at a decline, but they can't prove it (P(recent lower) = 58 %)."

- **[content] P2**: the h1 is trivia. Lead with the 2026 odds KPI ("Posterior mean, 2026") and keep "last one: 2010" in the lede.
- **[ui] P2**: the station map is dots on a bare lat/lon grid with no coastline, so readers can't see it is Denmark. Add a simple outline path (a small GeoJSON as a scatter line trace is fine in the cartesian bundle).
- **[content] P3**: the calibration chart "typical gap 4.5 points" is pooled over 19 overlapping thresholds with 3 events at 90 %. Say that it is barely informative, or drop it.

### 3.9 julefrokost-optimizer
**Proposed question:** *What should you put on your plate to get the most julefrokost for your calories?*

**Proposed conclusion:** "Calories run out long before money: at 2,200 kcal and 250 kr. the best plate costs 148 kr. (59 % of the budget) and holds 15 small dishes. Expensive heavy hitters like duck and roast pork lose to many small portions of herring, rye bread and sides. The first 100 kr. buys 70 % of the festivity you can get."

- **[bug] P2**: in headless Chrome the validation line stays at "Re-solving **300** scenarios…: **90 done**, 90 identical optima, worst gap 0.00 %" indefinitely. Timers stopped advancing on this page after load, and I could not confirm it completes in a real browser. Running all 300 synchronously gives **291/300** identical optima, worst gap 0.33 %. Precompute this in Python and print the final figure ("291 of 300 identical, worst gap 0.3 %") instead of a live partial count that reads as "0.000 %".
- **[bug] P2**: render-function leak (3 → 63).
- **[content] P2**: "festivity" is an invented score. Say so in the lede ("my festivity score: tradition × …"), otherwise "most festive plate" sounds like a measured fact.
- **[content] P3**: the default plate contains "2x Kirsebærsauce" without enough risalamande to justify it. That signals a scoring quirk (cheap, high-tradition sauce); cap sauces to their parent dish.
- **[content] P3**: the CPI price-index half is a second project (same note as risalamande).

### 3.10 julekalender-history
**Proposed question:** *Did Danish julekalendere stop being comedies?* (keep). Add the **recommender** the owner asked for as the toy: "Pick your favourite → three to rewatch".

**Proposed conclusion:** "In my tagging, yes: 13 of 53 calendars before 2008 were comedies and 0 of 18 since. But the cut-off was chosen after looking (permutation p = 0.09), and the recent years are the least complete part of the list, so it's a pattern in this list, not a proven change. What replaced comedy is clear: magic-and-family fantasy, which is 19 of 71 calendars."

- **[content] P1 (data completeness)**: of the 2 calendars a year expected since 1990 (DR + TV 2), **38 slots are empty**, including **19 of 36 slots from 2008 onward** (no DR 2008, 2011, 2013, 2015, 2019–2022, 2025; no TV 2 2009, 2010, 2012, 2014, 2016, 2018, 2020, 2021, 2024). The headline "0 of 18 since 2008" is computed on half of the modern era. Either fill the gaps or make the headline about the decline being in *this* list, and show coverage per decade.
- **[content] P2, recommender (agree with the owner, with a caveat)**: with the current features it would be random. **19 of 71 calendars have the identical profile (magic + family, fantasy)** and 11 are "family, n/a". To make recommendations meaningful, add 3–5 richer hand features per calendar: audience (kids / family / adult), tone (cosy / silly / spooky / adventure), format (puppets, animated, live action), recurring universe (Alletiders, Nissebanden, Tinka, Trolderik), and channel. Rank by weighted Jaccard plus decade proximity, and show *why* ("shares: adult · comedy · TV 2 · 1990s"). The "Roll a calendar" button becomes "Pick your favourite". "The Julekalender (1991) → Jul i Valhal, Juletestamentet, Gufol Mysteriet" is a demo that would land.
- **[content] P3**: the "Keyword cluster" column (TF-IDF + KMeans on own descriptions) produces labels like "calendar, children, og" and "set, jul, comedy". It is noise that the page itself disclaims; hide it.

### 3.11 candy-power-ranking
**Proposed question:** *What makes a Halloween candy win, and can you design a better one?*

**Proposed conclusion:** "Chocolate. It adds about 20 points of win rate (95 % CI 11–28.5) and is the only feature the forest can't do without; only 3 of 11 traits are distinguishable from noise with 85 candies. The best realistic invention (chocolate + caramel + peanut + crisp bar) predicts 72 %, which is within the model's ±14-point error of what the nearest real candy actually scores, so 'better than Snickers' is not something this data can promise."

- **[content] P2**: "Best single change: add fruity (+9.4 pts)" on a chocolate design recommends a combination almost absent from the data (pure additive extrapolation). Apply the same realism penalty the "best invention" search uses, or exclude fruity+chocolate.
- **[content] P3**: "importance 0.97 vs 0.18" for a permutation drop in R² should be computed on held-out data. If it is in-sample, say so, because a drop above the CV R² (0.33) looks odd.

### 3.12 spotify-genre
**Proposed question:** *Can a model tell a song's genre from 11 audio numbers?*

**Proposed conclusion:** "Partly: gradient boosting names the playlist genre of an unseen song 56 % of the time (chance-ish baseline 19 %), the linear model 47 %. EDM is easy (70 % recall) and Latin is hard (34 %). Even the 'average Pop song' is only 31 % Pop to the model, because genres overlap far more in audio space than their names suggest."

- **[ui] P2**: the toy's probability bar chart uses a fixed 0–100 y-axis with no % unit, so most of the chart is empty and 12 % vs 18 % differences look flat. Autoscale to about 0–60 % with % ticks.
- **[content] P2**: the KPI shows "**Pop**" in 80 px type for a 31 % probability. Show "Pop? (31 %)" or "Leaning Pop". The confidence is the story.
- **[content] P3**: the toy uses the logistic model (47 %) while the hero quotes boosting (56 %). Say which model the toy is.

### 3.13 boardgame-recommender
**Proposed question:** *Tell me two games you love: what should you play next?*

**Proposed conclusion:** "Mechanics and themes find look-alikes well: Pandemic's nearest neighbours are its own spin-offs (81 %, 77 %, 76 % similar). Blends are looser, because the compressed vectors keep only 43 % of the exact top-10 neighbours. Separately, a model on the same features explains 59 % of rating variation, mostly through era and complexity."

- **[bug] P1, the owner's own test fails**: type **"Catan"** in Favourite 1 (the way anyone types it) and the whole blend section blanks to "Games like these / pick two games" with **no error message**. Only the exact datalist string "Catan (1995)" works, and matching is case-sensitive ("catan (1995)" also fails). Match case-insensitively on the base title, auto-pick the most-rated edition, and show "Did you mean Catan (1995)?" when nothing matches.
- **[content] P1, recommendation quality**: **Catan (1995) + Pandemic (2008) → best match "Monopoly: The Card Game" (★ 5.54)**, followed by Monopoly: Electronic Banking, Ponzi Scheme… Ratings are not used at all, so trading-mechanic junk wins. Blend similarity with a quality prior, e.g. rank by `sim × f(bayesian rating)` or drop games below about 6.5 / 1,000 ratings. This is the first thing a Catan fan will try.
- **[ui] P1, the misalignment the owner saw** (`/tmp/stress3/boardgame-recommender-full.png`, `/tmp/rv/b5.png`):
  1. Card titles wrap to one or two lines ("Master of Orion: The Board Game", "Pandemic: Hot Zone – North America") and the meta line wraps ("· 8+" drops to its own line). As a result the similarity bar and "% similar" text sit at a different height on every card in a row. Fix: `display:grid; grid-template-rows: subgrid` (or a fixed 2-line clamp on the title, `white-space:nowrap; text-overflow:ellipsis` on the meta) so the bars line up.
  2. "Shared:" chips: the first chip sits on the label's line and the rest wrap flush-left under it, which looks ragged. Put the label on its own line, or indent the chip block.
  3. Orphan cards: 9 blend cards and 10 single-game cards in a 4-column grid leave 1 and 2 cards alone on the last row. Show 8 (or 12), or use 3 or 5 columns.
  4. Two "random" buttons with different names and styles: "Roll two favourites" (black primary) and "Surprise me" (outline). Pick one style and one verb.
  5. The KPI row ("Picked game rating 7.59 · BGG rank #106") sits *between* the blend results and the single-game section it describes. Move it into the single-game section.
  6. Blend bar chart: the legend lists Pandemic (blue) first, but in every pair the orange bar is drawn on top. Reverse the trace order, and add "%" to the x-axis.
  7. The chart subtitle under the blend title renders at body size in primary text colour. Other pages use the smaller muted `.sub` style.
- **[content] P2**: the single-game list doesn't hide editions (6 of Pandemic's top 10 are Pandemic variants), while the blend has a "hide editions" checkbox that is on by default. Apply the same filter to both.
- **[content] P2**: insight "Era matters most… newer games rate higher, *partly because only well-regarded old games survive*". Survivorship would *raise* old games' ratings, so it works against the observed trend, not for it. Method says the opposite, correctly. Rewrite as "despite survivorship flattering old games".
- **[content] P3**: "Tags shared by all 2 favourites" should read "both favourites". "The picks themselves may be only 20 % similar" is a computed value, so drop "may be".
- **[content] P3**: the "What drives ratings" chart colours gradient-boosting importances by ridge-coefficient sign, mixing two models in one encoding. Say so in the subtitle, or show the ridge coefficients separately.

### 3.14 global-temperature
**Proposed question:** *When did warming become unmistakable, and when do we cross 1.5 °C?* The h1 "Can you find the year it stopped being normal?" is fun, but the page never answers it.

**Proposed conclusion:** "The breakpoint search lands in the mid-1970s: before it the trend is about 0.03 °C per decade, after it about 0.19 (global, 0.2 °C per decade since 1970). 2025 was the 2nd-warmest year on record at about 1.4 °C above 1880–1900, and a single year already passed 1.5 °C in 2024. Denmark has warmed about 1.7× faster than the globe since 1992 (interval 1.1–2.6×)."

- **[content] P1**: the h1 asks for a year, and neither the lede nor the toy gives one. Put "≈ 1975" in the lede and mark the breakpoint on the stripes.
- **[bug] P2, mobile overflow**: at 390 px the page is 396 px wide. KPI values `#k2` and `#d2` don't shrink. Add `font-size: clamp(...)` or `overflow-wrap:anywhere` to the toy's `.kpi .value`.
- **[content] P2**: the default 1.5 °C-crossing model is ARIMA with drift. Its drift is roughly the average slope since 1880, so it crosses "around 2042", much later than the post-1970 trend implies (2030s). The page says models disagree, but the *default* should be the piecewise trend, or the KPI should show the range across models.
- **[content] P3**: "1850–1900 (here 1880–1900)" is repeated and nested ("crosses 1.5 °C (1850–1900 (here 1880–1900) baseline)"). Explain it once in a footnote.

### 3.15 kyudo-simulator
**Why the owner was confused ("what the hell is that doing?"):** the page never says what kyudo is, what counts as a hit, or why bias vs spread matters. On load it shows a pre-loaded "14 hits in 14 arrows" that the visitor didn't shoot, then a second, different archer below with different numbers. The lede says "spread adds 19 points, bias 2", but the panel next to it says 3.6 vs 2.0. That is three unexplained archers in two screens.

I'd push back on treating it as just a troll. The idea is a clean bias-vs-variance decomposition, which is the best "teach a stats concept with a toy" page on the site. It needs framing, not removal.

**Proposed question:** *When an archer misses, is it because they aim wrong or because they're inconsistent?*

**Proposed framing:** one sentence of context first ("In kyudo, Japanese archery, only one thing counts: did the arrow hit the 36 cm target from 28 m?"). Then the hook: **show two archers side by side, A (tight group, off-centre) and B (centred, scattered), and ask "who hits more?"**. The visitor guesses, the page reveals, and the slider lets them morph A into B. Click-to-shoot practice mode becomes the second step ("now your own arrows").

**Proposed conclusion (simulator defaults σ = 11 cm, bias ≈ 5 cm):** "Mostly inconsistency. At these settings the archer hits 70 % of arrows. Perfect aim would only lift that to 74 %, while shrinking the scatter by 30 % lifts it to about 90 %. Aim only matters once your group is already tight. And 20 arrows can't tell you much: the 95 % interval on your scatter is roughly -20 % to +30 %."

- **[content] P1**: three different archers and numbers in the first two screens (pre-loaded 14/14 demo, lede "19 vs 2", panel "3.6 vs 2.0"). Start practice mode empty with a "Load demo archer" call to action, and make the lede describe the archer shown in the main toy.
- **[content] P1**: the comparison metric is rigged towards the page's conclusion. "Cut each by 30 %" means 3.3 cm off σ = 11 but only 1.5 cm off |bias| ≈ 5, so spread wins partly because it is bigger. Compare per centimetre of improvement, or compare "remove all bias" vs "remove the equivalent amount of spread". The KPI "hit rate with zero bias 73.8 %" is the honest version: lead with it.
- **[content] P2**: practice mode with 14/14 hits still declares "**Fix consistency first** … in **100 %** of resamples" for a 3.6 vs 2.0 point difference at a 96 % hit rate. Near the ceiling the verdict should be "You're hitting almost everything; nothing to fix". Also "beats in 100 % of resamples" overstates certainty from 14 arrows when both gains are tiny.
- **[ui] P2**: the hit-rate heatmap has no axis titles (x = spread σ, y = |bias|, in cm). The reader has to infer them from the "you" diamond.
- **[ui] P2**: the simulator's controls sit under "What the data says" and a stray "– More knobs" label, though it is all simulated. Rename it "The simulated archer" and give it a heading.
- **[bug] P3**: "Export current arrows / Import from text" appears twice in the DOM (duplicated buttons in practice mode's More knobs).
- **[ui] P3**: "Bias x: **6.6 cm left**, interval **-9.7 to -3.5**" mixes a sign convention with a word. Use "3.5 to 9.7 cm left".
- **[ui] P3** (from the earlier review, still true): black outer rings vanish against the dark background.

---

## 4. Where I disagree with the owner's feedback
1. **"Add a conclusion"**: yes, but as a short answer card right after the toy, not an essay at the bottom. Most pages already have too much text below the fold. The fix is subtraction (one question per page, side quests collapsed), not addition.
2. **Kyudo "what the hell is that doing?"**: the concept is the strongest teaching idea on the site. Reframe it (two archers, guess who hits more); don't cut it.
3. **Julekalender recommender**: good idea, but on today's 6 tags it would return arbitrary picks among 19 identical calendars. It needs 3–5 richer features per calendar and the missing post-2008 calendars first. Otherwise it will embarrass the page the moment someone picks a recent favourite.
4. **Board game "UI doesn't line up"**: true, but the bigger problem is that his own first test (Catan) breaks: it silently fails as typed, and with the right string it recommends Monopoly. Fix the ranking before the CSS.
5. **Time in the market**: agree fully. And I would pick "how long must you hold" over "can you time it" as the question, because the missed-best-months framing is the weaker, more rhetorical claim.
