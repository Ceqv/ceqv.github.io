"""Spotify playlist genre classification (TidyTuesday 2020-01-21 spotify_songs.csv).
Run: python3 analysis/build.py -> data/spotify.json
"""
import json, pathlib, urllib.request
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.inspection import permutation_importance

HERE = pathlib.Path(__file__).parent
URL = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-01-21/spotify_songs.csv"
cache = HERE / ".cache"; cache.mkdir(exist_ok=True)
f = cache / "spotify_songs.csv"
if not f.exists():
    urllib.request.urlretrieve(URL, f)
raw = pd.read_csv(f)
df = raw.drop_duplicates("track_id").dropna(subset=["danceability"]).reset_index(drop=True)
print("rows raw %d -> deduped by track_id %d" % (len(raw), len(df)))
GENRES = ["edm", "latin", "pop", "r&b", "rap", "rock"]
# 'key' is a pitch-class label (0-11), not an ordinal quantity, so it is excluded from the models.
FEATS = ["danceability", "energy", "loudness", "mode", "speechiness", "acousticness", "instrumentalness",
         "liveness", "valence", "tempo", "duration_ms"]
X = df[FEATS].astype(float); y = df["playlist_genre"].map({g: i for i, g in enumerate(GENRES)}).values
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
sc = StandardScaler().fit(Xtr)
lr = LogisticRegression(max_iter=2000, C=1.0).fit(sc.transform(Xtr), ytr)
gb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.08, random_state=0).fit(Xtr, ytr)
res = {}
for name, m, Xe in [("logreg", lr, sc.transform(Xte)), ("gboost", gb, Xte)]:
    p = m.predict(Xe)
    res[name] = dict(accuracy=float(accuracy_score(yte, p)), macro_f1=float(f1_score(yte, p, average="macro")),
                     confusion=confusion_matrix(yte, p).tolist())
    print(name, round(res[name]["accuracy"], 3), round(res[name]["macro_f1"], 3))
base = float(np.bincount(yte).max() / len(yte)); print("majority baseline", base)

pi_gb = permutation_importance(gb, Xte, yte, n_repeats=8, random_state=0, scoring="accuracy", n_jobs=-1)
pi_lr = permutation_importance(lr, sc.transform(Xte), yte, n_repeats=8, random_state=0, scoring="accuracy")
importance = [dict(name=c, gb=float(a), gb_sd=float(b), lr=float(c2)) for c, a, b, c2 in zip(FEATS, pi_gb.importances_mean, pi_gb.importances_std, pi_lr.importances_mean)]

# per-genre mean z-scores (z relative to the full deduped dataset)
Z = (X - X.mean()) / X.std()
prof = Z.groupby(df["playlist_genre"]).mean().loc[GENRES]

# distributions: stratified sample of 250 songs/genre with all features (violin), box stats from the full data
samp = df.groupby("playlist_genre").sample(250, random_state=1)
samp_rows = {g: {c: [round(float(v), 4) for v in samp.loc[samp.playlist_genre == g, c]] for c in FEATS} for g in GENRES}
box = {}
for c in FEATS:
    box[c] = {}
    for g in GENRES:
        v = df.loc[df.playlist_genre == g, c]; q = v.quantile([.05, .25, .5, .75, .95]).tolist()
        box[c][g] = [round(float(a), 4) for a in q]

# decade trend (track_album_release_date year)
df["year"] = pd.to_numeric(df["track_album_release_date"].str[:4], errors="coerce")
df["decade"] = (df["year"] // 10 * 10)
tr = {}
for c in FEATS:
    g = df[df.decade >= 1960].groupby(["decade", "playlist_genre"])[c].agg(["mean", "count"]).reset_index()
    tr[c] = {gn: [[int(r.decade), round(float(r["mean"]), 4), int(r["count"])] for _, r in g[g.playlist_genre == gn].iterrows() if r["count"] >= 30] for gn in GENRES}
counts = {g: int((df.playlist_genre == g).sum()) for g in GENRES}


# --- Nearest-song finder: compact random sample of 8000 songs with standardized features (same scaler as the
# logistic regression, so the browser can put the slider settings in the same space), 2-D PCA for the map.
from sklearn.decomposition import PCA
ns = df.sample(8000, random_state=3).reset_index(drop=True)
Zs = (ns[FEATS].astype(float).values - sc.mean_) / sc.scale_
pca = PCA(2, random_state=0).fit(Zs); P = pca.transform(Zs)
clean = lambda t: str(t).replace("\n", " ").strip()[:48]
songs = dict(feats=FEATS, z=[[round(float(v), 2) for v in r] for r in Zs],
             px=[round(float(v), 2) for v in P[:, 0]], py=[round(float(v), 2) for v in P[:, 1]],
             g=[GENRES.index(g) for g in ns["playlist_genre"]], sub=[clean(t) for t in ns["playlist_subgenre"]],
             title=[clean(t) for t in ns["track_name"]], artist=[clean(t) for t in ns["track_artist"]],
             year=[int(y) if y == y else 0 for y in pd.to_numeric(ns["track_album_release_date"].str[:4], errors="coerce")],
             pca_var=[round(float(v), 3) for v in pca.explained_variance_ratio_],
             pca_load=pca.components_.round(2).tolist(), n_sample=len(ns))
q = X.quantile([.01, .5, .99])
out = dict(genres=GENRES, features=FEATS, n_raw=len(raw), n=len(df), n_train=len(Xtr), n_test=len(Xte), counts=counts, baseline=base,
           models=res, importance=importance,
           lr=dict(coef=lr.coef_.round(4).tolist(), intercept=lr.intercept_.round(4).tolist(), mean=sc.mean_.round(5).tolist(), scale=sc.scale_.round(5).tolist()),
           feat_range={c: [float(q.loc[.01, c]), float(q.loc[.5, c]), float(q.loc[.99, c])] for c in FEATS},
           profile=prof.round(3).values.tolist(), songs=songs, samples=samp_rows, box=box, trend=tr)
(HERE.parent / "data").mkdir(exist_ok=True)
(HERE.parent / "data" / "spotify.json").write_text(json.dumps(out, separators=(",", ":")))
print({k: round(abs(v), 3) for k, v in zip(FEATS, np.abs(lr.coef_).mean(0))})
print(prof.round(2).T)
