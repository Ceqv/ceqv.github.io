"""Julerally: does the Danish stock market have a December effect?

Source: Statistics Denmark StatBank table MPK13 (OMXC all-share price index, end-Dec 1995 = 100, monthly).
Output: data/omxc.json (monthly log returns 1996-2025 + per-month statistics).
Run: python3 analysis/build.py
"""
import io, json, pathlib, urllib.request
import numpy as np, pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
URL = "https://api.statbank.dk/v1/data/MPK13/CSV?lang=en&TYPE=10&Tid=*"
f = CACHE / "mpk13_10.csv"
if not f.exists():
    f.write_bytes(urllib.request.urlopen(URL, timeout=60).read())
d = pd.read_csv(f, sep=";", encoding="utf-8-sig")
d["year"] = d.TID.str[:4].astype(int); d["month"] = d.TID.str[5:].astype(int)
d = d.sort_values(["year", "month"]).reset_index(drop=True)
assert 60 < d.INDHOLD.iloc[0] < 140, "first month should be near the end-Dec 1995 = 100 base"
lvl = np.r_[100.0, d.INDHOLD.values.astype(float)]      # Dec 1995 = 100 is the base
d["r"] = np.diff(np.log(lvl))                             # monthly log return
full = d[d.year <= 2025]                                  # 30 complete years, 360 months
assert len(full) == 360

R = full.pivot(index="year", columns="month", values="r")  # 30 x 12
months = []
for m in range(1, 13):
    x = R[m].values; n = len(x); mean = x.mean(); sd = x.std(ddof=1); se = sd / np.sqrt(n)
    tcrit = stats.t.ppf(.975, n - 1); k = int((x > 0).sum()); p = k / n
    z = 1.96; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den; half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    others = R.drop(columns=m).values.ravel()
    t, pv = stats.ttest_ind(x, others, equal_var=False)
    months.append(dict(m=m, mean=mean, sd=sd, lo=mean - tcrit * se, hi=mean + tcrit * se, pos=k, n=n,
                       hit=p, hit_lo=cen - half, hit_hi=cen + half, other_mean=others.mean(), welch_t=t, welch_p=pv))
dec = months[11]
# rank of December among the 12 months by mean, and exact permutation p (1 month out of 12)
order = sorted(months, key=lambda r: -r["mean"])
rank = [r["m"] for r in order].index(12) + 1
# reference shuffle tests (the page re-runs these in the browser with a fixed seed)
rng = np.random.default_rng(1); ups = (R.values > 0).astype(int).ravel(); NSH = 20000
dec_ups = dec["pos"]; best_ups = max(r["pos"] for r in months)
cnt_dec = cnt_best = cnt_mean = 0; dec_mean_tot = R[12].sum(); allv = R.values.ravel()
for _ in range(NSH):
    sh = rng.permutation(ups).reshape(30, 12)         # shuffle all 360 up/down outcomes
    col = sh.sum(axis=0)
    cnt_dec += col[11] >= dec_ups; cnt_best += col.max() >= best_ups
    cnt_mean += rng.permutation(allv)[:30].sum() >= dec_mean_tot
shuffle_ref = dict(n=NSH, p_dec_hit=cnt_dec / NSH, p_best_of_12_hit=cnt_best / NSH, p_dec_mean=cnt_mean / NSH)
print("shuffle reference:", shuffle_ref)
out = dict(
    shuffle_ref=shuffle_ref,
    source="Statistics Denmark, StatBank MPK13, TYPE=10 (OMXC all-share price index, end-Dec 1995 = 100; no dividends)",
    last_period=d.TID.iloc[-1], years=[int(y) for y in R.index],
    r=[[round(float(v), 5) for v in row] for row in R.values],            # r[year_idx][month_idx]
    index=[int(v) for v in d.INDHOLD.values[:360]],                       # end-of-month level, 1996M01..2025M12
    partial2026=[round(float(v), 5) for v in d[d.year == 2026].r.values],
    months=[{k: (round(float(v), 5) if isinstance(v, (float, np.floating)) else int(v)) for k, v in r.items()} for r in months],
    dec_rank_by_mean=rank,
)
(HERE.parent / "data").mkdir(exist_ok=True)
(HERE.parent / "data" / "omxc.json").write_text(json.dumps(out, separators=(",", ":")))
print(f"Dec mean {dec['mean']:.4f} vs others {dec['other_mean']:.4f}; positive {dec['pos']}/30; Welch t={dec['welch_t']:.2f} p={dec['welch_p']:.2f}; rank {rank}/12")
print("Decembers from index: 1996M12 =", d.INDHOLD[11], "; 2025M12 =", int(d.INDHOLD[359]))
