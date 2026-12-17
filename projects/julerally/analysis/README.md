# Julerally (real data, StatBank MPK13)

`python3 analysis/build.py` downloads the monthly OMXC all-share **price** index (end-Dec 1995 = 100, no dividends) from Statistics Denmark's StatBank API (cached in `analysis/.cache/`) and writes `data/omxc.json`: 30 full years (1996-2025) of monthly log returns, per-month mean, 95 % t-interval, hit rate with Wilson interval and Welch t-test of each month against the other eleven.

- Index values are published as integers, so the early monthly returns carry rounding error of about 0.5 index points (about 0.5 % in 1996, negligible later).
- The permutation test (exact enumeration of all C(12,k) month sets of the same size) runs in the browser.
- Finding: December rose in 22 of 30 years (best hit rate of the 12 months) and averaged +1.7 % (log) vs +0.6 % for the other months; Welch t = 1.42, p = 0.16; two other months had a higher mean.
