# danish-mortgage review

## Fixed
- Payment chart y-axis no longer starts at 0 (it wasted ~40 % of the plot and flattened the fixed vs F-kort gap); axis title says so. X-range fixed to 0..30.
- Otherwise the page was clean: takeaway titles, tables, dark mode and no console errors. Mobile unverified (headless min width).

## Expansion ideas (wow per effort)
1. **TOP PICK: Real-history backtest from StatBank.** Table DNRNURI ("New domestic mortgage loans from mortgage banks") has actual household rates 2003 onward by fixation period (up to 1 y, 1-5 y, 5-10 y, over 10 y) plus administration rate and APRC. Backtest: "if you had taken F-kort vs a 30-year fixed in month X, what did you pay by year N", with a start-month slider across 2003-2026, including the 2022 shock. Replaces the pure Vasicek assumptions with a real comparison. Data: api.statbank.dk DNRNURI (verified reachable, updated 2026-11). Effort M.
2. Calibrate Vasicek (kappa, theta, sigma) to real history by MLE and show fitted vs assumed parameters. Data: StatBank DNRENTM (Nationalbank discount rate from 1987, CIBOR 3M 1988-2013) and MPK3 (3-month interbank DKK and mortgage bond yields from 1985, updated Dec 2026). Effort M.
3. Real mortgage-bond yield history chart (30-year annuity bond yields 1987-2012 in DNRENTM, CRO30Y) as context behind the fixed-rate slider. Effort S.
4. Refinancing / kursgevinst decision tool: at what rate drop is conversion worth it, including fees. Data: simulation. Effort S.
5. Fixed vs variable share of Danish household mortgage stock over time (DNRUDDK, fixed/variable, from 2022). Effort S.
