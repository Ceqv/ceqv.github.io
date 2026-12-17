# Fresh-eyes review, round 2: the 15 new projects + a 30-item homepage

Reviewer hats: data scientist, designer, QA. Date: 17 Dec 2026. I only read the site; this file is the only thing I changed.

**Setup.** `CDP_PORT=9600 SHOTS=/tmp/qa node scripts/stress_test.mjs home <15 new slugs>`. Screenshots are in `/tmp/qa` (`<slug>-first.png`, `-dark-first.png`, `-m-first.png`, `-full.png`, `-m-full.png`). For each page I also loaded the default state with a small CDP script (`/tmp/rv/dump.mjs`) and read the hero, KPIs, verdict and answer card. Then I compared them with `analysis/build.py`, the data JSON and the README.

**Stress test result:** 0 exceptions, 0 console errors, 0 NaN/undefined, no 390px overflow on any of the 16 targets. The engineering is solid. The problems are almost all **content and statistics**.

Tags: [bug] = wrong behaviour/number; [ui] = visual/layout; [content] = copy, framing, statistics. P1 = fix before sharing, P2 = should fix, P3 = nice to have.

---

## 0. Cross-cutting (affects many new pages)

- **[content] P1: the house rule leaks into the copy.** 12 of 15 new ledes end with some version of "…and the toy below shows the same number at its default settings" (christmas-birthdays, christmas-trade-balance, lyset-vender, nissevenner-hat, julerally, flat-vs-stocks, julebonus-tax, julehjerter "the weaver below shows…", christmas-hot100, wedding-dates, last-petrol-car, coalition-builder in spirit). That sentence was a rule for authors (round-1 §1.3), not something to tell readers. Repro: `grep -n "toy below" projects/*/index.html`. Fix: delete the clause. The bold number already does that job.
- **[content] P2: footer says "15 projects by Cédric" on all 30 pages.** Repro: `grep -l "15 projects" projects/*/index.html | wc -l` → 29, plus the footers. Fix: drop the count, or fill it from projects.json in common.js.
- **[content] P2: author process notes are public.** coalition-builder Method: "I could not open the election act itself in this environment, so the rules above are summarised from memory". wedding-dates: "I could not verify the reason…". christmas-hot100: "I could not verify the rules that applied in the 1960s". julebonus-tax: "come from a secondary rate overview (themis.dk) and were not confirmed on skat.dk". Being honest about uncertainty is good. "In this environment" / "from memory" is not. Turn each into a cited source or a one-line caveat.
- **[content] P2: internal self-tests shown as KPIs.** juleferie-optimizer has a hero-row tile "PYTHON PARITY 100 % — 924 year/toggle/budget cases match". julebonus-tax prints a parity span in Method. Round 1 already flagged danish-mortgage's public "MISMATCH". Move these checks to the console or to a `?debug` flag.
- **[content] P2: KPI overload.** nissevenner-hat has 7 KPIs, last-petrol-car 7, christmas-birthdays 5, the rest 5. The house rule is one KPI that answers the h1. At most 3 should sit beside the toy; demote the others to "Going deeper".
- **[content] P2: homepage data badges don't match the pages.** lyset-vender is listed "simulated" but the page says "Computed (NOAA solar algorithm)". julehjerter is "simulated" but the page says "Exact maths, no data". juleferie-optimizer is "curated" but it is computed from calendar rules. julebonus-tax is "real + sim" but nothing is simulated (real rates + assumed rules). nissevenner-hat is "simulated" but the page says "Simulated + exact maths". Add a `computed` value to `data` in projects.json and use it for these pages.
- **[content] P3: number locale.** julehjerter is the only page in English style ("65,536", "34.7 %"); every other page uses Danish style ("65.536", "34,7 %"). Homepage oneliners mix them too ("1,382 couples", "65,536 ways" next to "12.300 kr."). Pick one site-wide.
- **[ui] P3: accent colours are fine.** Category colour comes from projects.json → `body[data-cat]` in common.js: Christmas red, Finance green, Free purple, correct in light and dark on all 15. Note that projects.json has no per-project `accent` field, so if per-project accents were intended, they are not wired. christmas-hot100 is a Christmas topic filed under "Free choice" (purple). Consider moving it to Christmas, or accept it as a deliberate "not Danish" choice.
- **[ui] P3 (mobile): toy below the fold.** On every new page the toy starts below the first 844px on mobile. Kicker + h1 + a mono "question" paragraph + lede take a full screen (see `/tmp/qa/*-m-first.png`). The mono `.question` paragraph is the main culprit: it is small, grey and hard to read at 390px. Use the body font, or hide it under 480px.

---

## 1. Per project

### 1.1 coalition-builder: *How small a swing would have flipped the 2026 Folketing election?*
Default: Group 1 (A,B,F,Å,Ø) 84 seats, 6 short, **102.061** voters. Lede says "about 102.000". Lede, KPI and answer card agree. The seat maths checks out: national Hare/largest remainder over 175 among parties ≥ 2 %, and it reproduces 2026 exactly (A38 B10 C13 F20 H4 I16 M14 O16 V18 Æ10 Ø11 Å5). Validation over 6 elections is shown. Nice work.

- **[content] P1: neutrality, for three reasons.** (a) Only Group 1 (the red bloc) gets the hero number, the lede and the answer card. Group 2 needs 309.317 voters (17 seats short), but you only see that after switching the "Group that needs 90 seats" select. (b) The "Common media grouping" preset leaves **H (Borgernes Parti) unassigned**. Most Danish media count H in the blue bloc, so Group 2 shows 73 instead of 77. (c) The colours: series-1 **blue** is used for the red bloc and series-2 **orange** for the blue bloc. To a Danish reader that looks inverted or partisan. Fix: show both groups side by side in the hero ("Group 1 needs ≈102.000, Group 2 ≈309.000"). Either put H with Group 2 or say why not. Use colours with no bloc meaning, e.g. purple/teal. Repro: load page, read lede; open More knobs → target Group 2.
- **[content] P1: the h1 promises the *smallest* swing; the hero shows a pro-rata swing.** The default source is "all parties outside the group", spread in proportion to votes. That is one swing, not the smallest. Repro: set *Voters switch away from* = "Neither (and independents)" and Group 1 reaches 90 at **71.151**, about 30 % less. The reason is that taking votes from H pushes it under 2 % and its 4 seats are redistributed. Fix: either rename the h1/KPI to "How many voters, switching evenly…", or search over sources and report the true minimum with its source ("cheapest route: 71.151 voters, mostly from H/M"). The threshold mechanism is the most interesting finding on the page, and the hero hides it.
- **[content] P2: North Atlantic seats.** All 4 default to "Neither", so Group 1 must reach 90 from mainland seats alone. In practice the NA seats usually split 2–3 for the red bloc, which would cut "6 short" to 3–4 and the hero to roughly 50–60k. The handling is transparent (subtitle + knobs) but buried in "More knobs", and the 2026 NA results are public. Offer a "2026 actual" NA preset, or at least add one line to the lede ("ignoring the 4 Faroese/Greenlandic seats").
- **[content] P2:** the non-monotonic swing (H falls under 2 % at about 111k voters on the default route) is not explained. The "Sweep the swing" animation shows a sudden jump with no caption. Add a note when a party crosses the threshold during the sweep.
- **[content] P2:** "summarised from memory… in this environment" (see §0).
- **[bug] P3:** `need()` is dead code. Hero `dataset.v` keeps the last number when the result is unreachable; the text is "–", which is correct, but a stale count-up can flash.
- **[ui] P3:** on mobile the green "Checked against the official result" box sits *above* the toy and fills about 2/3 of a screen (`/tmp/qa/coalition-builder-m-first.png`). Shorten it to one line with a details toggle.

### 1.2 christmas-birthdays: *Is Christmas Eve the worst day to be born in Denmark?*
Lede 67 % = KPI 67 % = answer. The adjustment is sound: a Poisson GLM `births ~ year-month + weekday`, fitted on non-holiday days, and 24 Dec still ranks 1 at 71 %. 29 Feb is handled as a per-occurrence mean.

- **[content] P2:** "rank 1 of 366" is fragile. 24 Dec (2.094 births) vs 25 Dec (≈2.195): the difference is about 100 births with a Poisson SE of about 65, i.e. about 1.5 SE. Say "one of the three rarest (with 25 Dec and 1 Jan)", or give an interval. The page does say "good to a few percentage points", but the headline still claims a strict first place.
- **[content] P3:** the verdict "Your parents picked the quietest day of the year" implies choice. The answer card itself says the data can't separate planned from spontaneous births. Use "You arrived on…".
- **[content] P3:** the year-month level for December is fitted on 27–30 Dec too, which are depressed "between-holiday" days. That slightly lowers December's expectation, so the adjusted 71 % is if anything conservative. Worth one line in Method.
- **[content] P3:** 5 KPIs; "Saturday vs Monday −14 %" belongs in Going deeper.

### 1.3 black-friday-vs-christmas: *Has Black Friday stolen Christmas?*
- **[content] P2: the lede and answer disagree in tone.** Lede: "Almost: … overtaking December in 2027". Answer heading: "Not yet for retail overall, but 2027 is when the trend crosses". The KPI's 95 % range is 2026–2029, so "already in 2026" is inside the interval, and the November 2026 data exist in the world but not here. Say "Not yet (Dec +4 points in 2025); the trend crosses around 2027 (2026–2029)".
- **[content] P2: days in month.** The index is per month. December has 31 days to November's 30 and loses 24–26 and 31 Dec as shopping days. Per calendar day, 2025 all-retail is Dec 1,15/31 = 0,0371 vs Nov 1,11/30 = 0,0370, essentially **tied already**. Mention it, or add a "per trading day" toggle.
- **[content] P3:** an OLS line through 11 points, extrapolated, with a "95 % range" for a crossing year (ratio of estimates) is shaky. Fine as long as the copy keeps "rough guide", which it does.

### 1.4 christmas-trade-balance: *Is Denmark a net exporter of Christmas?*
Lede +979 mio. kr. = KPI = answer. The maths checks out (839/979 = 86 %).
- **[content] P2:** "Yes, by a mile" for a basket of 6 CN8 codes chosen so that trees dominate. The caveat is there, but at the bottom. Fold it into the lede: "for the six goods customs labels Christmas".
- **[bug] P3:** the verdict says "Biggest drain: **led** lights (−33 mio.)" because `.toLowerCase()` turns LED into "led". The answer card says "Tree lights go the other way (**−37** mio. kr.)". These are two different aggregates (LED only vs LED + other lights) on the same screen. Use one.
- **[content] P3:** "pyntegrønt" is explained only in Method; add "(decorative greenery)" in the answer card.

### 1.5 lyset-vender: *When do Danish afternoons actually start getting lighter?*
Excellent. 14 Dec earliest sunset 15:37 and 29 Dec latest sunrise 08:39 for København match the almanac. Lede = KPI = answer. Clear and timely.
- **[content] P3:** the homepage badge says "simulated" (see §0). "Lyset vender" ("the light turns") is never translated on the page.
- **[content] P3:** 5 KPIs; "Sunset vs yesterday +10 s" and "Sunrise vs yesterday" could merge into one.

### 1.6 nissevenner-hat: *What are the odds someone draws their own name?*
Maths verified: D8 = 14.833 of 40.320, so P(fail) = 63,2 %; 2,7 draws expected. With couples I brute-forced 4.752 valid permutations → 8,48 draws ✓.
- **[content] P2:** 7 KPIs. "Exact chance first draw works 36,8 %" repeats "first draw works 36,8 %" in the hero note, and "Limit for a big group 36,8 %" repeats it again. Keep 2–3.
- **[content] P3:** "nissevenner" is not explained for non-Danes ("secret-Santa friends").
- **[content] P3:** the random-circle fix gives only single-cycle assignments, so it is not uniform over valid draws. The page says "each…"; check that it says it is a *different* distribution, not a fairer one.

### 1.7 juleferie-optimizer: *How few vacation days buy you the longest juleferie?*
I checked 2026 (11 days for 28–30 Dec), 2024 (12) and 2021 (6) by hand ✓.
- **[content] P2:** the "PYTHON PARITY 100 %" KPI tile (see §0).
- **[content] P3:** the 24 and 31 Dec assumption is stated in the lede, which is good. "feriedage" ("days of annual leave") is not glossed.
- Solid, useful, timely. Low-risk page.

### 1.8 julerally: *Does the Danish stock market leave a present under the tree?*
- **[content] P1: the "luck test" is not a test of luck.** With k = 1 month it reports December's **rank by mean** among the 12 calendar months (3/12 = 25 %). It can only take the values 1/12…12/12, so it can never be "significant". The insight "already accounts for the fact that you had twelve months to pick from" is wrong. I ran a real permutation test (shuffle the 360 monthly returns 20.000×): P(December mean ≥ observed) = **0,12**. P(the *best* of 12 months has a hit rate ≥ 22/30 by chance) = **0,85**. Binomial 22/30 vs the base rate 61,7 %: p = 0,13. Fix: replace the hero with the shuffle p-value, and add the look-elsewhere number for the hit-rate claim (which is the claim the lede and oneliner lead with).
- **[content] P1: the lede mixes metrics.** "Best hit rate of any month (22/30)" is followed by a luck number computed on **means**, where December is 3rd. Pick one metric for the question and use it throughout.
- **[content] P3:** the README assumes MPK13 is end-Dec 1995 = 100 and prepends 100 to get the Jan 1996 return. Assert this against the table's metadata.
- **[content] P3:** "one extreme year (2008, 2024)": 2024 isn't extreme for the year; say "December 2024 (Novo Nordisk)".

### 1.9 flat-vs-stocks: *Would a Copenhagen flat have beaten Danish stocks?*
- **[content] P1: the answer flips once both incomes are counted, and the page never shows that case.** Price-only gives flat +7 %. The answer card shows dividends alone (−41 %) and rent alone (+46 %) but never both, and both is the actual total-return question. Repro (More knobs): dividends 2 % + rent saved (net of upkeep) 3 % gives **stocks ahead by 24 %**; with 2 %/2 % stocks are ahead by 37 %. Fix: make "both incomes" the second line of the answer card, and say plainly "Only if you ignore what each asset pays you".
- **[bug] P2: two lead metrics.** The hero shows `flat/stock − 1` (−41 %); the verdict and answer heading show `stock/flat − 1` ("stocks ahead by 71 %") for the same state. Repro: dividends = 2 %, rent = 0. Use one symmetric measure.
- **[content] P2:** the lede "Barely, and only on price" and the answer heading "Yes, on these settings" have different tones. Use the lede's framing in both.
- **[content] P3:** a 4 % default loan rate for a 1996 purchase (real rates then were about 7–8 %) flatters the leverage line ("+139 %"). Make the default historically plausible, or label the line as illustrative. The KPI note "13,0× in kroner, 1,78× prices" is cryptic; write "consumer prices rose 1,78×".

### 1.10 julebonus-tax: *How much of your Christmas bonus do you keep?*
I checked the rules: AM 8 %, bundskat 12,01 %, personfradrag 54.100, beskæftigelsesfradrag 12,75 % up to 63.300 (computed on income after AM, not capped at 480k + 20k), mellemskat 7,5 % > 641.200, topskat 7,5 % > 777.900, toptopskat 5 % > 2.592.700. All match the 2026 reform as I know it. The marginal rate at 480k in København comes out as 8 + 0,92·(12,01 + 24,19·(1−0,1275)) = 38,5 % ✓, so the 12.307 kr. kept is right. Lede = KPI = answer = Python ref.
- **[content] P2: payslip vs final tax.** The page answers "what you keep after the annual tax". On the December payslip, the bonus is withheld at your trækprocent (or bikort rate), which can differ from that. The tax is settled later on the årsopgørelse (the annual tax statement). Readers looking at their payslip will see a different number. Add one line.
- **[content] P3:** "Cheapest kommune" depends on the church tick box. With church tax Rudersdal is cheapest (24,04 %); without, København is cheapest (23,39 %). The KPI flips silently. Say "cheapest incl. church tax".
- **[content] P3:** jobfradrag is omitted (stated in README, not on the page). It is maxed at this income so has no effect on the bonus, but say so. Remove the themis.dk/"not confirmed" note or turn it into a citation.

### 1.11 salary-guess: *Can you guess what Danes earn?*
- **[bug] P2: sign conventions.** "Median gap, same job **−5,2 %**" next to "Gap, all employees **8,9 %**": both are women relative to men, so one should be −8,9 % (the README says −9 %).
- **[content] P2:** the oneliner "I guessed the hourly pay of a doctor… then scored myself" promises something the page doesn't contain: no author score anywhere. Either add "My score: X %" or change the oneliner.
- **[content] P3:** three populations without explanation: 139 jobs (≥ 3.000 employees, game), 230 (README), 182 (gender chart). The gender-gap card is a second project; move it to Going deeper. "other hour definitions (these include pension and benefits)" is garbled: it is the *earnings* that include pension.

### 1.12 julehjerter: *How many flettede julehjerter can you weave?*
Maths verified by brute force: 22.874 patterns where every strip switches, 22.730 strongly connected ✓. 90 balanced ✓. A clever and lovely page.
- **[content] P2: "mirror image" is actually "turned over".** Transposing the matrix (red strip i ↔ white strip i, front/back preserved by viewing from the other side) is what you get by *flipping the heart over*. A true mirror image (photo reflected) maps M to 1 − Mᵀ. No heart can equal that, because its diagonal crossings would have to be both over and under. So up to mirror image there are exactly 22.730 / 2 = **11.365** designs, and "no heart is its own mirror image", which is a nicer fact. The caveat "counting turning the heart over as the same would shrink the counts further" is then also wrong, since that is what was counted. Please double-check my geometry, but the labels at least need care.
- **[content] P2: the physical model.** Each half of a real julehjerte is one piece of paper (strips joined at the base), so a single strip can't "lift off". The page models a loose woven mat. The caveat mentions it, but the h1 "which ones fall apart" sells it as physics. Rephrase as "which weaves truly interlock".
- **[content] P2:** "It is 17 December" is hard-coded in the `.question` paragraph (line 59) and will be stale tomorrow.
- **[content] P3:** English number locale ("65,536", "34.7 %"); "216 = 65,536" when copied as text (the superscript is lost; fine visually).

### 1.13 christmas-hot100: *When did Christmas songs take over the charts?*
- **[content] P1: the baseline is a chart-rule artefact.** Billboard moved holiday songs to a separate Christmas chart from 1963 and kept them off the Hot 100 for decades. Until Dec 1998, songs without a commercial single release were ineligible. The "0,4 per week 1963–2011" baseline and the "earlier boom 1958–62" are therefore mostly eligibility, not taste. The page says it "could not verify the rules… no cause is claimed". This is well documented: cite it and frame the comparison as within-rules (1999–2011 vs 2012–17 vs 2018–20).
- **[content] P2:** the data end in May 2021, so "Did it last?" (2021–2025) is unanswered. The lede discloses this, which is good. Consider a footnote with the commonly reported 2021–24 peaks, or a clear "data frozen" badge.
- **[content] P3:** "26 % … were recordings that first charted ten years earlier, so **much** of the jump is old songs". 26 % is a minority; reword to "a quarter".

### 1.14 wedding-dates: *Did Danes stampede to the altar on 26-06-26?*
Lede 181 = KPI = answer. The model is reasonable: Poisson GLM with year + month + weekday + month×Saturday + holiday + 4 pretty flags, leave-one-year-out CV, and standard errors widened for overdispersion (×√13), which is good practice.
- **[content] P2: the h1 is about a date that has already passed.** It asks a yes/no question that is answered with a forecast ("Probably yes"). And 181 is 1,8× an ordinary Friday but *below* a median summer Saturday (261), which is hardly a "stampede". Rephrase the h1 as "How many Danes married on 26-06-26?" or "Do pretty dates pull couples to the altar?", and lead with the multiplier.
- **[content] P2:** the 2026 year level is `future_year` (extrapolated). State how in the hero note ("assuming 2026 like 2025").
- **[content] P3:** the 7-9-13 outlier (3.136 weddings, about 7× the model) is the most interesting thing on the page and is left as "could not verify". Wedding tourism (foreign couples marrying in Denmark) is a well-known feature of these counts. Say "weddings registered in Denmark include many foreign couples" in Method.

### 1.15 last-petrol-car: *When will the last petrol car leave Danish roads?*
- **[content] P1: the answer doesn't answer the h1.** The h1 asks about the *last* petrol car. The hero answers "petrol cars under 25 years fall below 100.000 in 2044", and the answer card admits they "never [fall] below 10.000" and that old-timers stay. The honest answer is "Never, on these trends; the everyday fleet shrinks below 100.000 around 2044". Lead with that, or change the h1 to "When do petrol cars become rare?"
- **[content] P2:** "About 9 in 10 new cars are electric" is the last-3-months share (89 %); the year-to-date share is 83 %. Say which.
- **[content] P2:** the calibration nowcast for EVs (predicted = actual 764.531) is by construction, so don't present it as validation. The one-year backtest (0,6 % petrol) is the real check.
- **[content] P3:** the 🔌 emoji in the verdict is out of the deadpan house tone. The "Cars registered per year needed 177.000" KPI is unclear ("needed for what?"). There are 7 KPIs.

---

## 2. Homepage with 30 items

State: one long list (4.400px desktop, about 3 screens per category on mobile) in three groups with counts (12/9/9), filter chips, search, hover thumbnail, typewriter oneliner. Stress test is clean; search and chips work. **It is no longer scannable:** 30 serif h2-sized titles of similar weight, no hierarchy, and the newest/best work (coalition, julehjerter, lyset-vender) sits at positions 9–30. On mobile, nothing of the list is above the fold (`/tmp/qa/home-m-first.png`).

Concrete proposals, in priority order:
1. **[ui] P1: featured row.** Put 3–4 large cards with thumbnails (the webp thumbs already exist) directly under the hero: "Start here", e.g. lyset-vender (timely), white-christmas-odds, julehjerter, time-in-the-market. Rotate seasonally. In December the Christmas category should come first; it already does, but put a "This week" label on it.
2. **[ui] P2: compact list rows.** Drop the title size by about 30 %, put the oneliner on one line with ellipsis on desktop, and show the thumbnail on the left at 64px. That cuts the page to about 50 % of its height. Alternative: a 3-column card grid per category with the thumbnail, question and badge.
3. **[ui] P2: collapse categories after 6 items** with "Show all 12 Christmas questions" (counts are already in the header). Or turn the chips into real tabs that default to the seasonal category.
4. **[content] P2: "New" marker** on the 15 new items (or a `added` date in projects.json and a "New this month" chip).
5. **[content] P2:** the intro lede still lists the first 15 topics ("markets since 1871, mortgages, risalamande, snow, candy, songs, board games and Japanese archery"). Make it topic-agnostic, or list the categories: "Danish Christmas, money, and everything else: elections, births, weddings, cars."
6. **[content] P2:** fix the data badges (see §0), and give oneliners that merely repeat the title (fire-monte-carlo, danish-mortgage) real content.
7. **[ui] P3:** the mobile brand wraps onto two lines ("Infinite Data / Science"), and the filter chips wrap to two rows with search on a third. Use a short brand under 400px and a horizontally scrolling chip row.
8. **[content] P3:** "Everything else" now holds 3 Danish-society pages (cars, weddings, elections). Consider a fourth category, "Denmark in numbers" (coalition, wedding-dates, last-petrol-car, christmas-birthdays, salary-guess, christmas-trade-balance). That gives 4 balanced groups of 6–9 and an obvious home for future StatBank projects.

---

## 3. Ranking of the 15 new projects

| # | Project | Verdict |
|---|---|---|
| 1 | **lyset-vender** | Crisp question, timely, correct, delightful; nearly nothing to fix. Feature it. |
| 2 | **julehjerter** | Original, rigorous combinatorics, beautiful weaver. Fix the mirror/turn-over labelling and the hard-coded date. |
| 3 | **coalition-builder** | Most ambitious and best validated, but the neutrality framing and the "smallest swing" overclaim must be fixed before sharing (P1s). |
| 4 | **christmas-birthdays** | Clean real-data answer with a proper adjustment. Soften "rank 1". |
| 5 | **juleferie-optimizer** | Genuinely useful and correct. Remove the parity tile. |
| 6 | **julebonus-tax** | Correct 2026 rules, useful. Add the payslip caveat. |
| 7 | **nissevenner-hat** | Correct, but a textbook derangement result; overlaps in spirit with pakkeleg and risalamande. Trim the KPIs. |
| 8 | **wedding-dates** | Good model and honest CV, but the h1 is awkward and the claim is weak. |
| 9 | **christmas-trade-balance** | Fine, slightly cherry-picked basket. Minor fixes. |
| 10 | **black-friday-vs-christmas** | Decent; the days-in-month point may change the story. |
| 11 | **last-petrol-car** | Solid model, but the answer dodges the h1. |
| 12 | **flat-vs-stocks** | Good data, but the headline flips with realistic assumptions (P1). |
| 13 | **christmas-hot100** | US chart, data frozen in 2021, baseline is a rule artefact. Weakest fit for the site. |
| 14 | **salary-guess** | The game is thin; the gender side-quest is its own project; the oneliner overclaims. |
| 15 | **julerally** | The central statistic is mislabelled (P1). Fixable, and the fixed version is a nice "it's noise" story. |

**Cut / merge suggestions**
- **Merge julerally into time-in-the-market or stocks-vs-bonds** as a "seasonality" side quest, *or* keep it standalone only after replacing the luck test with a real permutation test.
- **christmas-hot100:** either cut it or reframe it as "How Billboard's rules hid Christmas songs for 35 years". That framing is actually the stronger story.
- **salary-guess:** keep the game, and move the gender-gap card to its own small page or drop it.
- **nissevenner-hat** and **pakkeleg-simulator** could share a "Christmas party maths" pairing on the homepage (no merge needed).

---

## 4. Top 12 issues (summary)

1. [content] P1 coalition-builder: neutrality. Only the red bloc gets the headline; H is left out of the "media" blue group; the blocs are coloured blue/orange the wrong way round.
2. [content] P1 coalition-builder: "smallest swing" is a pro-rata swing (102.061). Taking votes from Neither gives 71.151 via H dropping under 2 %.
3. [content] P1 julerally: the "luck test" is December's rank among 12 months (3/12), not a probability. A real shuffle test gives p ≈ 0,12, and best-of-12 hit rate ≥ 22/30 happens 85 % by chance. Lede mixes hit-rate and mean.
4. [content] P1 flat-vs-stocks: with dividends 2 % + net rent 3 % stocks win by 24 %. The answer card never shows the combined case.
5. [content] P1 christmas-hot100: the 1963–2011 baseline reflects Billboard excluding holiday songs, not taste. The page says it "could not verify".
6. [content] P1 last-petrol-car: h1 asks for the last car; the answer is "never below 10.000"; the hero answers a different question (2044, below 100k).
7. [content] P1 (12 pages): "the toy below shows the same number at its default settings" boilerplate in the ledes.
8. [bug] P2 flat-vs-stocks: the hero (−41 %) and the verdict ("stocks ahead by 71 %") use different ratios for the same state.
9. [content] P2 julehjerter: transpose = turning over, not mirror. The true mirror gives 11.365 designs and no self-mirror hearts. "It is 17 December" is hard-coded.
10. [content] P2 site-wide: footer "15 projects" on all 30 pages; public process notes ("in this environment", "from memory"); parity KPI tile in juleferie.
11. [bug] P2 salary-guess: gender gaps shown with opposite signs (−5,2 % vs 8,9 %); the oneliner promises an author score that doesn't exist.
12. [ui] P1 homepage: 30 equal-weight rows are no longer scannable. Add a featured row with thumbnails, compact rows, "New" markers, fix the badges (lyset-vender/julehjerter are not "simulated"), and update the outdated intro.
