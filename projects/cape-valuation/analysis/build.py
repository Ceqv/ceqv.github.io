"""CAPE (Shiller PE10) vs subsequent real total returns.

For each month with a CAPE reading, compute the annualized REAL total return (dividends reinvested)
over the next h years, h in {1,3,5,10,15}. Fit OLS: fwd_return = a + b * ln(CAPE) per horizon.
Overlapping windows make observations strongly autocorrelated, so Newey-West (HAC) standard errors
are reported for the slope; R^2 itself is unaffected.

Run:  python3 analysis/build.py   ->  data/cape.json
"""
import json
import pathlib
import urllib.request

import numpy as np
import pandas as pd
import statsmodels.api as sm

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache" / "sp500.csv"
OUT = HERE.parent / "data"
HORIZONS = [1, 3, 5, 10, 15]


def load() -> pd.DataFrame:
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, CACHE)
    df = pd.read_csv(CACHE, parse_dates=["Date"]).rename(columns={"Consumer Price Index": "CPI", "Long Interest Rate": "LIR"})
    df["Dividend"] = df["Dividend"].ffill()  # latest months have no dividend estimate yet
    return df


def main():
    df = load()
    p, d = df["SP500"], df["Dividend"]
    monthly = ((p + d / 12) / p.shift(1)).fillna(1.0)
    real_tr = (monthly.cumprod() / df["CPI"] * df["CPI"].iloc[0]).to_numpy()
    for h in HORIZONS:
        n = 12 * h
        fwd = np.full(len(df), np.nan)
        fwd[:-n] = (real_tr[n:] / real_tr[:-n]) ** (1 / h) - 1
        df[f"f{h}"] = fwd

    d = df.dropna(subset=["PE10"]).reset_index(drop=True)
    cur = d.iloc[-1]
    lc = np.log(d["PE10"])
    models = {}
    for h in HORIZONS:
        m = d[f"f{h}"].notna()
        X = sm.add_constant(lc[m])
        fit = sm.OLS(d.loc[m, f"f{h}"], X).fit()
        hac = fit.get_robustcov_results(cov_type="HAC", maxlags=12 * h)
        pred = fit.get_prediction(np.array([[1.0, np.log(cur["PE10"])]])).summary_frame(alpha=0.05)
        models[str(h)] = {
            "n": int(m.sum()), "intercept": float(fit.params.iloc[0]), "slope": float(fit.params.iloc[1]),
            "r2": float(fit.rsquared), "slope_hac_se": float(hac.bse[1]), "resid_sd": float(np.sqrt(fit.scale)),
            "pred_current": float(pred["mean"].iloc[0]), "pi95": [float(pred["obs_ci_lower"].iloc[0]), float(pred["obs_ci_upper"].iloc[0])],
        }
        print(f"h={h:>2}y  n={int(m.sum()):4d}  R2={fit.rsquared:.3f}  slope={fit.params.iloc[1]:+.4f} (HAC se {hac.bse[1]:.4f})  implied now={pred['mean'].iloc[0]:+.3%}")

    year = (d["Date"].dt.year + (d["Date"].dt.month - 1) / 12).round(3)
    cape = d["PE10"]
    stats = {"current_cape": float(cur["PE10"]), "current_date": cur["Date"].strftime("%Y-%m"),
             "percentile": float((cape < cur["PE10"]).mean()), "mean": float(cape.mean()),
             "quantiles": {q: float(cape.quantile(q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)}}
    print(stats)

    rows = {"t": year.tolist(), "cape": cape.round(2).tolist()}
    for h in HORIZONS:
        rows[f"f{h}"] = [None if np.isnan(v) else round(float(v), 4) for v in d[f"f{h}"]]
    OUT.mkdir(exist_ok=True)
    (OUT / "cape.json").write_text(json.dumps({"rows": rows, "models": models, "stats": stats, "horizons": HORIZONS}, separators=(",", ":")))


if __name__ == "__main__":
    main()
