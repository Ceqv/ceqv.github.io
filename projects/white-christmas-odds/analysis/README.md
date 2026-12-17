# White Christmas odds (real DMI data)

`python3 analysis/build.py` writes `data/wc.json`. It downloads (and caches in `analysis/.cache/`, 0.2 s between calls) from DMI Open Data (no key):
snow depth `snow_depth_man` at ~08:00 on 24 Dec (1971-2025; nothing earlier), station metadata, and national daily `mean_temp` (from 1991).

- **Coverage** = share of Danish reporting stations (lon 8-15.3, lat 54.5-57.8) with >= 0.5 cm; negative codes dropped. Station count varies 10-80 over time.
- **Comparison:** the curated official list (1915 ... 2010) vs coverage >= 90 %: all four official years in 1971-2025 (1981, 1995, 2009, 2010) have 100 % coverage and no other year reaches 90 % (2012: 88 %, 2021: 81 %).
- **Model:** Beta-Binomial posteriors for P(coverage >= threshold) per era, geometric waiting time (in the browser, threshold slider); fractional-logit (binomial GLM) trend of coverage on year: OR 0.97 per decade, CI 0.68-1.37.
- **Findings:** 4 of 55 years (7.3 %); no detectable decline; 24 Dec national mean temperature +1.1 C/decade since 1991 (p = 0.09, 35 points).
