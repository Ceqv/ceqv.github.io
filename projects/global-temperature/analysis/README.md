# Global temperature

`python3 analysis/build.py` downloads `monthly.csv` from `datasets/global-temp` (NASA GISTEMP and NOAA GCAG) into `.cache/` and writes `data/temp.json`.

What it does, per source:
- **STL** (period 12, robust) on monthly anomalies -> trend / seasonal / remainder.
- **Annual means** from complete calendar years only (a partial current year is dropped).
- **Linear vs piecewise trend** (continuous hinge at 1970) by OLS; slopes have Newey-West (HAC) 95 % CIs because annual anomalies are autocorrelated. A grid search for the best hinge year is reported for context (about 1974-75).
- **ARIMA(p,1,q) with drift**, order chosen by AIC (p,q <= 2); 80 % / 95 % forecast intervals to 2100. Linear and piecewise use OLS prediction intervals.

Findings: warming since 1970 is about 0.20 C/decade (95 % CI roughly 0.18-0.22) in both sources versus about 0.03 C/decade before; the piecewise model fits better than a single line, and the three models disagree widely on when 1.5 C is reached, which is itself the point.
Denmark vs global: `build.py` also pulls the DMI national annual mean (opendataapi.dmi.dk, countryValue/mean_temp; only 1992-onward is available through the API, not the 1874 series), compares anomalies on a common 1992-2020 baseline, and reports OLS slopes (HAC CIs), the ratio and a block-bootstrap interval. Result: Denmark +0.44 C/decade (0.28-0.59) vs global +0.25 (0.22-0.29), ratio 1.7 (bootstrap 1.1-2.6).
Baseline changes are a constant shift applied in the browser (slopes unchanged).
