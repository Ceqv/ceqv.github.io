"""Build historical real returns (US stocks + 10y bond proxy) and the rolling safe-withdrawal-rate study.

Source: Shiller S&P 500 data (datasets/s-and-p-500 on GitHub). Run: python3 analysis/build.py
Outputs: data/returns.json, data/swr.json, data/returns_dkk.json (DKK real returns via StatBank USD/DKK + Danish CPI)
"""
import json, io, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
HERE = Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)


def load():
    f = CACHE / "sp500.csv"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(URL).read())
    df = pd.read_csv(f, parse_dates=["Date"])
    return df.rename(columns={"Consumer Price Index": "CPI", "Long Interest Rate": "Y"})


def bond_return(y0, y1, n=10):
    """One-year total return of a par 10y bond bought at yield y0 (decimal) and sold at y1 as a 9y bond."""
    c = y0
    m = n - 1
    price = c * (1 - (1 + y1) ** -m) / y1 + (1 + y1) ** -m if y1 > 0 else 1 + c * m
    return c + price - 1


def annual_returns(df):
    df = df.set_index("Date")
    jan = df[df.index.month == 1].copy()
    rows = []
    for d in jan.index[:-1]:
        nxt = d + pd.DateOffset(years=1)
        if nxt not in jan.index:
            continue
        a, b = jan.loc[d], jan.loc[nxt]
        # dividends: sum of the 12 monthly annualised dividend rates / 12 (Shiller dividends are annual rates, interpolated monthly)
        yr = df.loc[d:nxt - pd.DateOffset(days=1)]
        div = yr["Dividend"].sum() / 12
        if yr["Dividend"].isna().any():
            continue  # latest year(s) lack dividend data: drop rather than guess
        nom_stock = (b.SP500 + div) / a.SP500 - 1
        infl = b.CPI / a.CPI - 1
        nom_bond = bond_return(a.Y / 100, b.Y / 100)
        rows.append(dict(year=d.year, stock=(1 + nom_stock) / (1 + infl) - 1,
                         bond=(1 + nom_bond) / (1 + infl) - 1, inflation=infl, yield10=a.Y))
    return pd.DataFrame(rows)


def swr_study(r, years=30, stock_share=0.6, rates=np.arange(0.02, 0.0701, 0.0025)):
    """Rolling-start historical test: withdraw rate*initial wealth (real, constant) at start of each year,
    rebalance annually to 60/40. Success = wealth never hits zero in `years`."""
    port = stock_share * r.stock.values + (1 - stock_share) * r.bond.values
    starts = range(0, len(port) - years + 1)
    out, worst = [], {}
    for w in rates:
        ok = []
        for s in starts:
            W = 1.0
            alive = True
            for t in range(years):
                W = (W - w) * (1 + port[s + t])
                if W <= 0:
                    alive = False; break
            ok.append(alive)
        out.append(dict(rate=round(float(w), 4), success=float(np.mean(ok)), n=len(ok)))
    # worst start year for 4%
    res = []
    for s in starts:
        W = 1.0
        for t in range(years):
            W = (W - 0.04) * (1 + port[s + t])
        res.append((int(r.year.iloc[s]), W))
    res.sort(key=lambda x: x[1])
    return out, [dict(start=a, end_wealth=b) for a, b in res[:5]]


STATBANK = "https://api.statbank.dk/v1/data"


def statbank(name, variables):
    """POST a StatBank query (CSV), cached in .cache/."""
    f = CACHE / f"{name}.csv"
    if not f.exists():
        body = json.dumps({"table": name.split("_")[0], "format": "CSV", "lang": "en", "variables": variables}).encode()
        req = urllib.request.Request(STATBANK, body, {"Content-Type": "application/json"})
        f.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    d = pd.read_csv(f, sep=";")
    d["v"] = pd.to_numeric(d["INDHOLD"], errors="coerce")
    return d


def dkk_returns(r):
    """Convert the US real returns to a Danish investor's DKK real returns (unhedged USD assets).

    USD/DKK: StatBank DNVALM (monthly average, DKK per 100 USD), January of each year, same Jan-to-Jan windows.
    Danish CPI: StatBank PRIS8 (annual average index). The Jan-to-Jan inflation is approximated from annual averages:
    CPI_Jan(t) ~ sqrt(avg(t-1) * avg(t)), i.e. a half-year interpolation. Nominal USD return = (1+real)(1+US CPI) - 1.
    """
    fx = statbank("DNVALM_usd", [{"code": "VALUTA", "values": ["USD"]}, {"code": "KURTYP", "values": ["KBH"]},
                                  {"code": "OPGOER", "values": ["A"]}, {"code": "Tid", "values": ["*"]}])
    fx = fx[fx.TID.str.endswith("M01") & fx.v.notna()].assign(year=lambda d: d.TID.str[:4].astype(int)).set_index("year").v / 100  # DKK per USD
    cp = statbank("PRIS8_cpi", [{"code": "TYPE", "values": ["INDEKS"]}, {"code": "Tid", "values": ["*"]}])
    cpi = cp.assign(year=cp.TID.astype(int)).set_index("year").v
    rows = []
    for _, x in r.iterrows():
        y = int(x.year)
        if y not in fx.index or y + 1 not in fx.index or y - 1 not in cpi.index or y + 1 not in cpi.index:
            continue
        jan = lambda t: np.sqrt(cpi[t - 1] * cpi[t])
        infl_dk = jan(y + 1) / jan(y) - 1
        fxr = fx[y + 1] / fx[y]
        out = dict(year=y, infl_dk=infl_dk, stock_us=float(x.stock), bond_us=float(x.bond), infl_us=float(x.inflation), usd_dkk=float(fx[y]), usd_chg=fxr - 1)
        for k in ("stock", "bond"):
            nom_usd = (1 + x[k]) * (1 + x.inflation) - 1
            out[k] = (1 + nom_usd) * fxr / (1 + infl_dk) - 1
        rows.append(out)
    return pd.DataFrame(rows)


def main():
    r = annual_returns(load())
    d = dkk_returns(r)
    dstats = {c: dict(mean=d[c].mean(), geo=float(np.exp(np.log1p(d[c]).mean()) - 1), sd=d[c].std()) for c in ("stock", "bond", "infl_dk")}
    dstats["corr_stock_bond"] = float(d.stock.corr(d.bond))
    dstats["first_year"], dstats["last_year"], dstats["n"] = int(d.year.min()), int(d.year.max()), len(d)
    us_same = r[r.year.isin(d.year)]
    dstats["us_same_years"] = {c: dict(geo=float(np.exp(np.log1p(us_same[c]).mean()) - 1), sd=us_same[c].std()) for c in ("stock", "bond")}
    dr = d.round(5)
    cd, wd = swr_study(d.assign(year=d.year), 30)
    json.dump(dict(stats=dstats, year=dr.year.tolist(), stock=dr.stock.tolist(), bond=dr.bond.tolist(), infl=dr.infl_dk.tolist(),
                   usd_dkk=dr.usd_dkk.tolist(), stock_us=dr.stock_us.tolist(), bond_us=dr.bond_us.tolist(), infl_us=dr.infl_us.tolist(), curve30=cd, n_windows=cd[0]["n"]), open(OUT / "returns_dkk.json", "w"))
    print("DKK", json.dumps(dstats, indent=1))
    r_round = r.round(5)
    stats = {}
    for c in ["stock", "bond", "inflation"]:
        stats[c] = dict(mean=r[c].mean(), geo=float(np.exp(np.log1p(r[c]).mean()) - 1), sd=r[c].std(), min=r[c].min(), max=r[c].max())
    stats["corr_stock_bond"] = float(r.stock.corr(r.bond))
    stats["first_year"], stats["last_year"], stats["n"] = int(r.year.min()), int(r.year.max()), len(r)
    json.dump(dict(stats=stats, year=r_round.year.tolist(), stock=r_round.stock.tolist(), bond=r_round.bond.tolist(), infl=r_round.inflation.tolist()),
              open(OUT / "returns.json", "w"))
    curve, worst = swr_study(r)
    # also by 30y 100% stocks and 40/60 for context
    ctx = {f"{int(s*100)}": swr_study(r, 30, s)[0] for s in (0.4, 0.8)}
    json.dump(dict(years=30, stock_share=0.6, curve=curve, worst_starts_4pct=worst, other_shares=ctx,
                   n_windows=curve[0]["n"]), open(OUT / "swr.json", "w"))
    print(json.dumps(stats, indent=1)); print(curve); print(worst)


if __name__ == "__main__":
    main()
