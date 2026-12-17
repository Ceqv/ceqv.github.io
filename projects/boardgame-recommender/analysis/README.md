# Board game recommender

TidyTuesday 2022-01-25 BoardGameGeek `details.csv` + `ratings.csv` (21,631 games). `python3 analysis/build.py` downloads, models and writes `../data/games.json` (~0.7 MB).

- List-like string columns (mechanics, categories) parsed with `ast.literal_eval`.
- Keep games with >= 500 ratings, year 1950-2023, positive playtime: 4,598 games.
- Recommender: multi-hot mechanics + categories (tags in >= 10 games) with sublinear TF-IDF weighting, concatenated with scaled numeric features (log playtime, min age, average players, year; down-weighted), L2-normalised; cosine similarity; top-10 neighbours stored per game. Ratings are deliberately not part of the similarity.
- Rating model: ridge vs HistGradientBoosting on complexity/shape proxies (playtime, min age, players, year, number of mechanics/categories, common mechanic and category flags); 5-fold CV R2 (ridge 0.52, boosting 0.59); permutation importance on a held-out 25%. `users_rated` is excluded as it measures popularity, not design.

Findings: year published, number of mechanics and playtime are the strongest predictors; newer, longer, mechanically richer games rate higher (heavily selected: only games with 500+ ratings).

Blend of favourites (added): `build.py` also exports 48-dim TruncatedSVD unit vectors (ints x100) of the tag + numeric matrix and the indexed expansion/implementation links. The browser averages 2-3 picked vectors and ranks all other games by cosine similarity, hiding the picks and their related editions/spin-offs. Reports how much of the exact top-10 neighbourhood the 48-dim space keeps (about 43%).
