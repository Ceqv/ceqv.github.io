"""Time in the market vs timing the market.

Builds a compact monthly series (nominal total-return index + CPI) from the Shiller S&P 500
dataset and pre-computes full-sample reference statistics (loss probability by holding period,
worst drawdown episodes with recovery times). The dashboard recomputes everything for the
user-selected window in JS from data/series.json, so sliders are instant.

Run:  python3 analysis/build.py
"""
import json
import pathlib
import urllib.request

import numpy as np
import pandas as pd

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache" / "sp500.csv"
OUT = HERE.parent / "data"


def load() -> pd.DataFrame:
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, CACHE)
    df = pd.read_csv(CACHE, parse_dates=["Date"]).rename(columns={"Consumer Price Index": "CPI"})
    # The last months have no dividend estimate yet: carry the latest annualised dividend forward.
    df["Dividend"] = df["Dividend"].ffill()
    return df


def total_return_index(df: pd.DataFrame) -> pd.Series:
    """Nominal total return: price change plus one month of the annualised dividend, reinvested."""
    p, d = df["SP500"], df["Dividend"]
    monthly = (p + d / 12) / p.shift(1)
    monthly.iloc[0] = 1.0
    return monthly.cumprod()


def rolling_annualised(idx: np.ndarray, years: int) -> np.ndarray:
    n = 12 * years
    return (idx[n:] / idx[:-n]) ** (1 / years) - 1


def drawdown_episodes(dates, idx, min_depth=0.2):
    peak = np.maximum.accumulate(idx)
    dd = idx / peak - 1
    eps, i, n = [], 0, len(idx)
    while i < n:
        if dd[i] < 0:
            start = i - 1  # last all-time-high before the slump
            j = i
            while j < n and dd[j] < 0:
                j += 1
            trough = start + int(np.argmin(dd[start:j]))
            if dd[trough] <= -min_depth:
                eps.append({
                    "peak": dates[start].strftime("%Y-%m"), "trough": dates[trough].strftime("%Y-%m"),
                    "recovered": dates[j].strftime("%Y-%m") if j < n else None,
                    "depth": round(float(dd[trough]), 4),
                    "months_to_trough": int(trough - start),
                    "months_to_recover": int(j - start) if j < n else None,
                })
            i = j
        else:
            i += 1
    return eps


def main():
    df = load()
    tr = total_return_index(df).to_numpy()
    cpi = df["CPI"].to_numpy()
    real = tr / cpi * cpi[0]
    dates = df["Date"]

    ref = {"loss_prob": {"real": [], "nominal": []}, "median": {"real": [], "nominal": []}}
    for N in range(1, 31):
        for key, arr in (("real", real), ("nominal", tr)):
            r = rolling_annualised(arr, N)
            ref["loss_prob"][key].append(round(float((r < 0).mean()), 4))
            ref["median"][key].append(round(float(np.median(r)), 4))
    eps = sorted(drawdown_episodes(dates, real), key=lambda e: e["depth"])
    years = (len(real) - 1) / 12
    summary = {
        "real_cagr": round(float((real[-1] / real[0]) ** (1 / years) - 1), 4),
        "nominal_cagr": round(float((tr[-1] / tr[0]) ** (1 / years) - 1), 4),
        "worst_real_drawdown": min(e["depth"] for e in eps),
        "first": dates.iloc[0].strftime("%Y-%m"), "last": dates.iloc[-1].strftime("%Y-%m"),
    }
    sig = lambda x: float(f"{x:.6g}")
    OUT.mkdir(exist_ok=True)
    (OUT / "series.json").write_text(json.dumps({
        "start": summary["first"], "tr": [sig(x) for x in tr], "cpi": [sig(x) for x in cpi]}, separators=(",", ":")))
    (OUT / "reference.json").write_text(json.dumps(
        {"summary": summary, "reference": ref, "worst_drawdowns_real": eps[:8]}, separators=(",", ":")))
    print(summary)
    print("loss prob real N=1,5,10,20:", [ref["loss_prob"]["real"][n - 1] for n in (1, 5, 10, 20)])
    for e in eps[:6]:
        print(e)


if __name__ == "__main__":
    main()
