"""White Christmas odds in Denmark from REAL DMI observations (plus the curated official list as a comparison).
Run: python3 analysis/build.py   ->  data/wc.json

Data (DMI Open Data, no API key): https://opendataapi.dmi.dk/v2
  * metObs observation, parameterId=snow_depth_man  (manual snow depth, cm, ~07:00 UTC = 08:00 local) on 24 Dec, 1971-2025
  * metObs station metadata (coordinates when an observation has none)
  * climateData countryValue, parameterId=mean_temp, timeResolution=day  (national daily mean temperature)
Every response is cached in analysis/.cache/ and calls are spaced ~0.2 s apart.

Definition used: a station is "snow covered" if its morning snow depth >= 0.5 cm; coverage = share of
reporting Danish stations that are snow covered. Official "white Christmas" = >= 90 % of the country covered.
Curated official list (lex.dk, vejrogradar.dk): 1915, 1923, 1938, 1956, 1969, 1981, 1995, 2009, 2010.
"""
import json, pathlib, time, urllib.request, urllib.parse
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = ROOT.parent / "data" / "wc.json"
API = "https://opendataapi.dmi.dk/v2"
WHITE = [1915, 1923, 1938, 1956, 1969, 1981, 1995, 2009, 2010]
FIRST, LAST = 1900, 2025
THR_DEPTH = 0.5
LON, LAT = (8.0, 15.3), (54.5, 57.8)      # Denmark incl. Bornholm; excludes Greenland / Faroe

def get(path, **params):
    """Cached GET returning parsed JSON."""
    qs = urllib.parse.urlencode(params, safe=":/,")
    key = (path.strip("/").replace("/", "_") + "__" + qs.replace("/", "_").replace(":", "")).replace("&", "_")[:180] + ".json"
    f = CACHE / key
    if f.exists():
        return json.loads(f.read_text())
    time.sleep(0.2)
    req = urllib.request.Request(f"{API}/{path}?{qs}", headers={"User-Agent": "portfolio-white-christmas/1.0"})
    for attempt in range(3):
        try:
            txt = urllib.request.urlopen(req, timeout=60).read().decode(); break
        except Exception as e:
            if attempt == 2: raise
            time.sleep(2)
    f.write_text(txt)
    return json.loads(txt)

# ---- station metadata (fallback coordinates) -------------------------------------------------------
st = get("metObs/collections/station/items", limit=10000)["features"]
coords = {}
for f in st:
    g = f.get("geometry"); p = f["properties"]
    if g and p.get("country") == "DNK":
        coords.setdefault(p["stationId"], tuple(g["coordinates"][:2]))
print("station metadata:", len(st), "features,", len(coords), "Danish ids with coordinates")

def in_dk(lon, lat): return LON[0] <= lon <= LON[1] and LAT[0] <= lat <= LAT[1]

# ---- snow depth on the morning of 24 Dec, every year available ---------------------------------------
rows = []
for y in range(1960, LAST + 1):
    d = get("metObs/collections/observation/items", parameterId="snow_depth_man",
            datetime=f"{y}-12-24T00:00:00Z/{y}-12-24T23:59:59Z", limit=10000)
    for f in d["features"]:
        p = f["properties"]; g = f.get("geometry")
        xy = tuple(g["coordinates"][:2]) if g else coords.get(p["stationId"])
        rows.append(dict(year=y, sid=p["stationId"], depth=p["value"], hour=p["observed"][11:16], lon=xy[0] if xy else np.nan, lat=xy[1] if xy else np.nan))
df = pd.DataFrame(rows)
print("raw observations:", len(df), "years", df.year.min(), "-", df.year.max())
n_raw = len(df)
df = df[df.lon.notna() & df.depth.notna()]
df = df[[in_dk(a, b) for a, b in zip(df.lon, df.lat)]]
n_neg = int((df.depth < 0).sum())
df = df[df.depth >= 0]                                     # negative codes (e.g. -1) are not depths: dropped
df = df.sort_values(["year", "sid", "hour"]).drop_duplicates(["year", "sid"])
print(f"kept {len(df)} of {n_raw} (no coordinates / outside Denmark / {n_neg} negative codes dropped)")
df["snow"] = df.depth >= THR_DEPTH
ys = df.groupby("year").agg(n=("sid", "size"), snow=("snow", "sum"), mean_depth=("depth", "mean"), max_depth=("depth", "max"))
ys["cov"] = ys.snow / ys.n
YEARS = ys.index.tolist(); print("years with data:", YEARS[0], "-", YEARS[-1], "count", len(YEARS))
print(ys.round(2).to_string())

# ---- national mean temperature on 24 Dec (local day) -------------------------------------------------
temp = {}
for y in range(1960, LAST + 1):
    d = get("climateData/collections/countryValue/items", parameterId="mean_temp", timeResolution="day",
            datetime=f"{y}-12-22T00:00:00Z/{y}-12-26T00:00:00Z")
    for f in d["features"]:
        if f["properties"]["from"].startswith(f"{y}-12-24"): temp[y] = f["properties"]["value"]
print("temperature years:", min(temp), "-", max(temp), len(temp))
tt = pd.Series(temp)
tfit = stats.linregress(tt.index, tt.values)
print("temp trend %.3f C/decade (p=%.2f, n=%d)" % (tfit.slope * 10, tfit.pvalue, len(tt)))

# ---- comparison with the curated official list --------------------------------------------------------
ys["official"] = ys.index.isin(WHITE)
ys["ge90"] = ys["cov"] >= 0.9
agree = ys[ys.official == ys.ge90]
print("official years inside observed window:", [y for y in WHITE if y in ys.index])
print(ys[ys.official | ys.ge90][["n", "snow", "cov", "official", "ge90"]])
cmp = {thr: [int((ys["cov"] >= thr).sum()), [int(y) for y in ys.index[ys["cov"] >= thr]]] for thr in (0.5, 0.75, 0.9, 1.0)}
print("years with coverage >= thr:", cmp)

# ---- fractional logit: coverage ~ year (binomial GLM, station counts as trials) -------------------------
X = sm.add_constant(ys.index.values - 1971.0)
glm = sm.GLM(np.c_[ys.snow, ys.n - ys.snow], X, family=sm.families.Binomial()).fit(cov_type="HC0")
b = glm.params; se = glm.bse
yg = np.arange(YEARS[0], LAST + 1); Xg = sm.add_constant(yg - 1971.0); eta = Xg @ b
sd = np.sqrt(np.einsum("ij,jk,ik->i", Xg, glm.cov_params(), Xg)); sig = lambda z: 1 / (1 + np.exp(-z))
trend = dict(slope=float(b[1]), se=float(se[1]), p=float(glm.pvalues[1]), odds_ratio_per_decade=float(np.exp(10 * b[1])),
             or_ci=[float(np.exp(10 * (b[1] - 1.96 * se[1]))), float(np.exp(10 * (b[1] + 1.96 * se[1])))],
             x=yg.tolist(), fit=sig(eta).round(4).tolist(), lo=sig(eta - 1.96 * sd).round(4).tolist(), hi=sig(eta + 1.96 * sd).round(4).tolist())
print("fractional-logit trend: OR/decade %.2f CI %s p=%.2f" % (trend["odds_ratio_per_decade"], np.round(trend["or_ci"], 2), trend["p"]))

# ---- station map payload ---------------------------------------------------------------------------------
sid = sorted(df.sid.unique()); sidx = {s: i for i, s in enumerate(sid)}
pos = df.drop_duplicates("sid").set_index("sid")
stations = dict(lon=[round(float(pos.loc[s, "lon"]), 3) for s in sid], lat=[round(float(pos.loc[s, "lat"]), 3) for s in sid])
byyear = {int(y): dict(i=[sidx[s] for s in g.sid], d=[round(float(v), 1) for v in g.depth]) for y, g in df.groupby("year")}

out = dict(first=FIRST, last=LAST, white=WHITE, curated_years=list(range(FIRST, LAST + 1)),
           obs=dict(years=[int(y) for y in YEARS], n=ys.n.astype(int).tolist(), snow=ys.snow.astype(int).tolist(),
                    cov=ys["cov"].round(4).tolist(), mean_depth=ys.mean_depth.round(2).tolist(), max_depth=ys.max_depth.round(1).tolist()),
           stations=stations, byyear=byyear,
           temp=dict(years=[int(y) for y in tt.index], v=[float(v) for v in tt.values], slope=float(tfit.slope), p=float(tfit.pvalue),
                     ci=float(1.96 * tfit.stderr), intercept=float(tfit.intercept)),
           trend=trend, agree=dict(thresholds={str(k): v for k, v in cmp.items()}))
OUT.write_text(json.dumps(out, separators=(",", ":")))
print("wrote", OUT, OUT.stat().st_size // 1024, "KB")
