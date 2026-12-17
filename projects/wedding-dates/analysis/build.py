"""Wedding dates: build data/wedding.json from Statistics Denmark (StatBank table VIEDAG).

VIEDAG  marriages (incl. registered partnerships) by day of marriage x month x year, 2007-2025

Model: Poisson GLM (log link) on every calendar date 2007-2025,
  log E[n] = year level + month + weekday + month x Saturday + public holiday + "pretty date" flags
Pretty flags: dd = mm, dd = yy, mm = yy, ddmmyyyy palindrome. 7 Sep 2013 (3,136 weddings) is left out of the fit.
The page re-evaluates the model in JS from the coefficients written here.

Run:  python3 analysis/build.py
"""
import json, urllib.request
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from dateutil.easter import easter

HERE = Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data/"
OUTLIER = pd.Timestamp(2013, 9, 7)

def fetch():
    f = CACHE / "viedag.csv"
    if not f.exists():
        days = ",".join(f"D{i:02d}" for i in range(1, 32)); months = ",".join(f"{i:03d}" for i in range(1, 13))
        f.write_bytes(urllib.request.urlopen(f"{API}VIEDAG/CSV?lang=en&VDAG={days}&VIMDR={months}&Tid=*", timeout=120).read())
    return pd.read_csv(f, sep=";", encoding="utf-8-sig", dtype=str)

def holidays(y):
    """Danish public holidays that are not on a Sunday-like fixed rest day; Constitution Day (5 June) included."""
    e = pd.Timestamp(easter(y))
    s = {pd.Timestamp(y, 1, 1), pd.Timestamp(y, 6, 5), pd.Timestamp(y, 12, 24), pd.Timestamp(y, 12, 25),
         pd.Timestamp(y, 12, 26), pd.Timestamp(y, 12, 31)}
    for k in (-3, -2, 0, 1, 39, 49, 50): s.add(e + pd.Timedelta(days=k))   # Maundy Thu, Good Fri, Easter, Easter Mon, Ascension, Whit
    if y <= 2023: s.add(e + pd.Timedelta(days=26))                         # Store bededag, abolished 2024
    return s

def features(dates):
    f = pd.DataFrame({"date": pd.to_datetime(dates)})
    f["y"], f["m"], f["d"], f["wd"] = f.date.dt.year, f.date.dt.month, f.date.dt.day, f.date.dt.weekday
    yy = f.y % 100
    f["dm"] = (f.d == f.m).astype(int); f["dy"] = (f.d == yy).astype(int); f["my"] = (f.m == yy).astype(int)
    s = f.date.dt.strftime("%d%m%Y"); f["pal"] = (s == s.str[::-1]).astype(int)
    H = {y: holidays(y) for y in range(2007, 2031)}
    f["hol"] = [int(t in H[t.year]) for t in f.date]
    f["sat"] = (f.wd == 5).astype(int)
    return f

YEARS = list(range(2007, 2026))
def design(f, years=YEARS):
    cols = {f"Y{y}": (f.y == y).astype(float) for y in years}
    for m in range(2, 13): cols[f"M{m}"] = (f.m == m).astype(float)
    for w in range(1, 7): cols[f"W{w}"] = (f.wd == w).astype(float)
    for m in range(2, 13): cols[f"S{m}"] = ((f.m == m) & (f.sat == 1)).astype(float)
    for k in ("hol", "dm", "dy", "my", "pal"): cols[k] = f[k].astype(float)
    return pd.DataFrame(cols)

def fit(f, years=YEARS):
    X = design(f, years)
    return sm.GLM(f["n"], X, family=sm.families.Poisson()).fit(), X

# ---------- data ----------
d = fetch()
d["day"] = d.VDAG.str.rstrip(".").astype(int)
d["m"] = pd.to_datetime(d.VIMDR, format="%B").dt.month
d["y"] = d.TID.astype(int)
d["n"] = pd.to_numeric(d.INDHOLD, errors="coerce")                   # ".." = date does not exist
d["date"] = pd.to_datetime(dict(year=d.y, month=d.m, day=d.day), errors="coerce")
d = d.dropna(subset=["date", "n"])[["date", "n"]]
D = features(d.date).assign(n=d.n.values)
print(len(D), "dates,", int(D.n.sum()), "weddings 2007-2025")

# ---------- fit ----------
train = D[D.date != OUTLIER]
res, X = fit(train)
P = res.params
disp = float(res.pearson_chi2 / res.df_resid)
D["fit"] = np.exp(design(D).mul(P).sum(axis=1))
print("pearson dispersion", round(disp, 1))

# ---------- leave-one-year-out check (year level taken from the left-out year's true total) ----------
rows = []
for y in YEARS:
    tr = D[(D.y != y) & (D.date != OUTLIER)]
    r, _ = fit(tr, [v for v in YEARS if v != y])
    te = D[D.y == y].copy()
    Xt = design(te, [v for v in YEARS if v != y])
    p = np.exp(Xt.mul(r.params).sum(axis=1)); p *= te.n.sum() / p.sum()
    te["p"] = p; rows.append(te)
cv = pd.concat(rows)
cv["pretty"] = (cv[["dm", "dy", "my", "pal"]].sum(axis=1) > 0)
def band(sub):
    big = sub[sub.p >= 100]
    return {"n": int(len(big)), "medAPE": float(np.median(np.abs(big.n - big.p) / big.n)) if len(big) else None}
cvstat = {"all_days_corr": float(np.corrcoef(cv.n, cv.p)[0, 1]),
          "medAPE_pred_ge100": band(cv)["medAPE"], "n_pred_ge100": band(cv)["n"],
          "pretty_medAPE_pred_ge100": band(cv[cv.pretty])["medAPE"], "n_pretty_pred_ge100": band(cv[cv.pretty])["n"],
          "ordinary_medAPE_pred_ge100": band(cv[~cv.pretty])["medAPE"], "n_ordinary_pred_ge100": band(cv[~cv.pretty])["n"],
          "pretty_total_actual": int(cv[cv.pretty].n.sum()), "pretty_total_pred": float(cv[cv.pretty].p.sum())}
print(json.dumps(cvstat, indent=1))

# ---------- export ----------
flag = lambda k: float(P[k])
model = {
    "year": {str(y): float(P[f"Y{y}"]) for y in YEARS},
    "future_year": float(np.mean([P[f"Y{y}"] for y in (2023, 2024, 2025)])),
    "month": [0.0] + [float(P[f"M{m}"]) for m in range(2, 13)],
    "wd": [0.0] + [float(P[f"W{w}"]) for w in range(1, 7)],
    "satmonth": [0.0] + [float(P[f"S{m}"]) for m in range(2, 13)],
    "hol": flag("hol"), "dm": flag("dm"), "dy": flag("dy"), "my": flag("my"), "pal": flag("pal"),
    "dispersion": disp,
}
se = res.bse
model["se"] = {k: float(se[k]) for k in ("hol", "dm", "dy", "my", "pal")}
counts = {}
for y in YEARS:
    a = [-1] * 372
    for t, n in zip(D[D.y == y].date, D[D.y == y].n): a[(t.month - 1) * 31 + t.day - 1] = int(n)
    counts[str(y)] = a
# hand-set facts about outlier
top = D.sort_values("n", ascending=False).head(15)
json.dump({"counts": counts, "model": model, "cv": cvstat, "outlier": {"date": "2013-09-07", "n": 3136},
           "top": [{"date": t.strftime("%Y-%m-%d"), "n": int(n), "fit": round(float(f), 1)} for t, n, f in zip(top.date, top.n, top.fit)],
           "years": YEARS, "annual": {str(y): int(D[D.y == y].n.sum()) for y in YEARS}},
          open(OUT / "wedding.json", "w"), separators=(",", ":"))
for t in ("2026-06-26", "2025-06-27", "2027-07-07"):
    f = features([t]); print(t, round(float(np.exp(design(f.assign(y=2025)).mul(P).sum(axis=1)).iloc[0] * np.exp(model["future_year"] - P["Y2025"])), 1))
print("2013-09-07 fitted", round(float(D[D.date == OUTLIER].fit.iloc[0]), 1))
