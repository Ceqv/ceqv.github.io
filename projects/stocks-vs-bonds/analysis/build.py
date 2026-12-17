"""Stocks vs bonds through 150 years (real total returns).

Stocks: Shiller S&P 500 total return, monthly = (price + dividend/12) / previous price - 1.
Bonds : synthetic 10-year US government bond return built from the 10y Long Interest Rate (percent):
            r_t = y_{t-1}/12  -  D * (y_t - y_{t-1})          (yields as decimals)
        = one month of coupon income at last month's yield + price change from the yield move,
        with modified duration D = 7.5 (a 10y par bond has D of about 8.5 at 3% yields and about 6.5 at
        10%; 7.5 is a mid-range constant). Convexity, bid/ask and default risk are ignored.
Both are converted to real terms with CPI: r_real = (1 + r) / (1 + inflation) - 1.
Portfolios: 0,10,...,100 % stocks, rebalanced monthly (the dashboard also does yearly / never, in JS).
Sharpe "vs CPI": excess return over inflation, which is the real return itself:
        mean(monthly real return) * 12 / (std(monthly real return) * sqrt(12)).

Run:  python3 analysis/build.py  ->  data/returns.json, data/mixes.json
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
DURATION = 7.5


def load() -> pd.DataFrame:
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, CACHE)
    df = pd.read_csv(CACHE, parse_dates=["Date"]).rename(columns={"Consumer Price Index": "CPI", "Long Interest Rate": "LIR"})
    df["Dividend"] = df["Dividend"].ffill()  # latest months have no dividend estimate yet
    return df


def build_returns(df: pd.DataFrame) -> pd.DataFrame:
    y = df["LIR"] / 100
    infl = df["CPI"].pct_change()
    stock = (df["SP500"] + df["Dividend"] / 12) / df["SP500"].shift(1) - 1
    bond = y.shift(1) / 12 - DURATION * (y - y.shift(1))
    out = pd.DataFrame({"date": df["Date"], "stock": (1 + stock) / (1 + infl) - 1, "bond": (1 + bond) / (1 + infl) - 1})
    return out.dropna().reset_index(drop=True)


def metrics(r: np.ndarray) -> dict:
    idx = np.cumprod(1 + r)
    years = len(r) / 12
    cagr = idx[-1] ** (1 / years) - 1
    vol = r.std(ddof=1) * np.sqrt(12)
    dd = (idx / np.maximum.accumulate(np.r_[1.0, idx])[1:] - 1).min()
    sharpe = r.mean() * 12 / vol
    full = np.r_[1.0, idx]
    worst10 = ((full[120:] / full[:-120]) ** (1 / 10) - 1).min()
    return {"cagr": cagr, "vol": vol, "maxdd": dd, "sharpe": sharpe, "worst10": worst10}


def main():
    df = load()
    r = build_returns(df)
    s, b = r["stock"].to_numpy(), r["bond"].to_numpy()
    mixes = []
    for w in range(0, 101, 10):
        m = metrics(w / 100 * s + (1 - w / 100) * b)  # monthly rebalanced
        mixes.append({"stocks": w, **{k: round(float(v), 4) for k, v in m.items()}})
        print(w, mixes[-1])
    print("bond-return sanity: corr(stock, bond) =", round(float(np.corrcoef(s, b)[0, 1]), 3),
          "| pre-1950:", round(float(np.corrcoef(s[:948], b[:948])[0, 1]), 3), "| post-1990:", round(float(np.corrcoef(s[-420:], b[-420:])[0, 1]), 3))
    OUT.mkdir(exist_ok=True)
    (OUT / "returns.json").write_text(json.dumps({
        "start": r["date"].iloc[0].strftime("%Y-%m"), "duration": DURATION,
        "stock": [round(float(x), 5) for x in s], "bond": [round(float(x), 5) for x in b]}, separators=(",", ":")))
    (OUT / "mixes.json").write_text(json.dumps({"period": [r["date"].iloc[0].strftime("%Y-%m"), r["date"].iloc[-1].strftime("%Y-%m")], "rebalancing": "monthly", "mixes": mixes}, separators=(",", ":")))


if __name__ == "__main__":
    main()
