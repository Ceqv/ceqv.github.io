# Infinite Data Science

Interactive data science projects by Cédric, live at **https://ceqv.github.io**.

| # | Project | Theme | Data |
|---|---------|-------|------|
| 1 | [Can you cheat your way to the almond?](projects/risalamande-almond/) | Danish Christmas | mixed |
| 2 | [If every roll is fair, why does someone go home empty-handed?](projects/pakkeleg-simulator/) | Danish Christmas | simulated |
| 3 | [What are the odds of a white Christmas in Denmark this year?](projects/white-christmas-odds/) | Danish Christmas | real |
| 4 | [What should you put on your plate to get the most julefrokost for your calories?](projects/julefrokost-optimizer/) | Danish Christmas | curated |
| 5 | [Which julekalender should you watch next?](projects/julekalender-history/) | Danish Christmas | curated |
| 6 | [Has Black Friday stolen Christmas?](projects/black-friday-vs-christmas/) | Danish Christmas | real |
| 7 | [Is Christmas Eve the worst day to be born in Denmark?](projects/christmas-birthdays/) | Danish Christmas | real |
| 8 | [Is Denmark a net exporter of Christmas?](projects/christmas-trade-balance/) | Danish Christmas | real |
| 9 | [When do Danish afternoons actually start getting lighter?](projects/lyset-vender/) | Danish Christmas | computed |
| 10 | [What are the odds someone draws their own name from the nissevenner hat?](projects/nissevenner-hat/) | Danish Christmas | computed |
| 11 | [How few vacation days buy you the longest juleferie?](projects/juleferie-optimizer/) | Danish Christmas | computed |
| 12 | [Can you braid any picture into a julehjerte?](projects/julehjerter/) | Danish Christmas | computed |
| 13 | [How Billboard's rules hid Christmas songs from the charts, then unleashed them](projects/christmas-hot100/) | Danish Christmas | real |
| 14 | [Why do Danes eat sushi on New Year's Eve?](projects/nytaars-sushi/) | Danish Christmas | mixed |
| 15 | [How long do you have to hold US stocks before losing money becomes unlikely?](projects/time-in-the-market/) | Finance | real |
| 16 | [Does today's expensive market predict poor returns for the next decade?](projects/cape-valuation/) | Finance | real |
| 17 | [What mix of stocks and bonds gave the best ride since 1871?](projects/stocks-vs-bonds/) | Finance | real |
| 18 | [How much can you spend each year without running out of money?](projects/fire-monte-carlo/) | Finance | mixed |
| 19 | [Would an F-kort have beaten a fixed-rate loan, and when did it not?](projects/danish-mortgage/) | Finance | mixed |
| 20 | [Would a Copenhagen flat have beaten Danish stocks?](projects/flat-vs-stocks/) | Finance | real |
| 21 | [Does the Danish stock market leave a present under the tree?](projects/julerally/) | Finance | real |
| 22 | [How much of your Christmas bonus do you keep, and does your kommune matter?](projects/julebonus-tax/) | Finance | real |
| 23 | [Can you guess what Danes earn?](projects/salary-guess/) | Finance | real |
| 24 | [What makes a Halloween candy win, and can you design a better one?](projects/candy-power-ranking/) | Free choice | real |
| 25 | [Can a model tell a song's genre from 11 audio numbers?](projects/spotify-genre/) | Free choice | real |
| 26 | [Tell me two games you love: what should you play next?](projects/boardgame-recommender/) | Free choice | real |
| 27 | [When did warming take off, and when do we cross 1.5 °C?](projects/global-temperature/) | Free choice | real |
| 28 | [When an archer misses, is it bad aim or an inconsistent release?](projects/kyudo-simulator/) | Free choice | simulated |
| 29 | [When will the last petrol car leave Danish roads?](projects/last-petrol-car/) | Free choice | mixed |
| 30 | [How many Danes married on 26-06-26?](projects/wedding-dates/) | Free choice | real |
| 31 | [How many voters would have to switch to give a group of parties a majority?](projects/coalition-builder/) | Free choice | real |
| 32 | [What should I cook tonight, and what will it cost?](projects/recipe-roulette/) | Free choice | mixed |
| 33 | [What can we celebrate today?](projects/holidays-today/) | Free choice | mixed |
| 34 | [What are the odds a nuke lands on your part of Denmark?](projects/nuke-risk-map/) | Free choice | mixed |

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

### Likes, views and sorting
The homepage sorts by **Most popular** (default), **Newest** or **By theme**. Visitors can like a project from the
homepage or from the project page; each project page also counts one view per browser session. Counts live on
[Abacus](https://abacus.jasoncameron.dev) (free, no signup; namespace `ceqv-github-io`, keys `like-<slug>` and
`view-<slug>`). The `ratings` GitHub Action (`.github/workflows/ratings.yml`) reads them hourly with
`scripts/collect_ratings.py` and publishes one `ratings.json` to the `ratings-data` branch, which the homepage
loads. Popularity is likes plus views ÷ 20; ties fall back to the curated order. Likes and views are only
sent from the live site, never from `localhost`. "Newest" uses the `added` date that `build_index.py` writes
into each `meta.json` the first time it sees the project.
