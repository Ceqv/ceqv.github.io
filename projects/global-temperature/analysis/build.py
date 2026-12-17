"""Global temperature: STL decomposition, linear vs piecewise trend, ARIMA forecast.
Run: python3 analysis/build.py   ->  data/temp.json
All models are fitted on each source's NATIVE baseline; the dashboard shifts levels by a constant
(baseline change = adding a constant), which leaves slopes and intervals unchanged.
"""
import json, warnings, pathlib, urllib.request
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.arima.model import ARIMA

warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = ROOT.parent / "data" / "temp.json"
BASE = "https://raw.githubusercontent.com/datasets/global-temp/main/data/"
NATIVE = {"GISTEMP": "1951-1980", "GCAG": "20th-century mean (NOAA GCAG)"}
LAST_FC = 2100   # forecasts stored to 2100 so the 1.5 C crossing can be located; charts show a shorter horizon


def fetch(name):
    p = CACHE / name
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(BASE + name, timeout=60).read())
    return pd.read_csv(p)


def r(x, d=3):
    return [None if (v is None or not np.isfinite(v)) else round(float(v), d) for v in x]


monthly = fetch("monthly.csv")
out = {"sources": {}, "built_from": BASE}
for src, g in monthly.groupby("Source"):
    g = g.copy()
    g["date"] = pd.to_datetime(g["Year"] + "-01")
    s = g.set_index("date")["Mean"].asfreq("MS")
    assert s.isna().sum() == 0, "gaps in monthly series"
    # complete calendar years only (current year is usually partial)
    cnt = s.groupby(s.index.year).count()
    full = cnt[cnt == 12].index
    ann = s[s.index.year.isin(full)].groupby(lambda d: d.year).mean()
    years = ann.index.values.astype(float); y = ann.values
    last = int(years[-1])

    # --- STL on monthly anomalies (robust, period 12) ---
    stl = STL(s, period=12, seasonal=13, trend=121, robust=True).fit()

    # --- linear trend (HAC / Newey-West standard errors: annual anomalies are autocorrelated) ---
    X = sm.add_constant(years - 1970)
    lin = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    # --- piecewise (continuous hinge at 1970) ---
    def hinge(yrs, k=1970): return np.column_stack([np.ones_like(yrs), yrs - k, np.maximum(yrs - k, 0)])
    pw = sm.OLS(y, hinge(years)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    # data-driven breakpoint (grid search on SSE), reported for context
    best = min(range(1940, 2001), key=lambda k: sm.OLS(y, hinge(years, k)).fit().ssr)
    # rate since 1970 (own regression on 1970..last)
    m70 = years >= 1970
    r70 = sm.OLS(y[m70], sm.add_constant(years[m70] - 1970)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    ci70 = r70.conf_int(alpha=0.05)[1] * 10

    fy = np.arange(last + 1, LAST_FC + 1).astype(float)
    def ols_fc(Xtrain, Xnew, plain):
        f = sm.OLS(y, Xtrain).fit()
        pr80 = f.get_prediction(Xnew).summary_frame(alpha=0.2); pr95 = f.get_prediction(Xnew).summary_frame(alpha=0.05)
        return dict(mean=r(pr80["mean"]), lo80=r(pr80["obs_ci_lower"]), hi80=r(pr80["obs_ci_upper"]),
                    lo95=r(pr95["obs_ci_lower"]), hi95=r(pr95["obs_ci_upper"]), fit=r(f.fittedvalues))
    models = {"linear": ols_fc(X, sm.add_constant(fy - 1970), True), "piecewise": ols_fc(hinge(years), hinge(fy), True)}

    # --- ARIMA(p,1,q)+drift chosen by AIC on annual anomalies ---
    cand = []
    for p in range(3):
        for q in range(3):
            try:
                res = ARIMA(y, order=(p, 1, q), trend="t").fit(); cand.append((res.aic, p, q, res))
            except Exception: pass
    aic, p_, q_, res = min(cand, key=lambda t: t[0])
    fc = res.get_forecast(len(fy)); ci80 = fc.conf_int(alpha=0.2); ci95 = fc.conf_int(alpha=0.05)
    models["arima"] = dict(mean=r(fc.predicted_mean), lo80=r(ci80[:, 0]), hi80=r(ci80[:, 1]), lo95=r(ci95[:, 0]), hi95=r(ci95[:, 1]), order=[p_, 1, q_], aic=round(aic, 1),
                           drift_per_decade=round(float(res.params[0]) * 10, 3))

    out["sources"][src] = dict(
        native_baseline=NATIVE.get(src, ""), first_year=int(years[0]), last_year=last,
        partial_year=(int(s.index[-1].year) if s.index[-1].year not in full else None),
        annual=dict(years=[int(v) for v in years], vals=r(y, 4)),
        monthly=dict(start=str(s.index[0].date()), obs=r(s.values, 3), trend=r(stl.trend, 3), seasonal=r(stl.seasonal, 3), resid=r(stl.resid, 3)),
        forecast_years=[int(v) for v in fy], models=models,
        stats=dict(rate_1970=round(float(r70.params[1]) * 10, 3), rate_1970_lo=round(float(ci70[0]), 3), rate_1970_hi=round(float(ci70[1]), 3),
                   rate_linear_all=round(float(lin.params[1]) * 10, 3), rate_pw_pre=round(float(pw.params[1]) * 10, 3), rate_pw_post=round(float(pw.params[1] + pw.params[2]) * 10, 3),
                   best_break=int(best), seasonal_amp=round(float(np.ptp(stl.seasonal[-120:])), 2)),
    )
    print(src, last, "rate1970/dec", out["sources"][src]["stats"], "arima", (p_, 1, q_))


# ---------------- Denmark vs global (DMI climateData countryValue, mean_temp, annual) ----------------
# The DMI open-data API serves the national mean only from 1991/92 (monthly from 1991-02); the long national series back to 1874 is NOT in the API,
# so the comparison runs on 1992..last full year. Anomalies on a common baseline (1992-2020, the longest window both series share).
import json as _j
DMI = "https://opendataapi.dmi.dk/v2/climateData/collections/countryValue/items?parameterId=mean_temp&limit=3000&timeResolution="
def dmi(res):
    p = CACHE / f"dmi_{res}.json"
    if not p.exists(): p.write_bytes(urllib.request.urlopen(DMI + res, timeout=60).read())
    f = _j.loads(p.read_text())["features"]
    return pd.Series({pd.Timestamp(x["properties"]["from"][:10]): x["properties"]["value"] for x in f}).sort_index()
dk_y, dk_m = dmi("year"), dmi("month")
dk_ann = pd.Series(dk_y.values, index=dk_y.index.year)
cnt_m = dk_m.groupby(dk_m.index.year).count()
dk_ann = dk_ann[dk_ann.index.isin(cnt_m[cnt_m == 12].index)]          # complete calendar years only (drops partial current year)
chk = dk_m.groupby(dk_m.index.year).mean().reindex(dk_ann.index)
print("DMI annual vs mean of monthly, max abs diff", float((chk - dk_ann).abs().max()))
g = out["sources"]["GISTEMP"]; gy = pd.Series(g["annual"]["vals"], index=g["annual"]["years"])
yrs = np.array([y for y in dk_ann.index if y in gy.index]); B0, B1 = 1992, 2020
dk = dk_ann.loc[yrs].values.astype(float); gl = gy.loc[yrs].values.astype(float)
dk_a = dk - dk[(yrs >= B0) & (yrs <= B1)].mean(); gl_a = gl - gl[(yrs >= B0) & (yrs <= B1)].mean()
def slope(y, x=yrs):
    f = sm.OLS(y, sm.add_constant(x - x.mean())).fit(cov_type="HAC", cov_kwds={"maxlags": 3}); lo, hi = f.conf_int()[1]; return float(f.params[1] * 10), float(lo * 10), float(hi * 10)
sd, sg = slope(dk_a), slope(gl_a)
rng = np.random.default_rng(1); n = len(yrs); L = 4; ratios = []; diffs = []
for _ in range(5000):                                                   # moving-block bootstrap of years (pairs kept together)
    idx = np.concatenate([np.arange(s0, s0 + L) % n for s0 in rng.integers(0, n, n // L + 1)])[:n]
    x = yrs[idx].astype(float)
    if np.ptp(x) == 0: continue
    bd = np.polyfit(x, dk_a[idx], 1)[0]; bg = np.polyfit(x, gl_a[idx], 1)[0]
    ratios.append(bd / bg if bg > 0.02 else np.nan); diffs.append((bd - bg) * 10)
ratios = np.array(ratios); rlo, rhi = np.nanpercentile(ratios, [2.5, 97.5]); dlo, dhi = np.percentile(diffs, [2.5, 97.5])
# also compare on a trailing 25-year window and the interannual correlation of detrended values
corr = float(np.corrcoef(sm.OLS(dk_a, sm.add_constant(yrs)).fit().resid, sm.OLS(gl_a, sm.add_constant(yrs)).fit().resid)[0, 1])
out["denmark"] = dict(source="DMI open data, climateData/countryValue, parameterId=mean_temp, timeResolution=year", baseline=f"{B0}-{B1}", first_year=int(yrs[0]), last_year=int(yrs[-1]),
    years=[int(v) for v in yrs], dk=r(dk_a, 3), glob=r(gl_a, 3), dk_abs=r(dk, 1),
    dk_rate=dict(zip(("rate", "lo", "hi"), map(lambda v: round(v, 3), sd))), glob_rate=dict(zip(("rate", "lo", "hi"), map(lambda v: round(v, 3), sg))),
    ratio=round(sd[0] / sg[0], 2), ratio_lo=round(float(rlo), 2), ratio_hi=round(float(rhi), 2), diff_lo=round(float(dlo), 3), diff_hi=round(float(dhi), 3), boot_share_dk_faster=round(float(np.mean(np.array(diffs) > 0)), 3),
    detrended_corr=round(corr, 2), n=int(n),
    dk_stripe_ref=round(float(dk[(yrs >= B0) & (yrs <= B1)].mean()), 2))
print(out["denmark"]["dk_rate"], out["denmark"]["glob_rate"], out["denmark"]["ratio"], rlo, rhi, "P(dk faster)", out["denmark"]["boot_share_dk_faster"], "corr", corr)

OUT.write_text(json.dumps(out, separators=(",", ":")))
print("wrote", OUT, OUT.stat().st_size // 1024, "KB")
