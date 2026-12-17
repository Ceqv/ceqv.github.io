"""Candy power ranking: what makes a candy win? (538 candy-hierarchy duel data, 85 candies)
Run: python3 analysis/build.py  -> writes data/candy.json
"""
import json, pathlib, urllib.request
import numpy as np, pandas as pd, statsmodels.api as sm
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance, partial_dependence
from sklearn.model_selection import KFold, cross_val_predict, cross_val_score
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

HERE = pathlib.Path(__file__).parent
URL = "https://raw.githubusercontent.com/fivethirtyeight/data/master/candy-power-ranking/candy-data.csv"
cache = HERE / ".cache"; cache.mkdir(exist_ok=True)
f = cache / "candy-data.csv"
if not f.exists():
    urllib.request.urlretrieve(URL, f)
df = pd.read_csv(f)
df["competitorname"] = df["competitorname"].str.replace("\x95", "", regex=False).str.strip()
BIN = ["chocolate", "fruity", "caramel", "peanutyalmondy", "nougat", "crispedricewafer", "hard", "bar", "pluribus"]
NUM = ["sugarpercent", "pricepercent"]
X = df[BIN + NUM].astype(float); y = df["winpercent"]

# --- OLS with HC3 robust standard errors
Xc = sm.add_constant(X)
ols = sm.OLS(y, Xc).fit(cov_type="HC3")
ci = ols.conf_int()
coefs = [dict(name=n, coef=float(ols.params[n]), lo=float(ci.loc[n, 0]), hi=float(ci.loc[n, 1]), p=float(ols.pvalues[n]))
         for n in Xc.columns]
cov = ols.cov_params().values.tolist()

# --- Models compared by repeated 5-fold CV R^2
kf = KFold(5, shuffle=True, random_state=0)
from sklearn.linear_model import LinearRegression
rf = RandomForestRegressor(500, min_samples_leaf=2, random_state=0, n_jobs=-1)
def rep_cv(model):
    s = []
    for seed in range(5):
        s += list(cross_val_score(model, X, y, cv=KFold(5, shuffle=True, random_state=seed), scoring="r2"))
    return float(np.mean(s)), float(np.std(s))
cv = {"ols": rep_cv(LinearRegression()), "rf": rep_cv(rf)}
oof_ols = cross_val_predict(LinearRegression(), X, y, cv=kf)
oof_rf = cross_val_predict(rf, X, y, cv=kf)
in_sample = ols.fittedvalues.values

# --- RF importance + partial dependence
rf.fit(X, y)
pi = permutation_importance(rf, X, y, n_repeats=30, random_state=0, scoring="r2")
imp = sorted([dict(name=c, mean=float(m), sd=float(s)) for c, m, s in zip(X.columns, pi.importances_mean, pi.importances_std)],
             key=lambda d: -d["mean"])
pd_out = {}
for c in ["sugarpercent", "pricepercent"] + BIN:
    r = partial_dependence(rf, X, [c], grid_resolution=20, kind="average")
    pd_out[c] = dict(x=[float(v) for v in r["grid_values"][0]], y=[float(v) for v in r["average"][0]])

# --- PCA + k-means (3 clusters)
Z = StandardScaler().fit_transform(X)
pca = PCA(2, random_state=0).fit(Z)
P = pca.transform(Z)
km = KMeans(3, n_init=20, random_state=0).fit(Z)
# Label clusters by dominant traits; order fixed by cluster signature
prof = pd.DataFrame(X.values, columns=X.columns).groupby(km.labels_).mean()
names = {}
for k, r in prof.iterrows():
    if r["nougat"] > .5: names[k] = "Nougat bars (Snickers-type)"
    elif r["chocolate"] > .5: names[k] = "Other chocolate"
    else: names[k] = "Fruity / hard / non-chocolate"
assert len(set(names.values())) == 3, names
order = sorted(set(names.values()))
loadings = [dict(name=c, pc1=float(a), pc2=float(b)) for c, a, b in zip(X.columns, pca.components_[0], pca.components_[1])]

candies = []
for i, r in df.iterrows():
    candies.append(dict(name=r["competitorname"], win=round(float(r["winpercent"]), 2),
        ols=round(float(in_sample[i]), 2), oof_ols=round(float(oof_ols[i]), 2), oof_rf=round(float(oof_rf[i]), 2),
        x=round(float(P[i, 0]), 3), y=round(float(P[i, 1]), 3), cl=order.index(names[km.labels_[i]]),
        f=[int(r[c]) for c in BIN], sugar=float(r["sugarpercent"]), price=float(r["pricepercent"])))
candies.sort(key=lambda d: -d["win"])
for k, c in enumerate(candies): c["rank"] = k + 1

out = dict(features=BIN + NUM, coefs=coefs, cov=cov, n=len(df), r2=float(ols.rsquared), adj_r2=float(ols.rsquared_adj),
           resid_sd=float(np.sqrt(ols.scale)), cv=cv, importance=imp, pdp=pd_out, clusters=order, loadings=loadings,
           var_explained=[float(v) for v in pca.explained_variance_ratio_], candies=candies,
           win_mean=float(y.mean()))

# --- Invention search: enumerate every trait combination x sugar/price grid, predict with OLS and RF,
# and measure novelty = Euclidean distance (same space as the designer) to the nearest real candy.
import itertools
GRID = [0, .25, .5, .75, 1]
combos = np.array(list(itertools.product([0, 1], repeat=9)), float)
rows = np.array([np.r_[b, s, p] for b in combos for s in GRID for p in GRID])
Xr = X.values
d2 = ((rows[:, None, :] - Xr[None, :, :]) ** 2).sum(-1)
near = d2.argmin(1); dist = np.sqrt(d2.min(1))
Xd = sm.add_constant(pd.DataFrame(rows, columns=X.columns), has_constant="add")
p_ols = ols.predict(Xd).values
M = Xd.values; se = np.sqrt(np.einsum("ij,jk,ik->i", M, ols.cov_params().values, M))
p_rf = rf.predict(rows)
tree = np.stack([t.predict(rows) for t in rf.estimators_]); rf_sd = tree.std(0)
cand_names = [c["name"] for c in candies]  # sorted by win
name_to_rank = {n: i for i, n in enumerate(cand_names)}
near_idx = [name_to_rank[df["competitorname"].iloc[j]] for j in near]
inv = dict(
    grid=GRID,
    # row order: combo index (bits of BIN, MSB=chocolate) x sugar x price, so only bits+grid indexes are stored
    bits=[int("".join(str(int(v)) for v in r[:9]), 2) for r in rows],
    sugar=[float(r[9]) for r in rows], price=[float(r[10]) for r in rows],
    ols=[round(float(v), 1) for v in p_ols], se=[round(float(v), 1) for v in se],
    rf=[round(float(v), 1) for v in p_rf], rfsd=[round(float(v), 1) for v in rf_sd],
    dist=[round(float(v), 2) for v in dist], near=near_idx)
out["invent"] = inv
best = np.argmax((p_ols + p_rf) / 2 - 10 * dist)
print("invention rows", len(rows), "best (avg model, 10pt/unit penalty):", rows[best], dist[best], cand_names[near_idx[best]])
(HERE.parent / "data").mkdir(exist_ok=True)
(HERE.parent / "data" / "candy.json").write_text(json.dumps(out, separators=(",", ":")))
print("OLS R2 %.3f  CV R2 OLS %.3f RF %.3f" % (ols.rsquared, *[cv[k][0] for k in ("ols", "rf")]))
for c in coefs: print("%-18s %7.2f [%6.2f, %6.2f] p=%.3f" % (c["name"], c["coef"], c["lo"], c["hi"], c["p"]))
print([ (k, names[k], int((km.labels_==k).sum())) for k in names]); print(imp[:4])
