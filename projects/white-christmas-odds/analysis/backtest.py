"""Walk-forward backtest of the Beta-Binomial white-Christmas model (reference implementation of what the dashboard runs live).

For every year Y from 1990 to 2025, forecast P(coverage on 24 Dec >= threshold) using ONLY the observed years before Y,
then score the forecast against the outcome. Scores: Brier (mean squared error of the probability), log loss, and Brier
skill vs the naive base rate. Forecasts are also pooled over thresholds 10-100 % (step 5) to get enough events for a
reliability (calibration-style) check, because only 3 years since 1990 reach 90 %.

Models: posterior mean of Beta(a0 + w, b0 + n - w) with prior a0 = 1 + s*pbar, b0 = 1 + s*(1 - pbar), where pbar is the
base rate of ALL years before Y (leak-free) and s the prior strength in pseudo-years (s = 0: flat prior). The counts (w, n)
come from a window: all past years, last K years, or the years since a fixed era split (fallback: all past if < 5 years).
Baselines: naive base rate = raw past frequency (clipped to [0.02, 0.98]); stale climatology = frequency in 1971-1989
frozen forever; official-list climatology = 5 of the 71 years 1900-1970 on the curated official list (90 % threshold only).
Run: python3 analysis/backtest.py  ->  data/backtest.json
"""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
FIRST_FORECAST = 1990
THRS = [round(t, 2) for t in np.arange(0.10, 1.0001, 0.05)]
CLIP = (0.02, 0.98)


def load():
    d = json.loads((HERE.parent / "data" / "wc.json").read_text())
    return np.array(d["obs"]["years"]), np.array(d["obs"]["cov"])


def window_counts(years, ev, y, window, split):
    past = years < y
    if window == "all":
        m = past
    elif window.startswith("last"):
        k = int(window[4:]); m = past & (years >= y - k)
    elif window == "since":
        m = past & (years >= split)
        if m.sum() < 5:
            m = past
    return int(ev[m].sum()), int(m.sum())


def forecast(years, ev, y, window, s, split=1996):
    past = years < y
    pbar = ev[past].mean()
    a0, b0 = 1 + s * pbar, 1 + s * (1 - pbar)
    w, n = window_counts(years, ev, y, window, split)
    return (a0 + w) / (a0 + b0 + n)


def naive(years, ev, y):
    return float(np.clip(ev[years < y].mean(), *CLIP))


def stale(years, ev, y):
    return float(np.clip(ev[years < FIRST_FORECAST].mean(), *CLIP))


def scores(p, e):
    p, e = np.asarray(p, float), np.asarray(e, float)
    return float(np.mean((p - e) ** 2)), float(-np.mean(e * np.log(p) + (1 - e) * np.log(1 - p)))


def run(years, cov, fn, thr_list):
    """fn(years, ev, y) -> p. Returns forecasts and outcomes for every threshold and every forecast year."""
    P, E = [], []
    for t in thr_list:
        ev = (cov >= t - 1e-9).astype(int)
        for y in range(FIRST_FORECAST, int(years.max()) + 1):
            P.append(fn(years, ev, y)); E.append(int(ev[years == y][0]))
    return np.array(P), np.array(E)


MODELS = [(w, s) for w in ("all", "last10", "last20", "since") for s in (0, 10, 30)]


def main():
    years, cov = load()
    out = dict(first_forecast=FIRST_FORECAST, thresholds=THRS, split=1996, models=[])
    base = {}
    for name, fn in (("naive", naive), ("stale", stale)):
        for tag, tl in (("90", [0.9]), ("pooled", THRS)):
            base[(name, tag)] = scores(*run(years, cov, fn, tl))
    for w, s in MODELS:
        fn = lambda yr, ev, y, w=w, s=s: forecast(yr, ev, y, w, s)
        r = dict(window=w, s=s)
        for tag, tl in (("90", [0.9]), ("pooled", THRS)):
            b, ll = scores(*run(years, cov, fn, tl)); r[tag] = dict(brier=b, logloss=ll)
        out["models"].append(r)
    out["baselines"] = {n: {tag: dict(brier=base[(n, tag)][0], logloss=base[(n, tag)][1]) for tag in ("90", "pooled")} for n in ("naive", "stale")}
    official = 5 / 71   # 1915, 1923, 1938, 1956, 1969 in 1900-1970
    P, E = run(years, cov, lambda *_: official, [0.9])
    b, ll = scores(P, E); out["baselines"]["official_list"] = {"90": dict(brier=b, logloss=ll)}
    (HERE.parent / "data" / "backtest.json").write_text(json.dumps(out, separators=(",", ":")))
    print("baselines", json.dumps(out["baselines"], indent=1))
    for r in out["models"]:
        print(r["window"], r["s"], {k: round(v, 4) for k, v in r["90"].items()}, {k: round(v, 4) for k, v in r["pooled"].items()})


if __name__ == "__main__":
    main()
