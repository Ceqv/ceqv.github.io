# Wedding dates

Do pretty dates (07-07-07, 12-12-12, 26-06-26) pull in more weddings, and how many on any given day?

- Source: Statistics Denmark StatBank table `VIEDAG` (marriages by day, month, year; 2007-2025). Cached in `.cache/`.
- Model: Poisson GLM on 6,940 calendar dates (year, month, weekday, month x Saturday, public holiday, four pretty-date flags). 7 Sep 2013 is excluded from the fit.
- Run: `python3 analysis/build.py` writes `data/wedding.json` (daily counts, coefficients, leave-one-year-out accuracy).

Findings: busiest days are nearly all pretty dates; fitted multipliers about x1.9 (dd=mm), x1.8 (dd=yy), x1.3 (mm=yy), x5 (palindrome); the model forecasts about 181 weddings on Friday 26-06-2026.
