# Julefrokost Plate Optimizer

**What:** a 0-1 integer program (portions of 25 curated julefrokost dishes, 0-3 each) that maximises a user-weighted "festivity score"
subject to a calorie budget, kroner budget, minimum protein, a cap on alcoholic drinks and tradition constraints (herring and risalamande are mandatory).

**Run:** `cd analysis && python3 build.py` (scipy HiGHS prints some solver noise on stderr, harmless). Writes `data/dishes.json`, `data/milp_grid.json` (300 exact optima), `data/pareto.json`.

**Data:** `analysis/dishes.py` holds the *curated approximations* (kcal, protein, fat, carbs, DKK per typical serving, plus a subjective tradition score).
These are my rounded estimates in the style of Frida (DTU Fodevareinstituttet's food composition database), not looked-up values.

**Dashboard solver:** `solver.js` is a greedy + local-search heuristic (no solver in the browser). On page load it re-solves the 300 MILP scenarios and reports the gap.
Offline check in Node: exact optimum in 291 of 300 scenarios, worst gap 0.33%.

**Findings:** at 2,200 kcal / 250 kr. / 40 g protein the optimum costs about 148 kr.: calories, not kroner, bind first. Cheap high-tradition sides (rodkal, rodbeder, rugbrod) beat roast duck on score per kcal.

## Real-data section: julefrokost price index (Statistics Denmark)
`analysis/prices.py` (also run by `build.py`) writes `data/prices.json`; `statbank.py` fetches from the open StatBank API and caches in `analysis/.cache/` (gitignored).
- **Table `PRIS01`** (ECOICOP v2 CPI by commodity group, monthly Dec 2000 to Nov 2026, 2025 = 100; variables `VAREGR`, `ENHED=100`, `Tid`); replaces `PRIS111`.
- Dish to CPI item: pork `011222`, poultry `011224` (proxy for duck), meat preparations `01125` (pate, frikadeller), cured meat `01123` (rullepolse), fish preparations `01133` (herring), smoked fish `01132`, seafood preparations `01136` (shrimp), eggs `01148`, cheese `01145`, butter `01152`, bread `01113`, potatoes `01175`, cabbage/salad `01171`, root veg `01174` (beetroot proxy), processed fruit `01169` (cherry sauce), beer `02130`, spirits `02110`, wine `02121` (also gloegg), soft drinks `01260` (alcohol-free beer proxy), risalamande = weighted mix of its ingredient items.
- Curated prices are read as 2025-level; the year selector scales them by index(year)/index(Dec 2025). Detailed items start Dec 2008 (earlier years back-cast with the parent group). The Pareto frontier and the 300-scenario MILP grid stay at base-year (2025) prices.

## Year-by-year re-solve (`analysis/yearly.py`, writes `data/yearly.json`)
For each December 2008 to Nov 2026 the dish prices are scaled by their CPI category index and the exact MILP is re-solved for three guest types (default 250 kr.; tight 110 kr.; thrifty weights 3/2/9).
Findings: the dish set barely moves (6 to 8 changes in 18 years); salmon, curry herring, frikadeller and the brunede/alcohol-free-beer pair are the dishes that enter and leave. On 110 kr. the optimum costs +0.5% in 2026 vs 2008 (CPI +38%) at about 7% less festivity.
