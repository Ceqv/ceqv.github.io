# stocks-vs-bonds review

## Fixed
- Insight 3 was factually wrong ("rebalancing barely matters"): never rebalancing drifts to stocks (60% start: 6.7% CAGR at 12.7% vol vs 5.4% at 9.1%). Rewritten with verified numbers; monthly vs yearly really are near-identical.
- Insight 1 claimed the first 20-40% in stocks lowers risk; volatility is only lower for roughly the first 10-20%. Corrected, with Sharpe and drawdown optimum stated (40% / 40-50%).
- "Sharpe vs CPI" relabelled "Sharpe (real)" with a clear note; risk-return chart sub-line explains the "Never" effect.
- Growth chart log ticks now have thousands separators; stocks and bonds lines in growth and drawdown charts are de-emphasised so the chosen mix stands out.
- No console errors; light and dark verified.

## Expansion ideas (wow per effort)
1. **TOP PICK: Real Danish bond leg.** Replace the modelled US bond with Danish government/mortgage-bond yields and Danish CPI, so the portfolio is a Danish investor's. Data: api.statbank.dk (DNRNURI/MPK yields, PRIS CPI). Effort M.
2. **Efficient-frontier with a third asset** (cash/T-bill plus gold) using GitHub datasets for gold and rates; add a risk-parity toggle. Data: datasets/gold-prices on GitHub raw. Effort M.
3. **Retirement withdrawal test:** 4% rule success rate per stock weight over all historical start dates (shared logic with fire-monte-carlo). Data: existing series. Effort S.
4. **Duration slider** (3-15 years) for the bond model, showing the 1940-81 bond bear market sensitivity. Data: existing yields. Effort S.
5. **Stock-bond correlation regimes** chart (rolling 5y correlation, positive in inflationary eras). Data: existing series. Effort S.
