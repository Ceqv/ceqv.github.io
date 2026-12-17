"""Hourly pay by occupation (DISCO-08, 4 digits), Denmark 2025, from Statistics Denmark LONS20.

Run: python3 analysis/build.py  ->  data/salary.json
Source: https://api.statbank.dk/v1/data/LONS20  (all sectors, all forms of pay, employee total,
"earnings in DKK per hour worked" = FORINKL, and number of full-time employees = ANTAL).
"""
import io, json, urllib.request, pathlib
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)
URL = ("https://api.statbank.dk/v1/data/LONS20/CSV?lang={lang}&ARBF=*&SEKTOR=1000&AFLOEN=TIFA&LONGRP=LTOT"
       "&L%C3%98NM%C3%85L=FORINKL,ANTAL&K%C3%98N=MOK,M,K&Tid=2025")
MIN_N = 1000        # full-time employees needed for an occupation to enter the game
MIN_N_SEX = 300     # per sex, for the gender comparison


def load(lang):
    f = CACHE / f"{lang}.csv"
    if not f.exists():
        req = urllib.request.Request(URL.format(lang=lang), headers={"User-Agent": "salary-guess-build"})
        f.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    d = pd.read_csv(f, sep=";", encoding="utf-8-sig")
    d.columns = ["occ", "sek", "afl", "grp", "measure", "sex", "year", "v"]
    d["v"] = pd.to_numeric(d["v"], errors="coerce")        # ".." -> NaN (suppressed)
    d["code"] = d.occ.str.split(" ", n=1).str[0]
    d["name"] = d.occ.str.split(" ", n=1).str[1]
    d["kind"] = np.where(d.measure.str.contains("umber|ntal", regex=True), "n", "w")
    d["sx"] = d.sex.map(lambda s: "T" if s in ("Sex, total", "Køn i alt") else ("M" if s in ("Men", "Mænd") else "K"))
    return d


en, da = load("en"), load("da")
def wide(d):
    p = d.pivot_table(index="code", columns=["kind", "sx"], values="v")
    p.columns = [f"{a}{b}" for a, b in p.columns]
    return p
P = wide(en)
names_en = en.drop_duplicates("code").set_index("code").name
names_da = da.drop_duplicates("code").set_index("code").name

four = P[P.index.str.fullmatch(r"\d{4}")]
four = four[(four.nT >= MIN_N) & four.wT.notna()].sort_values("wT")
occ = []
for code, r in four.iterrows():
    both = (r.nM >= MIN_N_SEX) and (r.nK >= MIN_N_SEX) and pd.notna(r.wM) and pd.notna(r.wK)
    occ.append({"c": code, "en": names_en[code], "da": names_da[code], "w": round(r.wT, 1), "n": int(r.nT),
                "wm": round(r.wM, 1) if both else None, "wk": round(r.wK, 1) if both else None,
                "nm": int(r.nM) if both else None, "nk": int(r.nK) if both else None})

majors = [{"d": c, "en": names_en[c], "da": names_da[c], "w": round(P.loc[c, "wT"], 1), "n": int(P.loc[c, "nT"])}
          for c in sorted(P.index[P.index.str.fullmatch(r"\d")]) if c in P.index]
tot = P.loc["TOT"]
w = np.array([o["w"] for o in occ]); med = float(np.median(w))
base_med = float(np.mean(np.abs(med / w - 1)))
out = {"year": 2025, "total": {"w": round(tot.wT, 2), "wm": round(tot.wM, 2), "wk": round(tot.wK, 2), "n": int(tot.nT)},
       "min_n": MIN_N, "min_n_sex": MIN_N_SEX, "majors": majors, "occ": occ}
(OUT / "salary.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
gap = [o for o in occ if o["wm"]]
print(f"{len(occ)} occupations (n>={MIN_N}), {len(gap)} with both sexes (n>={MIN_N_SEX})")
print(f"wage range {w.min():.0f}-{w.max():.0f}, median {med:.0f}, p10/p90 {np.percentile(w,10):.0f}/{np.percentile(w,90):.0f}, ratio {w.max()/w.min():.1f}")
print(f"always guessing the median ({med:.0f}) misses by {base_med*100:.1f} % on average")
print("size KB", (OUT / "salary.json").stat().st_size // 1024)
