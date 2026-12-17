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

Danish leg (data/dk.json, Statistics Denmark api.statbank.dk):
    Bond  : MPK3 type 5500701004 "10-years central government bond (redemption yield)", monthly, 1987M01-.
            Same duration model as the US bond (D = 7.5), then deflated with Danish CPI.
    CPI   : PRIS113 (monthly consumer price index, 1980M01-2025M12, 2015=100) spliced with PRIS01 for
            2026M01- (same base, rescaled at the join).
    Stocks: still the S&P 500 in USD (no DKK conversion, no hedging); deflated with Danish CPI. This is
            a "Danish-CPI view of a USD stock index", not a Danish investor's FX-exposed return.
    Window: only the months where all series exist (1987-02 onwards); the US arrays are cut to the same months.

Run:  python3 analysis/build.py  ->  data/returns.json, data/mixes.json, data/dk.json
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


def statbank(table: str, variables: list) -> pd.DataFrame:
    """POST to api.statbank.dk, cached in analysis/.cache/. Returns a DataFrame(TID, value)."""
    key = table + "_" + "_".join(v["values"][0] for v in variables if v["code"] != "Tid")
    f = CACHE.parent / f"statbank_{key}.csv"
    if not f.exists():
        req = urllib.request.Request("https://api.statbank.dk/v1/data", method="POST", headers={"Content-Type": "application/json"},
                                     data=json.dumps({"table": table, "format": "CSV", "variables": variables}).encode())
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(urllib.request.urlopen(req).read())
    d = pd.read_csv(f, sep=";", encoding="utf-8-sig", decimal=",", na_values=[".."])
    d["date"] = pd.PeriodIndex(d["TID"].str.replace("M", "-"), freq="M").to_timestamp()
    return d.dropna(subset=["INDHOLD"]).set_index("date")["INDHOLD"]


def build_danish(df: pd.DataFrame, r_us: pd.DataFrame) -> dict:
    ten = statbank("MPK3", [{"code": "TYPE", "values": ["5500701004"]}, {"code": "Tid", "values": ["*"]}]) / 100
    cpi_a = statbank("PRIS113", [{"code": "TYPE", "values": ["INDEKS"]}, {"code": "Tid", "values": ["*"]}])
    cpi_b = statbank("PRIS01", [{"code": "VAREGR", "values": ["000000"]}, {"code": "ENHED", "values": ["100"]}, {"code": "Tid", "values": ["*"]}])
    join = cpi_a.index[-1]
    cpi = pd.concat([cpi_a, cpi_b[cpi_b.index > join] * cpi_a[join] / cpi_b[join]])
    print(f"DK CPI splice at {join:%Y-%m}: PRIS113={cpi_a[join]} vs PRIS01={cpi_b[join]} (ratio {cpi_b[join] / cpi_a[join]:.3f})")
    infl = cpi.pct_change()
    bond = ten.shift(1) / 12 - DURATION * (ten - ten.shift(1))
    us = df.set_index("Date")
    stock_nom = (us["SP500"] + us["Dividend"] / 12) / us["SP500"].shift(1) - 1
    bond_us_real = r_us.set_index("date")["bond"]
    stock_us_real = r_us.set_index("date")["stock"]
    out = pd.DataFrame({
        "stock_us": stock_us_real, "bond_us": bond_us_real,
        "stock_dk": (1 + stock_nom) / (1 + infl) - 1, "bond_dk": (1 + bond) / (1 + infl) - 1,
        "yield_dk": ten, "yield_us": us["LIR"] / 100}).dropna()
    # require a gap-free monthly index
    assert (out.index.to_series().diff().dropna().dt.days <= 31).all(), "gap in overlapping months"
    return out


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
    dk = build_danish(df, r)
    for nm in ("us", "dk"):
        m = metrics(0.6 * dk[f"stock_{nm}"].to_numpy() + 0.4 * dk[f"bond_{nm}"].to_numpy())
        mb = metrics(dk[f"bond_{nm}"].to_numpy())
        print(f"overlap {dk.index[0]:%Y-%m}..{dk.index[-1]:%Y-%m} [{nm}] 60/40:", {k: round(float(v), 4) for k, v in m.items()}, "| bonds:", {k: round(float(v), 4) for k, v in mb.items()})
    print("corr DK vs US bond real:", round(float(dk["bond_dk"].corr(dk["bond_us"])), 3))
    OUT.mkdir(exist_ok=True)
    (OUT / "dk.json").write_text(json.dumps({
        "start": dk.index[0].strftime("%Y-%m"), "end": dk.index[-1].strftime("%Y-%m"), "duration": DURATION,
        **{k: [round(float(x), 5) for x in dk[k]] for k in ("stock_us", "bond_us", "stock_dk", "bond_dk")},
        "yield_dk": [round(float(x), 4) for x in dk["yield_dk"]], "yield_us": [round(float(x), 4) for x in dk["yield_us"]]}, separators=(",", ":")))
    (OUT / "returns.json").write_text(json.dumps({
        "start": r["date"].iloc[0].strftime("%Y-%m"), "duration": DURATION,
        "stock": [round(float(x), 5) for x in s], "bond": [round(float(x), 5) for x in b]}, separators=(",", ":")))
    (OUT / "mixes.json").write_text(json.dumps({"period": [r["date"].iloc[0].strftime("%Y-%m"), r["date"].iloc[-1].strftime("%Y-%m")], "rebalancing": "monthly", "mixes": mixes}, separators=(",", ":")))


if __name__ == "__main__":
    main()
