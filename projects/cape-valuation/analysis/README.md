# Is the market expensive? CAPE vs the next 10 years

**What:** Shiller's cyclically adjusted P/E (PE10, since 1881) against the annualized real total return over the following 1, 3, 5, 10 and 15 years.

**Run:** `python3 analysis/build.py` (downloads the CSV into `analysis/.cache/`, writes `data/cape.json`).

**Model:** OLS of forward annualized real return on ln(CAPE), per horizon, with R^2, Newey-West slope standard errors (overlapping windows) and a 95% prediction interval at the latest CAPE. The dashboard refits the same OLS live in JS for any horizon and start era.

**Findings:** R^2 rises from about 0.04 at 1 year to about 0.25 at 10 years and 0.37 at 15 years (see `build.py` output). High CAPE has historically meant low subsequent decade returns, but it is a poor market-timing signal on a 1-year view. Not investment advice.
