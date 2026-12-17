# cape-valuation review

## Fixed
- "Implied real return" KPI was hard-wired to 10 years while the horizon select changed everything else; it now follows the chosen horizon and sample, label updated.
- Added a 95% prediction band around the OLS line in the scatter, so the "very wide uncertainty" claim is visible rather than only in text.
- Added a "Today 38.3" annotation on the CAPE time-series chart.
- No console errors; light and dark verified.

## Expansion ideas (wow per effort)
1. **TOP PICK: Out-of-sample backtest.** Expanding-window refit each month using only data known then; plot predicted vs realised 10y return and report out-of-sample R2 (likely far lower than in-sample 0.25). Honest and impressive. Data: Shiller series already loaded. Effort S-M.
2. **Valuation + interest rate model ("Fed model" / excess CAPE yield).** Add the long rate to the regression (data has it) and compare R2 and today's implied return; tests the "high CAPE is fine when rates are low" argument. Data: same CSV. Effort S.
3. **Quantile regression fan** (10/50/90th percentile of forward returns vs CAPE) instead of OLS plus symmetrical band; shows skew at high CAPE. Data: statsmodels on Shiller. Effort M.
4. **Strategy: valuation-tilted allocation** (stocks weight a function of CAPE percentile) vs fixed 60/40, with the stocks-vs-bonds series. Data: Shiller. Effort M.
5. **Danish CAPE proxy** from OMX C25 / Danish earnings: not reachable from allowed sources; only feasible with StatBank macro series as a context layer. Effort L, low confidence.
