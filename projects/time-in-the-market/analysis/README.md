# Time in the market vs timing the market

**What:** Total-return index (dividends reinvested) of the S&P 500 since 1871 from Shiller's monthly data, in nominal and CPI-adjusted terms; rolling N-year annualised returns for every start month; drawdowns and recovery times.

**Run:** `python3 analysis/build.py` (downloads the CSV into `analysis/.cache/`, writes `data/series.json` and `data/reference.json`).

**Method:** monthly total return = (price + dividend/12) / previous price. Real series = nominal index / CPI. The dashboard recomputes all window statistics in JS from the monthly series; `reference.json` holds the full-sample numbers (also a cross-check) and the worst real drawdowns.

**Findings:** see the printed output of `build.py` and the dashboard lede. Loss probability falls from roughly a quarter of 1-year windows to zero for 20-year windows (real terms).

## Miss the N best/worst months (added)
Computed live in the browser from `data/series.json` for the selected window and terms: rank monthly returns, set the N best (or worst, or both) to 0%, recompute CAGR. Full sample, real: holding returns 7.1% a year; missing the 20 best months of ~1,850 gives 5.3% (-1.8 pp), missing the 20 worst gives 9.3%, missing both 7.5%. Hindsight ranking, so an upper bound on the cost of mistiming.
