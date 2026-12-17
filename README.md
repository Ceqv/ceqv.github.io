# Infinite Data Science

15 interactive data science projects by Cédric, live at **https://ceqv.github.io**.

| # | Project | Theme | Data |
|---|---------|-------|------|
| 1 | [Time in the market vs timing the market](projects/time-in-the-market/) | Finance | real |
| 2 | [Is the market expensive? CAPE vs the next 10 years](projects/cape-valuation/) | Finance | real |
| 3 | [Stocks vs bonds through 150 years](projects/stocks-vs-bonds/) | Finance | real |
| 4 | [Will your money last? A retirement Monte Carlo](projects/fire-monte-carlo/) | Finance | real |
| 5 | [Fixed or adjustable? Danish mortgage simulator](projects/danish-mortgage/) | Finance | simulated |
| 6 | [Risalamande: Hunt the Almond](projects/risalamande-almond/) | Danish Christmas | mixed |
| 7 | [Pakkeleg Simulator](projects/pakkeleg-simulator/) | Danish Christmas | simulated |
| 8 | [Will it be a white Christmas in Denmark?](projects/white-christmas-odds/) | Danish Christmas | real |
| 9 | [Julefrokost Plate Optimizer](projects/julefrokost-optimizer/) | Danish Christmas | mixed |
| 10 | [Danish TV julekalendere through the decades](projects/julekalender-history/) | Danish Christmas | curated |
| 11 | [Design your own candy](projects/candy-power-ranking/) | Free choice | real |
| 12 | [Build a song, guess the genre](projects/spotify-genre/) | Free choice | real |
| 13 | [Board game recommender](projects/boardgame-recommender/) | Free choice | real |
| 14 | [Global temperature: trend, breakpoint & forecast](projects/global-temperature/) | Free choice | real |
| 15 | [Kyudo simulator: bias or spread?](projects/kyudo-simulator/) | Free choice | simulated |

## How it works
Each project in `projects/<slug>/` has a Python analysis (`analysis/build.py`) that downloads public data
(Shiller S&P 500, NASA/NOAA temperatures, DMI open data, Statistics Denmark, FiveThirtyEight, TidyTuesday),
fits the models and writes small JSON files to `data/`. The dashboard (`index.html`, Plotly) loads that JSON;
light simulations run in the browser. Shared styling lives in `assets/`.

```bash
pip install pandas numpy scipy statsmodels scikit-learn
python3 projects/cape-valuation/analysis/build.py   # rebuild one project's data
python3 scripts/build_index.py                       # rebuild the homepage index
python3 -m http.server 8000                          # browse at http://localhost:8000
```
