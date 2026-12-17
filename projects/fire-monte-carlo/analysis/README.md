# Retirement Monte Carlo: analysis

`python3 analysis/build.py` downloads the Shiller S&P 500 CSV (cached in `.cache/`) and writes:

- `data/returns.json` - annual real returns 1871-2025 for US stocks (price + dividends) and a 10y-bond proxy built from the 10y yield (par bond bought in January, sold a year later as a 9y bond at the new yield), deflated by CPI. Used by the dashboard's block bootstrap and for mean / sd / correlation in the "normal" method.
- `data/swr.json` - rolling-start safe-withdrawal study: every start year, 30-year retirement, 60/40 rebalanced annually, constant real withdrawal at the start of each year; success = wealth never reaches zero. Rates 2-7 % in 0.25 pp steps.

Findings: 4 % survived 96 % of the 126 rolling windows (failures: retirements starting 1965-69); at 5 % success drops to 75 %. Stocks: 6.9 % geometric real, 17 % sd; bond proxy 2.3 % real, 8.6 % sd.

Caveats: US data (not DKK), no taxes, overlapping windows are far from independent, the bond series is a model, not an index.
