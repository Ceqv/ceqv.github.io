"""Christmas birthdays: build data/cb.json from Statistics Denmark (StatBank).

FODDAG  live births by day of birth, month and year (2007-2025)
BEV3A   monthly live births 1901-2026 (series B02)

Run:  python3 analysis/build.py
"""
import io, json, urllib.request, calendar
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
from dateutil.easter import easter

HERE = Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data/"

def fetch(name, url):
    f = CACHE / name
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    return pd.read_csv(f, sep=";", encoding="utf-8-sig", dtype=str)

# ---------- FODDAG ----------
days = ",".join(f"D{i:02d}" for i in range(1, 32)); months = ",".join(f"{i:03d}" for i in range(1, 13))
d = fetch("foddag.csv", f"{API}FODDAG/CSV?lang=en&FDAG={days}&FMAANED={months}&Tid=*")
d["day"] = d.FDAG.str.rstrip(".").astype(int)
d["m"] = pd.to_datetime(d.FMAANED, format="%B").dt.month
d["y"] = d.TID.astype(int)
d["n"] = pd.to_numeric(d.INDHOLD, errors="coerce")           # ".." = date does not exist
d["date"] = pd.to_datetime(dict(year=d.y, month=d.m, day=d.day), errors="coerce")
d = d.dropna(subset=["date", "n"]).copy()                    # drops 31 Apr, 29 Feb in non-leap years, ...
d["wd"] = d.date.dt.weekday

def holidays(y):
    e = pd.Timestamp(easter(y))
    s = {pd.Timestamp(y, 1, 1), pd.Timestamp(y, 5, 1), pd.Timestamp(y, 6, 5), pd.Timestamp(y, 12, 24),
         pd.Timestamp(y, 12, 25), pd.Timestamp(y, 12, 26), pd.Timestamp(y, 12, 31)}
    for k in (-3, -2, 0, 1, 39, 49, 50):                     # Maundy Thu, Good Fri, Easter, Easter Mon, Ascension, Whit
        s.add(e + pd.Timedelta(days=k))
    if y <= 2023: s.add(e + pd.Timedelta(days=26))           # Store bededag, abolished 2024
    return s
H = {y: holidays(y) for y in range(2007, 2026)}
d["hol"] = [t in H[t.year] for t in d.date]

# Weekday + year-month expectation, fitted on ordinary days only (holidays and bridge-like dates excluded)
d["ym"] = d.y.astype(str) + "-" + d.m.astype(str)
fit = smf.glm("n ~ C(ym) + C(wd)", d[~d.hol], family=sm.families.Poisson()).fit()
d["exp"] = fit.predict(d)
wd_fac = np.exp(np.r_[0, fit.params.filter(like="wd").values])
avg = d.n.mean()                                             # births on an average date-year

cal = d.groupby(["m", "day"]).agg(n=("n", "sum"), k=("n", "size"), e=("exp", "sum")).reset_index()
cal["mean"] = cal.n / cal.k
cal["raw"] = cal["mean"] / avg
cal["adj"] = cal.n / cal.e
cal["rank_raw"] = cal.raw.rank(method="min").astype(int)
cal["rank_adj"] = cal.adj.rank(method="min").astype(int)
cal = cal.sort_values(["m", "day"]).reset_index(drop=True)

years = list(range(2007, 2026))
def per_year(m, day):
    s = d[(d.m == m) & (d.day == day)].set_index("y")
    return [None if y not in s.index else int(s.n[y]) for y in years], [None if y not in s.index else round(float(s.exp[y]), 1) for y in years]
rows = []
for r in cal.itertuples():
    ny, ex = per_year(r.m, r.day)
    rows.append(dict(m=int(r.m), d=int(r.day), n=int(r.n), k=int(r.k), mean=round(r.mean, 2), raw=round(r.raw, 4), adj=round(r.adj, 4),
                     rr=int(r.rank_raw), ra=int(r.rank_adj), ny=ny, ex=ex))

# weekday means on ordinary days
wk = d[~d.hol].groupby("wd").n.mean()

# ---------- BEV3A ----------
b = fetch("bev3a.csv", f"{API}BEV3A/CSV?lang=en&BEV%C3%86GELSEV=B02&Tid=*")
b["y"] = b.TID.str[:4].astype(int); b["m"] = b.TID.str[-2:].astype(int); b["n"] = b.INDHOLD.astype(float)
b["dim"] = [calendar.monthrange(y, m)[1] for y, m in zip(b.y, b.m)]
b["rate"] = b.n / b.dim
eras = {"1901-1930": (1901, 1930), "1950-1979": (1950, 1979), "1995-2025": (1995, 2025)}
mon = {}
for k, (a, z) in eras.items():
    e = b[(b.y >= a) & (b.y <= z)]
    g = e.groupby("m").rate.mean()
    mon[k] = [round(float(x), 4) for x in g / e.rate.mean()]       # 1.00 = average day in that era

out = dict(years=years, avg=round(float(avg), 3), total=int(d.n.sum()), wd_fac=[round(float(x), 4) for x in wd_fac],
           wd_mean=[round(float(x), 2) for x in wk], days=rows, month_eras=mon,
           births_range=[int(b.y.min()), int(b.TID.iloc[-1][:4])], bev_last=b.TID.iloc[-1])
(OUT / "cb.json").write_text(json.dumps(out, separators=(",", ":")))
print("avg", avg, "total", out["total"], "bytes", (OUT / "cb.json").stat().st_size)
print(cal.sort_values("raw").head(6)[["m", "day", "raw", "adj"]])
print(mon)
