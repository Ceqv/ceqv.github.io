# fire-monte-carlo review

## Fixed
- The simulated line in the "4 % rule" chart now names its settings (years, stock share, method, fees). Before, the legend said "your settings" while the history line is always 30 y / 60/40, so the comparison looked wrong whenever sliders moved.
- Sub-line states that the two curves only match at 30 years and 60/40.
- The ruin-year histogram x-axis now spans exactly 0..years, so it no longer looks empty when the Years slider changes. Title shortened so the badge no longer wraps onto its own line.
- Checked light, dark and no console errors. Mobile is unverified: headless Chrome enforces a minimum window width, so the 420px shot was clipped.

## Expansion ideas (wow per effort)
1. **TOP PICK: Danish-investor realism: DKK + tax.** Replace US-only returns with DKK-based global returns and apply aktieindkomst / lagerbeskatning toggles, so "4 % rule" becomes "your 4 % rule". Data: Shiller via GitHub raw (have); DKK/USD from Nationalbank table DNVALD (StatBank API api.statbank.dk), tax as sliders. Effort M.
2. Guardrail / dynamic-spending strategies (Guyton-Klinger, "skip inflation after a down year") compared against constant spending on the same paths. Why: shows how flexibility lifts safe withdrawal rate more than asset mix. Data: simulation only. Effort S.
3. "Start year" explorer: click any historical start year and replay that retirement path against the fan (1966 vs 1982 vs 2000). Data: existing Shiller JSON. Effort S.
4. Accumulation phase for FIRE: savings rate slider, years to FI, joint probability of reaching target then surviving. Data: simulation. Effort M.
5. Danish public pension / ATP / folkepension as an income floor from age 67 (flat real income reduces required withdrawals). Data: StatBank ATP/pension tables or assumptions as sliders. Effort M.
