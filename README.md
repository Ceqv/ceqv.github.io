# Infinite Data Science

Interactive data science projects by Cédric, live at **https://ceqv.github.io**.

| # | Project | Theme | Data |
|---|---------|-------|------|
| 1 | [Can you cheat your way to the almond?](projects/risalamande-almond/) | Danish Christmas | mixed |
| 2 | [If every roll is fair, why does someone go home empty-handed?](projects/pakkeleg-simulator/) | Danish Christmas | simulated |
| 3 | [What are the odds of a white Christmas in Denmark this year?](projects/white-christmas-odds/) | Danish Christmas | real |
| 4 | [What should you put on your plate to get the most julefrokost for your calories?](projects/julefrokost-optimizer/) | Danish Christmas | mixed |
| 5 | [Which julekalender should you watch next?](projects/julekalender-history/) | Danish Christmas | curated |
| 6 | [Has Black Friday stolen Christmas?](projects/black-friday-vs-christmas/) | Danish Christmas | real |
| 7 | [Is Christmas Eve the worst day to be born in Denmark?](projects/christmas-birthdays/) | Danish Christmas | real |
| 8 | [Is Denmark a net exporter of Christmas?](projects/christmas-trade-balance/) | Danish Christmas | real |
| 9 | [When do Danish afternoons actually start getting lighter?](projects/lyset-vender/) | Danish Christmas | simulated |
| 10 | [What are the odds someone draws their own name from the nissevenner hat?](projects/nissevenner-hat/) | Danish Christmas | simulated |
| 11 | [How few vacation days buy you the longest juleferie?](projects/juleferie-optimizer/) | Danish Christmas | curated |
| 12 | [How long do you have to hold US stocks before losing money becomes unlikely?](projects/time-in-the-market/) | Finance | real |
| 13 | [Does today's expensive market predict poor returns for the next decade?](projects/cape-valuation/) | Finance | real |
| 14 | [What mix of stocks and bonds gave the best ride since 1871?](projects/stocks-vs-bonds/) | Finance | real |
| 15 | [How much can you spend each year without running out of money?](projects/fire-monte-carlo/) | Finance | mixed |
| 16 | [Would an F-kort have beaten a fixed-rate loan, and when did it not?](projects/danish-mortgage/) | Finance | mixed |
| 17 | [Would a Copenhagen flat have beaten Danish stocks?](projects/flat-vs-stocks/) | Finance | real |
| 18 | [Does the Danish stock market leave a present under the tree?](projects/julerally/) | Finance | real |
| 19 | [What makes a Halloween candy win, and can you design a better one?](projects/candy-power-ranking/) | Free choice | real |
| 20 | [Can a model tell a song's genre from 11 audio numbers?](projects/spotify-genre/) | Free choice | real |
| 21 | [Tell me two games you love: what should you play next?](projects/boardgame-recommender/) | Free choice | real |
| 22 | [When did warming take off, and when do we cross 1.5 °C?](projects/global-temperature/) | Free choice | real |
| 23 | [When an archer misses, is it because they aim wrong or because they're inconsistent?](projects/kyudo-simulator/) | Free choice | simulated |
| 24 | [When will the last petrol car leave Danish roads?](projects/last-petrol-car/) | Free choice | mixed |
| 25 | [Did Danes stampede to the altar on 26-06-26?](projects/wedding-dates/) | Free choice | real |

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
