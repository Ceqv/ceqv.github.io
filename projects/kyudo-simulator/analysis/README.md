# Kyudo simulator: analysis

`python3 analysis/build.py` writes `data/rice_grid.json` (hit probability over bias x sigma) and `data/estimator_demo.json`.

Model: shots ~ N((bx, by), sigma^2 I) in cm; the kasumi-mato has diameter 36 cm (radius 18 cm) at 28 m, and any arrow inside is a hit (tekichu). The distance from the centre is Rice(nu = |bias|, sigma), so P(hit) = `scipy.stats.rice.cdf(18, b=nu/sigma, scale=sigma)`; the script asserts this against a 400k-shot Monte Carlo.

Estimator: sample mean for bias, SSE/(2(n-1)) for sigma^2, with t intervals for bias and chi-square(2(n-1)) interval for sigma, parametric-bootstrap CI for the hit probability. Coverage check over 3,000 simulated sessions of 40 shots: 95 % CIs cover the truth 94.7-95.0 % of the time.

Finding: with sigma = 8 cm and 5 cm bias, halving the spread lifts the hit rate from 88 % to 99.9 %, halving the bias only to 91 %. Bias matters more only when the archer is already tight (small sigma) and well off-centre.

All data is simulated; no real shooting data.
