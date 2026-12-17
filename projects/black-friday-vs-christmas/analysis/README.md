# Has Black Friday stolen Christmas?

`python3 analysis/build.py` downloads Statistics Denmark table **DETA212A** (retail trade indices by shop type, monthly, not seasonally adjusted; value and volume), caches the CSV in `analysis/.cache/` and writes `data/bf.json`.

- Each month is divided by the mean of its calendar year (2015-2025, complete years only), so 1.00 = a normal month.
- The page computes the December minus November gap per shop type and fits a straight line through it (OLS) to estimate when November overtakes December.
- Findings: all retail 2015 Nov 1.02 / Dec 1.23, 2025 Nov 1.11 / Dec 1.15 (December still ahead by 4 points); electronics 2015 1.11 / 1.66, 2025 1.45 / 1.40 (November ahead since 2022); culture and leisure 1.12 / 1.62 to 1.15 / 1.29.
- Caveat: only 11 Christmases; November also contains pre-Christmas shopping, not only Black Friday.
