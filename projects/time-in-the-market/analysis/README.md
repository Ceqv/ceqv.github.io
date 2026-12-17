# Time in the market vs timing the market

**What:** Total-return index (dividends reinvested) of the S&P 500 since 1871 from Shiller's monthly data, in nominal and CPI-adjusted terms; rolling N-year annualised returns for every start month; drawdowns and recovery times.

**Run:** `python3 analysis/build.py` (downloads the CSV into `analysis/.cache/`, writes `data/series.json` and `data/reference.json`).

**Method:** monthly total return = (price + dividend/12) / previous price. Real series = nominal index / CPI. The dashboard recomputes all window statistics in JS from the monthly series; `reference.json` holds the full-sample numbers (also a cross-check) and the worst real drawdowns.

**Findings:** see the printed output of `build.py` and the dashboard lede. Loss probability falls from roughly a quarter of 1-year windows to zero for 20-year windows (real terms).
