# Infinite Data Science

Interactive data science projects by Cédric, live at **https://ceqv.github.io**.

| # | Project | Theme | Data |
|---|---------|-------|------|
| 1 | [Can you cheat your way to the almond?](projects/risalamande-almond/) | Danish Christmas | mixed |
| 2 | [If every roll is fair, why does someone go home empty-handed?](projects/pakkeleg-simulator/) | Danish Christmas | simulated |
| 3 | [What are the odds of a white Christmas in Denmark this year?](projects/white-christmas-odds/) | Danish Christmas | real |
| 4 | [What should you put on your plate to get the most julefrokost for your calories?](projects/julefrokost-optimizer/) | Danish Christmas | mixed |
| 5 | [Which julekalender should you watch next?](projects/julekalender-history/) | Danish Christmas | curated |
| 6 | [How long do you have to hold US stocks before losing money becomes unlikely?](projects/time-in-the-market/) | Finance | real |
| 7 | [Does today's expensive market predict poor returns for the next decade?](projects/cape-valuation/) | Finance | real |
| 8 | [What mix of stocks and bonds gave the best ride since 1871?](projects/stocks-vs-bonds/) | Finance | real |
| 9 | [How much can you spend each year without running out of money?](projects/fire-monte-carlo/) | Finance | mixed |
| 10 | [Would an F-kort have beaten a fixed-rate loan, and when did it not?](projects/danish-mortgage/) | Finance | mixed |
| 11 | [What makes a Halloween candy win, and can you design a better one?](projects/candy-power-ranking/) | Free choice | real |
| 12 | [Can a model tell a song's genre from 11 audio numbers?](projects/spotify-genre/) | Free choice | real |
| 13 | [Tell me two games you love: what should you play next?](projects/boardgame-recommender/) | Free choice | real |
| 14 | [When did warming take off, and when do we cross 1.5 °C?](projects/global-temperature/) | Free choice | real |
| 15 | [When an archer misses, is it because they aim wrong or because they're inconsistent?](projects/kyudo-simulator/) | Free choice | simulated |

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
