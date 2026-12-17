# Spotify genre classifier

TidyTuesday 2020-01-21 `spotify_songs.csv` (32,833 rows). Run `python3 analysis/build.py` to download, model and write `../data/spotify.json`.

- Deduplicate by `track_id` (a track on several playlists appears once, with its first genre label): 28,356 songs.
- Stratified 75/25 split. Multinomial logistic regression (standardised features) vs `HistGradientBoostingClassifier`.
- Metrics: accuracy, macro F1, confusion matrix; permutation importance on the test set; per-genre mean z-scores.
- The logistic coefficients, intercepts and scaler are exported so the browser can classify a hand-built song live.
- `key` is omitted from the models (a pitch class, not a magnitude).

Findings: gradient boosting reaches ~56% accuracy (macro F1 0.55) vs ~47% for logistic regression and 19% for always guessing the biggest class. Genre is only partly encoded in audio features: pop is the most confused label.

Nearest-song finder (added): `build.py` also exports a random sample of 8,000 songs (title, artist, genre, subgenre, year) with features standardized by the logistic scaler plus a 2-component PCA. The page returns the 5 nearest songs (Euclidean, standardized space) to the slider settings and highlights them on the PCA map.
