# Why do Danes eat sushi on New Year's Eve?

**What:** the history of Danish New Year food (cod, kransekage, champagne) and why sushi took over, with the angle
"sushi as luxury food", tested on Statistics Denmark data.

**Run:** `python3 analysis/build.py` (needs `pandas`, `numpy`, `requests`; downloads from api.statbank.dk and caches
in `analysis/.cache/`) → `data/nytaar.json`.

**Data:** NAHC023 (household consumption 1966–2023), FU15 (household budget survey 2015–2025 by income bracket),
PRIS01 (monthly consumer prices from 2000).

**Findings**
- Fish fell from 1.07% to 0.58% of household consumption 1966–2023, while restaurants and take-away rose from 4.1% to
  5.3%. Danes now spend about 9 kroner eating out per kroner of fish, up from about 4.
- Engel-curve elasticity w.r.t. total consumption, pooled 2015–2025 with year fixed effects: restaurants and
  take-away 1.13 (luxury), food at home 0.91 (necessity), hotels 1.8, package holidays 1.9.
- Take-away prices have risen roughly in line with the CPI; fresh fish has risen faster since 2015.
- No official statistic exists for sushi eaten on 31 December, so the page explains the habit through the spending
  around it. The curated timeline lists its sources in the page's Method section.
