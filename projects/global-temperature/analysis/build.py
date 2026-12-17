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

OUT.write_text(json.dumps(out, separators=(",", ":")))
print("wrote", OUT, OUT.stat().st_size // 1024, "KB")
