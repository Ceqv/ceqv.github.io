# Danish mortgage simulator: analysis

Clean reference implementation of a simplified realkredit engine.

- `mortgage.py` - annuity maths, fixed vs adjustable (F-kort/F3/F5) schedules, optional interest-only (afdragsfri), bidragssats, Vasicek short-rate Monte Carlo, bond buy-back price and kursgevinst. Conventions are in the module docstring.
- `test_mortgage.py` - `cd analysis && python3 -m pytest -q` (10 tests: known annuity value, amortisation to zero, IO phase, flat adjustable == fixed, price/kursgevinst, Vasicek moments).
- `build.py` - exports `data/default_scenario.json`; the dashboard re-implements the same logic in JavaScript and shows a parity check against these numbers.

All rates are assumptions the user sets; nothing here is a market quote. No taxes (rentefradrag), no loan fees (kurtage, stiftelsesprovision), no refinancing-auction spread, nominal DKK.

## Real-history backtest (added)

- `history.py` - pulls Statistics Denmark StatBank tables DNRNURI (household rates on new mortgage loans by fixation period, from 2003; split by fixation only from Oct 2013), DNRENTM (CIBOR, 30-y mortgage-bond yield) and MPK3 (unit-bond yield, Nationalbank CD rate); caches in `.cache/`. Builds a monthly F-kort-like (<= 1 y) and long-fixed (> 10 y) all-in rate series 2003-2026. Before Oct 2013 the series are spliced proxies (CIBOR 12m + admin rate - 0.32 pp; 30-y bond yield + admin rate), flagged in the data and shaded on the charts.
- Backtest: for every start month, a 30-year annuity loan, fixed at the start-month long rate vs repriced every 12 months at the then-current short rate; cost = interest + administration to the horizon (reuses `mortgage.schedule`). Writes `data/real_history.json`; the dashboard recomputes it in JS and checks parity.
- Vasicek calibration: exact-transition MLE (AR(1)) of the 3-month rate, 1988-2026 and 1988-2013, with a 400-sample parametric bootstrap for 90 % intervals.
- Findings: F-kort-like beat the fixed loan in 89 % of 5-year windows and 100 % of 10-year windows (median saving about DKK 116k per million over 5 years); the losing starts are 2021-22. Fitted (1988-2026) kappa 0.14, theta 2.2 %, sigma 1.7 pp vs assumed 0.25 / 3.5 % / 1.2 pp.
- Tests: `test_history.py` (flat rates give zero difference, parameter recovery).
