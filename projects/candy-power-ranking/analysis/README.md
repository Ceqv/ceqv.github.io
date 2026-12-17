# Candy power ranking

FiveThirtyEight's candy tournament: 85 candies, 9 binary traits plus sugar and price percentiles, and `winpercent` (share of matchups won).

Run: `python3 analysis/build.py` (downloads the CSV into `.cache/`, writes `../data/candy.json`).

What it does
- OLS on `winpercent` with HC3 heteroskedasticity-robust standard errors (statsmodels). Coefficients, 95% CIs and the robust covariance matrix are exported so the browser can compute a prediction and its CI live.
- Random forest (500 trees) with sklearn `permutation_importance` and `partial_dependence`.
- 5x repeated 5-fold CV R2 for both models, plus out-of-fold per-candy predictions.
- PCA (2 components) and k-means (k=3) on standardised features for the candy map.

Findings: chocolate is worth about +20 points (CI 11 to 28), fruity about +9, hard candy about -6. The OLS in-sample R2 is 0.54 but cross-validated R2 is only about 0.25; the random forest reaches about 0.34. With 85 candies most single-trait coefficients other than chocolate are not distinguishable from zero.

Invention search (added): `build.py` enumerates all 2^9 trait combinations x 5 sugar x 5 price levels (12,800 designs), predicts win% with the OLS (robust SE) and the forest (tree spread), and computes novelty = Euclidean distance to the nearest real candy. The browser ranks by predicted win% minus a user-set penalty x distance, draws the Pareto frontier and the top 5 inventions, and can load one into the designer.
