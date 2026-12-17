"""BoardGameGeek: content-based recommender + rating model (TidyTuesday 2022-01-25).
Run: python3 analysis/build.py -> data/games.json
"""
import ast, json, pathlib, urllib.request
import numpy as np, pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import StandardScaler, normalize
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold, cross_val_score
from sklearn.inspection import permutation_importance

HERE = pathlib.Path(__file__).parent
BASE = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2022/2022-01-25/"
cache = HERE / ".cache"; cache.mkdir(exist_ok=True)
def get(n):
    f = cache / n
    if not f.exists(): urllib.request.urlretrieve(BASE + n, f)
    return pd.read_csv(f)
det, rat = get("details.csv"), get("ratings.csv")
df = det.merge(rat[["id", "name", "rank", "average", "bayes_average", "users_rated"]], on="id")
print("merged", len(df))

def parse(s):
    try: return [x.strip() for x in ast.literal_eval(s)] if isinstance(s, str) else []
    except Exception: return []
df["mech"] = df.boardgamemechanic.map(parse); df["cat"] = df.boardgamecategory.map(parse)
df = df[(df.users_rated >= 500) & df.yearpublished.between(1950, 2023) & (df.playingtime > 0) & (df.maxplayers > 0)].copy()
df["playingtime"] = df.playingtime.clip(upper=600); df["maxplayers"] = df.maxplayers.clip(upper=20); df["minplayers"] = df.minplayers.clip(lower=1, upper=20)
df = df.sort_values("users_rated", ascending=False).reset_index(drop=True)
n = len(df); print("games with >=500 ratings:", n)

# ---- tag vocabulary (mechanics + categories, appearing in >= 10 games)
def vocab(col, prefix, minc=10):
    cnt = pd.Series([t for l in df[col] for t in l]).value_counts()
    return [(prefix, t) for t in cnt[cnt >= minc].index]
V = vocab("mech", "m") + vocab("cat", "c")
vidx = {v: i for i, v in enumerate(V)}
rows, cols = [], []
for i, (m, c) in enumerate(zip(df.mech, df.cat)):
    for t in m:
        if ("m", t) in vidx: rows.append(i); cols.append(vidx[("m", t)])
    for t in c:
        if ("c", t) in vidx: rows.append(i); cols.append(vidx[("c", t)])
H = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, len(V)))
T = TfidfTransformer(sublinear_tf=True).fit_transform(H)   # rare tags weigh more
# numeric block: complexity/shape proxies, scaled
num = pd.DataFrame({"log_time": np.log1p(df.playingtime), "minage": df.minage.clip(0, 18), "avgplayers": (df.minplayers + df.maxplayers) / 2,
                    "year": df.yearpublished}).astype(float)
N = StandardScaler().fit_transform(num)
W_NUM = 0.25
Xs = sparse.hstack([T, sparse.csr_matrix(N * W_NUM / np.sqrt(N.shape[1]))]).tocsr()
Xs = normalize(Xs)
S = (Xs @ Xs.T).toarray(); np.fill_diagonal(S, -1)
nb = np.argsort(-S, axis=1)[:, :10]
sims = np.take_along_axis(S, nb, axis=1)
print("mean top-10 similarity %.3f" % sims.mean())

# ---- rating model
y = df.average.values
feat = num.copy().rename(columns={"log_time": "Playtime (log)", "minage": "Min age", "avgplayers": "Avg players", "year": "Year published"})
feat["Max players"] = df.maxplayers.values; feat["Min players"] = df.minplayers.values
feat["# mechanics"] = df.mech.map(len); feat["# categories"] = df.cat.map(len)
cnt = H.sum(0).A1
for j, (k, t) in enumerate(V):
    if cnt[j] >= 100: feat[("Mechanic: " if k == "m" else "Category: ") + t] = H[:, j].toarray().ravel()
kf = KFold(5, shuffle=True, random_state=0)
ridge = RidgeCV(alphas=np.logspace(-1, 3, 20))
from sklearn.pipeline import make_pipeline
ridge_p = make_pipeline(StandardScaler(), ridge)
gb = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, random_state=0)
cv = {"ridge": float(cross_val_score(ridge_p, feat, y, cv=kf, scoring="r2").mean()), "gboost": float(cross_val_score(gb, feat, y, cv=kf, scoring="r2").mean())}
print("CV R2", cv)
from sklearn.model_selection import train_test_split
Xa, Xb, ya, yb = train_test_split(feat, y, test_size=.25, random_state=0)
gb.fit(Xa, ya); pi = permutation_importance(gb, Xb, yb, n_repeats=10, random_state=0)
ridge_p.fit(feat, y); rc = dict(zip(feat.columns, ridge_p[-1].coef_))
imp = sorted([dict(name=c, imp=float(m), sd=float(s), ridge=float(rc[c])) for c, m, s in zip(feat.columns, pi.importances_mean, pi.importances_std)], key=lambda d: -d["imp"])[:15]
print(imp[:6])

# ---- mechanic / category stats
mstat = []
for j, (k, t) in enumerate(V):
    msk = H[:, j].toarray().ravel() > 0
    mstat.append([int(msk.sum()), round(float(y[msk].mean()), 3)])


# ---- reduced taste vectors for in-browser blending (TruncatedSVD, unit-length rows, stored as ints x100)
from sklearn.decomposition import TruncatedSVD
K = 48
svd = TruncatedSVD(K, random_state=0).fit(Xs)
Zv = normalize(svd.transform(Xs))
# quality: how much of the exact top-10 neighbourhood does the 40-d space keep?
Sz = Zv @ Zv.T; np.fill_diagonal(Sz, -1); nbz = np.argsort(-Sz, axis=1)[:, :10]
overlap = float(np.mean([len(set(a) & set(b)) / 10 for a, b in zip(nb, nbz)]))
print("SVD %d dims, explained var %.2f, top-10 overlap with full space %.2f" % (K, svd.explained_variance_ratio_.sum(), overlap))
vec = [[int(round(v * 100)) for v in r] for r in Zv]
# Related titles (listed expansions + implementations = editions, reprints, spin-offs, variants) that are in the index.
# The browser hides them (symmetrically) when you blend favourites, so you do not get "Pandemic: Iberia" for "Pandemic".
lname = {}
for i, nm in enumerate(df["name"]): lname.setdefault(str(nm).strip().lower(), i)
exp_idx = []
for i, (a_, b_) in enumerate(zip(df["boardgameexpansion"].map(parse), df["boardgameimplementation"].map(parse))):
    exp_idx.append(sorted({lname[x.lower()] for x in a_ + b_ if x.lower() in lname and lname[x.lower()] != i}))
print("games with indexed related titles:", sum(1 for e in exp_idx if e))
games = []
for i, r in df.iterrows():
    tags = [vidx[("m", t)] for t in r.mech if ("m", t) in vidx] + [vidx[("c", t)] for t in r["cat"] if ("c", t) in vidx]
    games.append([r["name"] if isinstance(r["name"], str) else r["primary"], int(r.yearpublished), int(r.minplayers), int(r.maxplayers), int(r.playingtime), int(r.minage),
                  round(float(r.average), 2), int(r.users_rated), int(r["rank"]) if pd.notna(r["rank"]) else 0, tags,
                  [int(x) for x in nb[i]], [int(round(s * 100)) for s in sims[i]]])
out = dict(n=n, fields=["name", "year", "minp", "maxp", "time", "minage", "avg", "nrated", "rank", "tags", "nbrs", "sims"],
           vocab=[[k, t] + mstat[j] for j, (k, t) in enumerate(V)], games=games, cv=cv, importance=imp,
           mean_avg=float(y.mean()), mean_sim=float(sims.mean()), vec=vec, vec_dim=K, vec_overlap=overlap, vec_var=float(svd.explained_variance_ratio_.sum()),
           exp=[[i, e] for i, e in enumerate(exp_idx) if e], n_raw=len(det))
p = HERE.parent / "data" / "games.json"; p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
print("json KB", p.stat().st_size // 1024)
for g in ["Catan", "Pandemic", "Gloomhaven"]:
    i = df.index[df["name"] == g]
    if len(i): print(g, [df["name"][j] for j in nb[i[0]][:5]])
