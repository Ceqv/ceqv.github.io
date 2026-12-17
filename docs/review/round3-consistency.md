# Round 3 review: correctness and coherence across all 30 pages

Date: 17 Dec 2026. I only changed this file; no site files were edited.

## How I checked

- **Rendered text, not source.** A CDP script (`/tmp/r3/dump.mjs` with `extract.js`) loaded every page plus the homepage with `?theme=light`, waited 4 s for count-ups to finish, and saved `<title>`, h1, kicker/badge, the `.question` paragraph, the lede, every KPI, the verdict(s), the answer card, all h2/h3 and the full `main` text. The output is in `/tmp/r3/dump.json`. I compared these with each other, with `meta.json`, `projects.json`, the homepage and, where I had a doubt, with `data/*.json`.
- **Contrast.** `contrast.js` ran on every page in light and dark mode. It forces `.reveal` elements visible, walks every visible text node, composites its colour (including opacity) over the effective background, and flags anything under WCAG AA (4.5:1, or 3:1 for large text). Plotly SVG text was checked separately against the page background. I looked at screenshots of every hit to drop false positives, such as white labels inside coloured bars. The screenshots are `/tmp/r3/*.png`.
- **Stress test.** `CDP_PORT=9651 SHOTS=/tmp/r3/st node scripts/stress_test.mjs` over the homepage and all 30 pages. The log is `/tmp/r3/stress.log`. 30 pages had 0 exceptions, except **boardgame-recommender with 10**. stocks-vs-bonds has 1 empty chart. The home run crashed inside the harness itself (see Home).
- Tags: **P1** fix before sharing (wrong or invisible), **P2** should fix (contradiction, stale text, misleading badge), **P3** polish.

## What got better since rounds 1–2

The round-2 P1s are fixed on flat-vs-stocks (both incomes now in the answer), julerally (real shuffle test, one metric), last-petrol-car (answer leads with "not on these trends"), black-friday (tone), salary-guess (signs) and christmas-trade-balance ("tree lights −37" used everywhere). Also fixed:
- the julehjerter mirror and turn-over labels;
- the "15 projects" footer;
- the juleferie PYTHON PARITY tile;
- the "from memory / in this environment" notes;
- nissevenner's 7 KPIs, now 5.

Titles agree across `<title>`, h1, meta.json, projects.json and the homepage on 28 of 30 pages.

---

## Cross-cutting

- **X1 [P2] Purple emphasis in the answer card is low-contrast in light mode, on all 8 "Free choice" pages** (candy, spotify, boardgame, global-temperature, kyudo, last-petrol-car, wedding-dates, coalition-builder). The answer card is dark (#141210) even in light mode, but the `<em>` in its heading uses the light-mode category colour #5b3fd6: **2,78:1**. Examples: "A better candy is a hypothesis, not a forecast", "11 points", "547.000", "2044". Fix: inside `.answer`, always use the dark-mode category colour (#a593ff), because the card is always dark.
- **X2 [P3] Number locale is split down the middle.** About 15 pages use English style ("18.7%", "2,200 kcal", "42,176x"): risalamande, pakkeleg, white-christmas, julefrokost, julekalender, lyset-vender, time-in-the-market, cape, stocks-vs-bonds, candy, spotify, boardgame, global-temperature, kyudo. The rest use Danish style ("36,8 %", "14.833"). Several pages also mix styles internally (listed per page below). Fix: choose one site-wide convention. At minimum, make each page consistent with itself.
- **X3 [P2] Homepage data badges still disagree with the pages.** julefrokost and julebonus are listed per page. Also: risalamande shows "real + sim" while its kicker says only "Simulated", and lyset-vender shows "exact maths" while the page says "Computed (NOAA solar algorithm)". The label map is in `index.html:111` (`computed → "exact maths"`, `mixed → "real + sim"`). Fix: relabel `computed` as "computed". Give julebonus-tax and julefrokost honest values.
- **X4 [P3] Category names.** The homepage says "Everything else" and "Christmas". Page kickers and crumbs say "Free choice" and "Danish Christmas". Fix: use one set of names.
- **X5 [P3] Crumb styles are mixed.** Most crumbs are short names ("Kyudo simulator"), but some are full questions: coalition-builder, wedding-dates, flat-vs-stocks, cape, stocks-vs-bonds, time-in-the-market, pakkeleg, risalamande. Fix: use short names everywhere.
- **X6 [P3] Plotly's default #444 text in dark mode.** Bar labels on orange (julehjerter "Designs (turned over = same)": "11.656", "23.457.687.868") and on mid-blue heatmap cells (julekalender `#heat`) are only just readable. Fix: set `textfont.color` from the theme in DS.layout.

---

## Per page

### Home
- **[P2]** "Start here", the Everything-else card list and the next/previous link on last-petrol-car all use the old kyudo title: "When an archer misses, is it because they aim wrong or because they're inconsistent?". See kyudo below.
- **[P3]** The banner reads "› 8,000 simulated retirements, now with Danish tax" and the card reads "8,000 simulated retirements, now with Danish taxes." The FIRE page itself says "8.000". Other oneliners also use English style ("4,600 candidates", "1,382 couples") next to "12.300 kr." and "65.536". Fix: unify the locale and pick "tax" or "taxes".
- Tooling note, not a site defect: the stress harness crashes on the homepage chips ("Cannot read properties of undefined (reading 'click')", `scripts/stress_test.mjs:179`). "Show all …" chips change the `.chip` list while the loop runs, so re-query inside the loop.

### risalamande-almond
- **[P3]** The kicker badge says "Simulated", but the page has a real StatBank price section ("Real consumer prices from Statistics Denmark, 2000 to Nov 2026"). The homepage says "real + sim". Fix: kicker "Simulated + real prices".
- **[P3]** The KPI "+6.2 pp" is green #0aac23 on #fffdf8: 2,98:1 (just under 3:1 for large text). Fix: use a darker light-mode green (#0a7a1c is already used on julehjerter).
- **[P3]** "1.50x your fair share": use "×" as every other page does.

### pakkeleg-simulator
- **[P3]** The answer card says "In the tournament table (**python reference**, 5 players, 8 min) …". That is an author-process term in reader copy. Fix: "In the strategy table below (5 players, 8 min) …".

### white-christmas-odds
- **[P1]** The lede still says: "About 9 %: the official bar … was last cleared in 2010, **and the toy below gives the same number at its default settings**." This is the house-rule leak from round 2 §0, still present on this page (it is in the HTML, line 37). Fix: delete the clause.
- **[P2]** The question paragraph is hard-coded: "**It is 17 December** and the forecast is still silent…" (line 36). Round 2 fixed the same problem on julehjerter. This one goes stale tomorrow. Fix: "A week before Christmas the forecast is still silent…", or fill the date in JS.
- **[P3]** In the KPI row, "STATIONS WITH SNOW 100 % · 27 of 27 reporting stations" sits right after "CHANCE … 2026 · 9 %" with no year. It describes 2010 (the map year). Fix: label it "Stations with snow, 24 Dec 2010".
- **[P3]** The Method says "Parity check (JS vs Python, all-past flat-prior model): max deviation 1.4e-16 (match)." This is a self-test shown to readers. Fix: move it to the console or behind `?debug`.
- **[P3]** The heading "Christmas Eve warmed about 1.1 °C per decade since 1991 (p = 0.09, **35 days**…)" should say "35 Christmas Eves".
- **[P3]** Locale mix on one page: "9.4 %" (English decimal, Danish spacing) next to "9 %"; and "1996–2025" next to "(1990-2025)".

### julefrokost-optimizer
- **[P2]** The answer heading reads "Spend your calories first: 16 dishes, **153 kr..**" with a double period. Fix: when the template ends in "kr.", don't add a full stop.
- **[P2]** The homepage badge "real + sim" is wrong: nothing on this page is simulated (the kicker says "Curated + my own score"). Fix: set `data` to `curated`, or add a "real + curated" label.
- **[P3]** English style ("2,200 kcal", "61%") while the neighbouring Christmas pages use Danish style.

### julekalender-history
- **[P3]** Mixed percent spacing on one page: "70 calendars (85%)" in a KPI vs "87 % similar" in the lede and cards.

### black-friday-vs-christmas
- **[P2]** One insight contradicts the chart above it. The insight says: "For shops overall December's lead shrank by about 17 points **while November gained about 9, so most of the move is a shift from December, not extra spending**." The heading says "November +8 points, December −9 points". The data (`bf.json`, G47) give Nov 1,0219→1,1062 (+8,4) and Dec 1,2332→1,1450 (−8,8), so it is roughly half and half. Also, an index normalised to each year's mean cannot say anything about "extra spending". Fix: "November gained about 8 points and December lost about 9: roughly half each."
- **[P3]** The Plotly annotations "December +4 pts" and "December wins →" are orange #f47230 on the light background: 2,55:1.

### christmas-birthdays
- **[P2]** The "three-way tie" is not supported by the page's own numbers. The answer card says "24 and 25 December and 1 January are close to a three-way tie for rarest. Next come 25 December (70 %), 1 January (73 %)…". At 67 % vs 73 %, 1 January is about 190 births (≈2,9 SE) behind, not a tie. The verdict ("narrowly ahead of 25 December and 1 January") and the KPI note ("the top three are close") repeat the claim. Fix: "a near-tie with 25 December (≈1,4 SE); 1 January is next".
- **[P3]** "SATURDAY VS MONDAY -14 %" uses a hyphen; the rest of the page uses "−".

### christmas-trade-balance
- **[P3]** The Plotly annotation "Denmark earns →" is green #0aac23 on light: 2,68:1. Use a darker green.

### lyset-vender
- **[P3]** The homepage badge says "exact maths", but the page uses the NOAA approximation (good to "0.5 minutes" by its own Method). Fix: show "computed" (see X3).

### nissevenner-hat
- **[P2]** Locale switches inside the page. The hero says "36,8 %", "14.833 of 40.320" and "2,7". The Method says "1/e = 0.36788", "**14 833 of 40 320 = 36.8 %**", "probability 63.2 %", "13.5 %", "300 000 first draws", and a KPI says "YOUR LAST 10 000 HATS". Fix: use one style ("14.833", "36,8 %", "10.000").
- **[P3]** The Method says "Everything on this page is maths plus simulation, **so the data type is "computed"**." This is internal taxonomy. Delete the clause.
- **[P3]** "only single-circle assignments can occur, so **nobody can ever swap gifts with one person in a pair**" is garbled. Fix: "so no two people ever give to each other".

### juleferie-optimizer
- **[P3]** Calendar contrast. Out-of-range day numbers ("Dec", "12") are 1,8–2,3:1 in both themes, and the booked-day label "book" is white on #ff5a6e (3,0:1) in dark mode. If the out-of-range days are meant to be muted, 3:1 is still the floor.
- **[P3]** The Method says "checks itself against the Python reference table … (924 cases, all in agreement)". This is a self-test (see white-christmas). It is acceptable in Method, but drop it if you want consistency with the other fixes.

### julehjerter
- **[P2]** The chart heading "65.536 four-strip weaves, 68.719.476.736 six-strip ones, **and most of them hold**" is wrong for four strips: only 34,7 % hold (the next chart shows 34,68 %). Fix: "…and from 5×5 on, most of them hold".
- **[P3]** The answer eyebrow "SO, HOW MANY HEARTS CAN YOU WEAVE, AND WHICH FALL APART?" doesn't match the h1 "…which ones truly interlock?".
- **[P3]** The KPI "HOLDS TOGETHER 22.730 · 34,7 %" repeats the hero KPI "HEARTS THAT HOLD 22.730 · 34,7 %". Drop one.
- **[P3]** The log-axis tick "1,000" is English style, next to "1 million" and "65.536".

### christmas-hot100
- **[P2]** `<title>` is "How Billboard's rules hid Christmas songs, then unleashed them", while the h1, meta.json and projects.json say "…hid Christmas songs **from the charts**, then unleashed them". Fix: sync `<title>`.
- **[P2]** The answer eyebrow is the **old h1**: "SO, WHEN DID CHRISTMAS SONGS TAKE OVER THE CHARTS?". Fix: "So, how did the rules hide them, and what unleashed them?"
- **[P2]** The category contradicts itself. The kicker and projects.json say "Danish Christmas", the crumb says "/ **Free choice** / Christmas on the Hot 100", and the question opens with "Not a Danish chart". Fix: pick one. Free choice fits the content.
- **[P2]** The age claim overreaches. The answer says "26 % … first reached the Hot 100 at least ten years earlier, **so old songs explain part of the jump, not most of it**". But the Method says years-since-debut is "a floor on its real age", so 26 % is a lower bound and "not most" doesn't follow. The heading "**Only** 23 % of December 2020's holiday songs were under two years old" and the insight "Not every strong December is old music, though: a quarter of the 2020 entries were under two years old" use the same number to argue opposite things. Fix: "at least a quarter are 10+ years old and at most a quarter are new", and keep the framing neutral in both places.
- **[P3]** "What would change this." ends with a full stop; every other page uses a colon.

### time-in-the-market
- **[P3]** The KPI labels read literally "**MISS N BEST**" and "**MISS N WORST**". Fix: fill in N (currently 20) or write "Miss the best months".
- **[P3]** The span is described three ways: "**155 years** hold only about 15 independent decades" in the answer, "**150 years** contain only about 15" in the Method, and "1871-2026, **156 years**" in the KPI. Fix: compute it once.
- **[P3]** Across pages: "$1 invested in 1871 became **$42,176**" here vs "all stocks **$42,182**" on stocks-vs-bonds, for the same real total-return series. Fix: explain the difference (monthly rebalancing or rounding) or align the two.
- **[P3]** This is the only page without the site footer ("Part of Infinite Data Science…").
- **[P3]** The Plotly annotation "selected period: 7.1%" is orange on light: 2,55:1.

### cape-valuation
- **[P3]** The KPI "IN-SAMPLE R² 0.25 · 10-year, full sample, in-sample" duplicates "R² OF THE FIT 0.25".
- **[P3]** The answer heading "**Yes, roughly**: expect about 0.8% a year real" sounds more certain than the body, which says the model is "barely better than guessing the average", and the lede ("read it as 'expect less', not as a timing signal"). Fix: "Expect less: about 0.8 % a year real, though the model barely beats the average".

### stocks-vs-bonds
- **[P3]** Stress test: with `start = 2021`, `#c-roll` (rolling 10-year return) renders 1 trace with 0 points and no message. Fix: show "needs at least 10 years".
- **[P3]** The hero KPI "RETURN PER UNIT OF RISK 0.62" is the user's 60 % mix, while the lede and answer lead with 40 % (0.65). Fix: label it "your 60 % mix" so the two numbers don't look contradictory.

### fire-monte-carlo
- **[P3]** The Method uses English style ("8,000 paths", "DKK 79,400") on a page that otherwise says "8.000" and "187.500 kr.".
- **[P3]** The KPI note reads "= 187.500 kr. per year **after tax**" while the tax KPI says "no tax selected". Fix: say "(no tax)" in that state.

### danish-mortgage
- **[P2]** The answer card says "A borrower who took the loan in December 2021 lost **54.358 kr..**" with a double period (same template bug as julefrokost).
- **[P3]** The Method uses English style ("5,000 paths", "3,000 paths") and shows two public parity lines ("max deviation 0,0000 kr. per million (match)").

### flat-vs-stocks
- **[P3]** The question and the homepage oneliner say "Everyone knows a Copenhagen flat rose **about 15× since 1992**". The toy can't start before 1996 because the stock index starts at the end of 1995, and the default shows "13,0× in kroner". Fix: "about 13× since 1996", or add a note.
- **[P3]** The Plotly annotation "OMXC 6,8×" is orange on light: 2,55:1.

### julerally
- **[P3]** "**3436** of 4.000 shuffles" is missing the thousands separator (3.436).
- **[P3]** The projects.json tagline has "and **an shuffle** test" (should be "a shuffle test").
- **[P3]** "…gave their best **1 month** a hit rate this high" should be "best month" when k = 1. The Method's "about 3.8 % per month" is English style.
- **[P3]** In dark mode, the selected month chip ("Dec") is white on #3ccf7f: 2,0:1. Use dark text on the green.

### julebonus-tax
- **[P2]** The homepage badge says "**exact maths**" (`data: computed`), but the page is built on real kommune rates (kicker: "Real kommune rates + 2026 rules as assumptions"). Fix: use `real`, or a "real + rules" label.
- **[P3]** One answer paragraph says the bonus is "taxed at 38,5 %" and then "your next krone is taxed at **38 %**". Use 38,5 % in both places.

### salary-guess
- **[P3]** Mixed separators on one page: "at least **1,000** full-time employees", "**3,000**", "160 to **1,000** kr./h" next to "1.000" elsewhere.

### candy-power-ranking
- **[P3]** The "Load into designer" button (blue #257de0 on #fffdf8) is 4,06:1. Also see X1.

### spotify-genre
- Only X1 and the locale note (X2).

### boardgame-recommender
- **[P1]** **The hero KPI game name is invisible in dark mode.** `#k-bmn strong` ("Twilight Imperium: Fourth Edition") is rgb(18,17,16) on #1b1a18: **1,08:1**. The screenshot is `/tmp/r3/bg-dark-hero.png`. A hard-coded dark text colour is not theme-aware. Fix: `color: var(--text-primary)`.
- **[P1]** The lede's "closest" claim contradicts the list. The lede says "the **closest** well-rated game among 4,598 is Twilight Imperium: Fourth Edition, a **55%** match". The answer says "…is a 55% match, followed by Twilight Imperium: Third Edition (**62%**) and Star Trek: Ascendancy (**62%**)", and the cards show #1 55 % similar, #2 62 %, #3 62 %. Ranking is similarity × rating^weight, so #1 is the best *blend*, not the closest. Fix: lede "the best blend of similarity and rating is TI4 (55 % similar, ★ 8.68)". Answer: "…ranked first because of its rating; TI3 and Star Trek: Ascendancy are closer look-alikes (62 %)".
- **[P2]** Stress test: **10 uncaught exceptions**, "Resize must be passed a displayed plot div element". They appear when typing in the favourite box (`input#bp0`). `clr()` at line 314 calls `Plotly.Plots.resize(el)` on a chart inside a closed `<details>`. Fix: guard with `if (el.data && el.offsetParent)`, or catch the promise.

### global-temperature
- **[P2]** The break year (1975) and the dates on the rates (1970) don't match. The KPI reads "WARMING TOOK OFF 1975 · best-fit hinge in the trend; **since 1970** 0.20 °C/decade, **before 0.03**", and the answer reads "about 0.03 °C per decade **before 1970** and 0.20 since". In `temp.json` (GISTEMP), 0.03 is `rate_pw_pre`, the piecewise slope *before the 1975 hinge*; 0.20 is `rate_1970` (OLS 1970–2025); the piecewise post-hinge slope is 0.19. Fix: "0.03 °C/decade before 1975 and 0.19 after (piecewise); 0.20 since 1970 (straight line)".
- **[P3]** "2025 VS 1850–1900 +1.41 °C" and "LATEST FULL YEAR +1.41 °C" show the same number twice. Drop one.
- **[P3]** "95 % CI" and "95% CI" both appear on the page, and "of 5000 block-bootstrap resamples" has no separator.

### kyudo-simulator
- **[P2]** The title is out of sync in four places. The h1 is "When an archer misses, **is it bad aim or an inconsistent release?**". `<title>` is "…is it because they aim wrong or because they **are** inconsistent?". meta.json, projects.json, the homepage "Start here", the homepage card and last-petrol-car's next-page link all say "…because they're inconsistent?". Fix: propagate the new h1.
- **[P2]** The guessing game is spoiled. The toy says "the numbers stay hidden until you guess" and the KPIs show "?". On load, though, the answer card already says "The precise but off-centre archer hits **11 points** more… Archer A hits 84.8 %, B 73.8 %", and the chart heading says "Archer A starts 11 points ahead". Fix: hide or blur the answer card and that heading until a guess is made (or after a scroll past the toy), or drop the "hidden until you guess" promise.
- **[P3]** "84.8 %" uses an English decimal with Danish spacing, next to "%"-style ticks.

### last-petrol-car
- **[P2]** The long-run figures contradict each other. The hero note (computed) says "Everyday petrol cars … level off at **about 51.000 by 2100**". The hard-coded Method insight (line 143) says "the model settles at a few tens of thousands … (**27.000 to 47.000** between 2050 and 2100)". Fix: compute the range from the same run, or drop the numbers from the insight.
- **[P3]** "Biggest mover in this list: Electric share 90 % (after 2100)": the biggest mover is a lever that pushes the date past the horizon. Fix: "Biggest delay: …" and report the biggest improvement separately.

### wedding-dates
- **[P3]** Locale mix on one page: "**3,136** weddings", "**6,940** dates", "within **31,600 to 32,900**" next to "83.607 of 592.274" and "1,8 times". The homepage oneliner uses "1,382 couples".

### coalition-builder
- **[P1]** **The h1 asks a question the default page can't answer.** "How small a swing would have flipped the 2026 Folketing election?" But the only preset is "an alphabetical split by party letter, chosen only because it carries no political meaning" (A–M vs O–Å). So the hero number (547.000) and the answer card ("Group 1: already a majority / Group 2: about 547.000 voters") describe an arbitrary grouping, not the election. Removing the bloc preset solved the neutrality problem from round 2, but left the h1 promising something the page no longer delivers. Fix, either:
  - (a) rename the h1, title, meta, projects.json and crumb to e.g. "How many voters would have to switch to give a group of parties a majority?" and keep the alphabetical default; or
  - (b) add a neutral "the two 2026 blocs" preset (both shown side by side, colours without bloc meaning) and make it the default.
- **[P2]** The verdict and the hero describe different groups. The hero is about Group 2 ("Group 2 is behind: 547.480 voters"), but the verdict and the chart target Group 1: "Switching 0 voters … to Group 1 gives Group 1 115 seats… **Group 1 already has 88 with no swing**" (it has 115). Fix: default the target and slider to the group that is behind, and word it as "already has a majority (115 ≥ 88)".
- **[P3]** "AT THE SWING YOU SET 115 seats · **Group 1 has the 88 line**" should read "Group 1 is over the 88 line".
- **[P3]** The StatBank English party labels are shown as-is: "Conservative **Peoples** Party", "Socialist **Peoples** Party", "Danish **Peoples** Party", "**Moderats**", "Venstre, **Denmarks** Liberal Party". Fix: add a display-name map (People's, Moderates, Denmark's).
- **[P3]** The crumb is the full question; most other crumbs are short names (X5).

---

## Summary table

| Page | P1 | P2 | P3 | Headline defect |
|---|---|---|---|---|
| Cross-cutting | 0 | 1 | 4 | Purple `<em>` in the dark answer card is 2,78:1 on 8 pages (also X3, counted per page) |
| home | 0 | (kyudo) | 1 | Old kyudo title in Start here and the card |
| risalamande-almond | 0 | 0 | 3 | Kicker "Simulated" vs real price section |
| pakkeleg-simulator | 0 | 0 | 1 | "python reference" in the answer card |
| white-christmas-odds | **1** | 1 | 4 | "toy below gives the same number…" still in lede; hard-coded "It is 17 December" |
| julefrokost-optimizer | 0 | 2 | 1 | "153 kr.."; homepage badge "real + sim" |
| julekalender-history | 0 | 0 | 1 | "85%" vs "87 %" |
| black-friday-vs-christmas | 0 | 1 | 1 | Insight "November gained about 9, most is shift from December" vs data +8,4/−8,8 |
| christmas-birthdays | 0 | 1 | 1 | "three-way tie" with 1 Jan at 73 % vs 67 % |
| christmas-trade-balance | 0 | 0 | 1 | Low-contrast green annotation |
| lyset-vender | 0 | 0 | 1 | Badge "exact maths" |
| nissevenner-hat | 0 | 1 | 2 | "14 833 of 40 320 = 36.8 %" vs "14.833", "36,8 %" |
| juleferie-optimizer | 0 | 0 | 2 | Calendar contrast |
| julehjerter | 0 | 1 | 3 | "…and most of them hold" (34,7 % at 4×4) |
| christmas-hot100 | 0 | 4 | 1 | Old h1 as answer eyebrow; `<title>` ≠ h1; crumb Free choice vs kicker Danish Christmas |
| time-in-the-market | 0 | 0 | 5 | "MISS N BEST"; 155/150/156 years; no footer |
| cape-valuation | 0 | 0 | 2 | Duplicate R² KPI |
| stocks-vs-bonds | 0 | 0 | 2 | Empty rolling chart at start=2021 |
| fire-monte-carlo | 0 | 0 | 2 | "after tax" with no tax |
| danish-mortgage | 0 | 1 | 1 | "54.358 kr.." |
| flat-vs-stocks | 0 | 0 | 2 | "15× since 1992" not reachable in the toy |
| julerally | 0 | 0 | 5 | "3436 of 4.000"; "an shuffle test" |
| julebonus-tax | 0 | 1 | 1 | Homepage badge "exact maths" for real kommune rates |
| salary-guess | 0 | 0 | 1 | Separators |
| candy-power-ranking | 0 | 0 | 1 | Button contrast |
| spotify-genre | 0 | 0 | 0 | (X1 only) |
| boardgame-recommender | **2** | 1 | 0 | Hero game name invisible in dark; "closest … 55 %" while #2/#3 are 62 %; 10 exceptions |
| global-temperature | 0 | 1 | 2 | Hinge 1975 but rates "before/since 1970" |
| kyudo-simulator | 0 | 2 | 1 | Title out of sync in 4 places; answer card spoils the guess |
| last-petrol-car | 0 | 1 | 1 | "51.000 by 2100" vs "27.000 to 47.000" |
| wedding-dates | 0 | 0 | 1 | Separators |
| coalition-builder | **1** | 1 | 3 | h1 "flipped the 2026 election" vs default alphabetical split |
| **Total** | **4** | **20** | **57** | **81 defects** |

## Top 15 to fix first

1. **boardgame-recommender [P1]**: in dark mode the hero game name is 1,08:1. Give `#k-bmn strong` the colour `var(--text-primary)`.
2. **coalition-builder [P1]**: the h1 promises "flipped the 2026 election" but the default is an alphabetical split. Rename the h1 (and title, meta, projects.json) or add a neutral "2026 blocs" default.
3. **white-christmas-odds [P1]**: delete "and the toy below gives the same number at its default settings" from the lede.
4. **boardgame-recommender [P1]**: "closest … 55 % match" while #2 and #3 are 62 %. Call #1 the "best blend of similarity and rating".
5. **kyudo-simulator [P2]**: sync `<title>`, meta.json, projects.json and the homepage with the new h1 "…bad aim or an inconsistent release?".
6. **christmas-hot100 [P2]**: replace the old-h1 answer eyebrow and sync `<title>` with the h1.
7. **christmas-hot100 [P2]**: settle on one category (the crumb says Free choice; the kicker and projects.json say Danish Christmas).
8. **global-temperature [P2]**: "0.03 before 1975, 0.19 after (piecewise); 0.20 since 1970 (OLS)" instead of "before/since 1970".
9. **boardgame-recommender [P2]**: guard `Plotly.Plots.resize` in `clr()` (line 314) against hidden charts (10 exceptions).
10. **Free-choice pages, X1 [P2]**: inside the dark `.answer` card use #a593ff, not #5b3fd6 (2,78:1, 8 pages).
11. **julefrokost and danish-mortgage [P2]**: fix the "kr.." double period in the answer templates.
12. **julehjerter [P2]**: "…and from 5×5 on, most of them hold" (4×4 is only 34,7 %).
13. **last-petrol-car [P2]**: compute the "27.000 to 47.000" range or drop it; the hero says 51.000 by 2100.
14. **Homepage badges [P2]**: julebonus-tax "exact maths" → real; julefrokost "real + sim" → curated; `computed` label → "computed".
15. **kyudo-simulator [P2]**: hide the answer card and the "11 points ahead" heading until the reader guesses, as the toy promises.

Close runners-up: white-christmas hard-coded "It is 17 December" (P2), the black-friday insight that contradicts its own chart (P2), christmas-birthdays "three-way tie" (P2), coalition verdict about the wrong group (P2), nissevenner locale switch inside the Method (P2).
