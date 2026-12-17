# Risalamande: Hunt the Almond

**What:** a probability model of the Danish Christmas Eve dessert game. One whole almond hides in a bowl of risalamande;
whoever's serving contains it wins the *mandelgave*. Guests serve in turn, with different portion sizes, optional seconds
and different scooping styles (random stir, lazy from the top, "dig deep" from the bottom while the almond sinks).

**Run:** `python3 analysis/build.py` (about 10 s) writes `data/validation.json` and `data/strategy_tables.json`.

**What the script does**
1. `simulate()` plays one game with an *explicit list of cells* (an independent implementation from the dashboard's JS, which only tracks the almond's rank).
2. `analytic_schedule()` gives exact probabilities for deterministic serving schedules (uniform almond with random scoops: P = spoons actually served / V; top/deep scoops with a sinking almond: mass of known cell blocks).
3. Five test cases compare exact vs 40,000-game Monte Carlo; the build asserts max abs difference < 1.2 percentage points (observed <= 0.4 pp).
4. Strategy tables (by seat, by serving size, by almond-sinking level) with 6,000 games per cell.

**Findings (defaults: 8 guests, 40-spoon bowl, 3 spoons, one round of seconds, half the guests scoop lazily)**
- Fair share is 12.5%. Doubling your first serving lifts you to about 18%; always going back for seconds, about 15%.
- "Dig deep" does nothing if the almond is uniformly placed (about 10.7%) but jumps to about 28% if the almond sinks (a = 2) and others scoop from the top.
- Seat position matters only when the bowl is tight: the last seats lose a little when the bowl runs dry.

## Real-data section: what a bowl costs (Statistics Denmark)
`analysis/prices.py` (also called by `build.py`) writes `data/prices.json`. Helper `statbank.py` calls the open StatBank API and caches responses in `analysis/.cache/` (gitignored).
- **Table `PRIS01`** "Consumer price index by commodity group, unit and time" (ECOICOP v2, monthly Dec 2000 to Nov 2026, 2025 = 100), variables `VAREGR` (commodity group), `ENHED=100` (index), `Tid`. Successor of `PRIS111` (ended Dec 2025).
- Basket = 250 g rice, 1 L whole milk, 5 dl cream, 100 g almonds, 50 g sugar, 1 vanilla pod, 1 jar cherry sauce; assumed 2025 prices (editable in the dashboard) x item index / item index Dec 2025.
- CPI items: rice `01111` (proxy: Cereals), milk `01141`, cream `01143` (Other milk and cream), almonds `01168`, sugar `01181`, vanilla `01194` (proxy: Spices), cherry sauce `01169` (proxy: processed fruit); overall `000000`.
- Detailed items start Dec 2008; earlier years are back-cast with the 4-digit parent group (`0111`, `0114`, `0116`, `0118`, `0119`).
- Finding: from Dec 2020 to Nov 2026 the basket rose about +27 % vs overall CPI +20 % (at the assumed weights).

## Animated bowl (browser only)
The page replays one explicit-cell game spoon by spoon (Play / Step / Reset) and keeps a running winner tally over many replays; no new data file, same rules as the in-browser engine.
