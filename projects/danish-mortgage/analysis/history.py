"""Real-history backtest + Vasicek calibration from Statistics Denmark (StatBank).

Run via build.py (or `python3 history.py`). Raw API responses are cached in .cache/.

Tables used (codes verified with /v1/tableinfo):
* DNRNURI  New domestic mortgage loans from mortgage banks. DATA=AL51EFFR (annualised agreed rate incl. administration
           rate), AL51BIDS (administration rate); INDSEK=1400 households; VALUTA=DKK; RENTFIX: M1A (<=1 y), S10A (>10 y), ALLE.
           Monthly from 2003M01, but the split by fixation period only exists from 2013M10.
* DNRENTM  MCI12M (CIBOR 12m, to 2013M12), MCI03M (CIBOR 3m, to 2013M12), CRO30Y (30-y annuity mortgage bond yield, to 2012M11).
* MPK3     5500701001 unit mortgage bonds (redemption yield, continuous), 5500602021/5500602001 Nationalbank CD rate.
"""
from __future__ import annotations
import hashlib, io, json
from pathlib import Path
import urllib.request
import numpy as np
import pandas as pd
import mortgage as M

HERE = Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data"


def statbank(table: str, variables: list[dict]) -> pd.DataFrame:
    key = CACHE / f"{table}_{hashlib.md5(json.dumps(variables, sort_keys=True).encode()).hexdigest()[:8]}.csv"
    if not key.exists():
        body = json.dumps({"table": table, "format": "CSV", "lang": "en", "variables": variables}).encode()
        req = urllib.request.Request(API, body, {"Content-Type": "application/json"})
        key.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return pd.read_csv(key, sep=";")


def wide(df: pd.DataFrame, col: str) -> pd.DataFrame:
    df = df.assign(v=pd.to_numeric(df["INDHOLD"], errors="coerce"))
    return df.pivot(index="TID", columns=col, values="v")


def load_series() -> pd.DataFrame:
    """Monthly DataFrame 2003M01.. with columns short, long (all-in %, incl. administration) and flags."""
    T = [{"code": "Tid", "values": ["*"]}]
    h = statbank("DNRNURI", [{"code": "DATA", "values": ["AL51EFFR", "AL51BIDS"]}, {"code": "INDSEK", "values": ["1400"]},
                             {"code": "VALUTA", "values": ["DKK"]}, {"code": "LØBETID1", "values": ["ALLE"]},
                             {"code": "RENTFIX", "values": ["ALLE", "M1A", "S10A"]}, {"code": "LAANSTR", "values": ["ALLE"]}] + T)
    h["key"] = h["DATA"].str[:12] + "|" + h["RENTFIX"].str.strip(" -")
    H = wide(h, "key")
    rate = {k.split("|")[1]: H[k] for k in H.columns if k.startswith("Annualised")}
    adm = H[[k for k in H.columns if k.startswith("Administrat") and k.endswith("All interest rate fixation periods")][0]]
    obs_s = H[[k for k in H.columns if k.startswith("Annualised") and k.endswith("Up to and including 1 year")][0]]
    obs_l = H[[k for k in H.columns if k.startswith("Annualised") and k.endswith("Over 10 years")][0]]

    e = wide(statbank("DNRENTM", [{"code": "INSTRUMENT", "values": ["MCI12M", "MCI03M", "CRO30Y"]}, {"code": "LAND", "values": ["DK"]},
                                  {"code": "OPGOER", "values": ["A"]}] + T), "INSTRUMENT")
    e.columns = [c.split(",")[0][-12:] + c.split(",")[1][:14] if "," in c else c for c in e.columns]
    cib12 = e[[c for c in e.columns if "12 months" in c][0]]
    cib3 = e[[c for c in e.columns if "3 months" in c][0]]
    cro30 = e[[c for c in e.columns if "30 years" in c][0]]
    m = wide(statbank("MPK3", [{"code": "TYPE", "values": ["5500701001", "5500602021"]}] + T), "TYPE")
    unit = m[[c for c in m.columns if c.startswith("Unit mortgage")][0]]

    idx = adm.index
    cib12, cro30, unit = (x.reindex(idx) for x in (cib12, cro30, unit))
    out = pd.DataFrame(index=idx)
    out["adm"] = adm
    # --- F-kort-like short rate (<= 1 y fixation) ---
    k_s = float((obs_s - cib12 - adm).loc["2013M10":"2013M12"].mean())  # overlap of the observed series with CIBOR 12m
    out["short"] = obs_s
    out["short_obs"] = obs_s.notna()
    out.loc[~out.short_obs, "short"] = (cib12 + adm + k_s)[~out.short_obs]
    # --- 30-y-like long fixed rate (> 10 y fixation) ---
    pre = (cro30 + adm)                                       # 2003M01-2012M11: 30-y annuity bond yield + admin rate
    off = float((cro30 + adm - unit).loc["2012M01":"2012M11"].mean())  # bridge 2012M12-2013M09 via the unit-bond yield
    out["long"] = obs_l
    out["long_obs"] = obs_l.notna()
    fill = pre.where(pre.notna(), unit + off)
    out.loc[~out.long_obs, "long"] = fill[~out.long_obs]
    out.attrs.update(k_s=k_s, off=off)
    # --- policy-ish short rate for the Vasicek fit: CIBOR 3m to 2013M12, Nationalbank CD rate after ---
    cd = wide(statbank("MPK3", [{"code": "TYPE", "values": ["5500602001", "5500602011", "5500602021"]}] + T), "TYPE")
    cd_new = cd[[c for c in cd.columns if "indskudsbevisrente" in c][0]]
    full = e.index.union(cd_new.index)
    sr = cib3.reindex(full)
    sr.loc["2014M01":] = cd_new.reindex(full).loc["2014M01":]
    out_sr = sr.dropna()
    return out, out_sr


def fit_vasicek(r: np.ndarray, dt: float = 1 / 12, n_boot: int = 400, seed: int = 7) -> dict:
    """Conditional-Gaussian MLE of dr = kappa (theta - r) dt + sigma dW from the exact AR(1) transition (== OLS)."""
    def fit(x):
        y, X = x[1:], np.column_stack([np.ones(len(x) - 1), x[:-1]])
        (c, b), *_ = np.linalg.lstsq(X, y, rcond=None)
        res = y - X @ np.array([c, b]); s2 = res.var()
        b = min(max(b, 1e-6), 0.99999)
        kappa = -np.log(b) / dt
        theta = c / (1 - b)
        sigma = np.sqrt(s2 * 2 * kappa / (1 - b ** 2))
        return kappa, theta, sigma, c, b, np.sqrt(s2)
    k, th, sg, c, b, sres = fit(r)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        x = np.empty(len(r)); x[0] = r[0]
        z = rng.standard_normal(len(r) - 1) * sres
        for t in range(len(r) - 1):
            x[t + 1] = c + b * x[t] + z[t]
        boots.append(fit(x)[:3])
    q = np.quantile(np.array(boots), [.05, .95], axis=0)
    return dict(kappa=k, theta=th, sigma=sg, half_life_years=float(np.log(2) / k), n=len(r),
                ci90=dict(kappa=q[:, 0].tolist(), theta=q[:, 1].tolist(), sigma=q[:, 2].tolist()))


def backtest_cost(short: np.ndarray, long_: np.ndarray, s: int, H: int, P: float = 1_000_000.0):
    """Interest paid in months s..s+H-1 on an F-kort-like (1-y refixing at the then-current short rate) vs a 30-y fixed
    loan taken in month s. Rates are all-in (administration included), so bidrag = 0 in the engine.
    Returns (cost_adj - cost_fixed, debt_adj - debt_fixed at s+H) in DKK."""
    fixed = M.schedule(P, lambda m: long_[s] / 100, 0.0, 30)
    adj = M.schedule(P, lambda m: short[min(s + m, len(short) - 1)] / 100, 0.0, 30, 0, refix_years=1)
    c = float(adj["interest"][:H].sum() - fixed["interest"][:H].sum())
    d = float(adj["balance_start"][H] - fixed["balance_start"][H])
    return c, d


def build(out_dir: Path) -> dict:
    df, sr = load_series()
    months = df.index.tolist()
    # round once, so the stored JSON and every backtest number (incl. the JS parity reference) use identical rates
    short, long_ = np.round(df["short"].to_numpy(), 3), np.round(df["long"].to_numpy(), 3)
    last = len(months) - 1
    res = dict(months=months, short=np.round(short, 3).tolist(), long=np.round(long_, 3).tolist(),
               short_obs=df["short_obs"].astype(int).tolist(), long_obs=df["long_obs"].astype(int).tolist(),
               splice=dict(short_spread_vs_cibor12_plus_adm=round(df.attrs["k_s"], 3), long_bridge_offset=round(df.attrs["off"], 3)))
    # reference numbers for the JS parity check: 1 m DKK, a few (start, horizon) pairs
    ref = []
    for ym, Hy in [("2003M01", 10), ("2008M01", 5), ("2015M01", 10), ("2021M12", 4), ("2019M06", 7)]:
        s = months.index(ym); H = Hy * 12
        if s + H <= last + 1:
            c, d = backtest_cost(short, long_, s, H)
            ref.append(dict(start=ym, years=Hy, cost_diff=c, debt_diff=d))
    res["reference"] = ref
    # summary at some horizons
    summ = {}
    for Hy in (3, 5, 10):
        H = Hy * 12
        diffs = np.array([backtest_cost(short, long_, s, H)[0] for s in range(0, last - H + 2)])
        summ[str(Hy)] = dict(share_adj_cheaper=float((diffs < 0).mean()), median=float(np.median(diffs)), min=float(diffs.min()), max=float(diffs.max()))
    res["summary_per_1m_dkk"] = summ
    # Vasicek calibration
    windows = {"1988-2026": ("1988M06", "2026M11"), "1988-2013": ("1988M06", "2013M12"), "2003-2026": ("2003M01", "2026M11")}
    fits = {}
    for k, (a, b) in windows.items():
        r = sr.loc[a:b].to_numpy() / 100
        f = fit_vasicek(r); fits[k] = f
    res["short_rate_history"] = dict(months=sr.index.tolist(), rate=np.round(sr.to_numpy(), 3).tolist())
    res["vasicek_fits"] = fits
    res["defaults"] = dict(kappa=0.25, theta=0.035, sigma=0.012)
    res["sources"] = dict(DNRNURI="https://www.statbank.dk/DNRNURI", DNRENTM="https://www.statbank.dk/DNRENTM", MPK3="https://www.statbank.dk/MPK3")
    (out_dir / "real_history.json").write_text(json.dumps(res, separators=(",", ":")))
    return res


if __name__ == "__main__":
    r = build(HERE.parent / "data")
    print(json.dumps({k: r[k] for k in ("splice", "reference", "summary_per_1m_dkk", "vasicek_fits")}, indent=1))
