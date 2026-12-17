# flat-vs-stocks

Would a Copenhagen flat have beaten Danish stocks? Real (CPI-deflated) wealth multiples for property (Statistics Denmark EJ56, 17 areas, 3 property types) against the OMXC price index (MPK13), with an optional interest-only realkredit loan, rent saved and stock dividends as assumptions.

Run: `python3 analysis/build.py` (downloads from api.statbank.dk, caches in `analysis/.cache/`, writes `data/flat.json` and `data/reference.json`).

Findings (1996Q1 to 2026Q2, price only, real): Copenhagen flat 7.3x, OMXC 6.8x, so the flat leads by about 7 %. Houses in other provinces lag heavily.
