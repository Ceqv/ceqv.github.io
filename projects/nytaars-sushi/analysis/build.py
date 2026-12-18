"""Why do Danes eat sushi on New Year's Eve? Statistics Denmark data on fish, eating out and luxury.
Run: python3 analysis/build.py   ->  data/nytaar.json

Three real-data pieces, all from Statistics Denmark's open API (api.statbank.dk):
  1. NAHC023  Household consumption 1966-2023, current prices: budget share of fish vs restaurants/take-away.
  2. FU15     Household budget survey 2015-2025 by household income bracket: Engel curves, i.e. how spending on
              restaurants, food at home, alcohol etc. rises with total consumption. Elasticity > 1 = economic luxury.
  3. PRIS01   Consumer price index 2000-2026, monthly: take-away vs restaurants vs fresh fish vs beef vs all items.
Plus a hand-curated timeline of New Year food in Denmark and of sushi (sources listed in the page's Method section).
"""
import hashlib, json, pathlib
import numpy as np, pandas as pd, requests

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data" / "nytaar.json"
API = "https://api.statbank.dk/v1/data"


def dst(table, variables):
    key = CACHE / f"{table}_{hashlib.md5(json.dumps(variables, sort_keys=True).encode()).hexdigest()[:8]}.csv"
    if not key.exists():
        r = requests.post(API, json={"table": table, "format": "BULK", "lang": "en",
                                     "variables": [{"code": k, "values": v} for k, v in variables.items()]}, timeout=120)
        r.raise_for_status(); key.write_bytes(r.content)
    return pd.read_csv(key, sep=";", decimal=".", na_values=[".", "..", ""])


# 1. Long run: fish vs eating out, share of household consumption ---------------------------------------
na = dst("NAHC023", {"FORMAAAL": ["CPT", "CP01130", "CP01120", "CP11100", "CP02112"], "PRISENHED": ["V"], "Tid": ["*"]})
na.columns = ["group", "unit", "year", "value"]
na["group"] = na["group"].str.strip()
wide = na.pivot_table(index="year", columns="group", values="value")
total = [c for c in wide.columns if "total" in c.lower() or c.lower().startswith("all")][0]
names = {total: "total"}
for c in wide.columns:
    lc = c.lower()
    if "fish" in lc: names[c] = "fish"
    elif "meat" in lc: names[c] = "meat"
    elif "restaurant" in lc or "serving" in lc: names[c] = "restaurants"
    elif "wine" in lc: names[c] = "wine"
wide = wide.rename(columns=names)
share = (wide[["fish", "meat", "restaurants", "wine"]].div(wide["total"], axis=0) * 100).round(3)
longrun = {"years": [int(y) for y in share.index], **{k: share[k].tolist() for k in share.columns},
           "ratio_rest_fish": (wide["restaurants"] / wide["fish"]).round(2).tolist()}

# 2. Engel curves: is eating out a luxury? -----------------------------------------------------------------
groups = {"00": "Total consumption", "01.1": "Food at home", "02.1": "Alcoholic drinks", "11.1": "Restaurants & take-away",
          "04": "Housing & energy", "11.2": "Hotels", "09.8": "Package holidays", "03": "Clothing"}
brackets = ["4015", "4025", "4035", "4045", "4055"]
fu = dst("FU15", {"KONSUMGRP": list(groups), "SAMIND": brackets, "PRISENHED": ["AARPRIS"], "Tid": ["*"]})
fu.columns = ["group", "bracket", "unit", "year", "value"]
fu["code"] = fu["group"].str.split(" ").str[0]
fu["code"] = fu["code"].where(fu["code"] != "00", "00")
import re
blabels = sorted(fu["bracket"].unique(), key=lambda b: (0 if b.startswith("Under") else int(re.sub(r"\D", "", b.split(" ")[0]))))
fu["b"] = fu["bracket"].map({b: i for i, b in enumerate(blabels)})
engel = {"brackets": blabels, "groups": {}, "years": sorted(int(y) for y in fu["year"].unique())}
for code, label in groups.items():
    sub = fu[fu["code"] == code]
    engel["groups"][code] = {"label": label, "byYear": {
        int(y): sub[sub["year"] == y].sort_values("b")["value"].round(0).tolist() for y in engel["years"]}}

# elasticity w.r.t. total consumption: pooled OLS of log(spend) on log(total) with year fixed effects
tot = fu[fu["code"] == "00"].set_index(["year", "b"])["value"]
elast = {}
for code in groups:
    if code == "00": continue
    s = fu[fu["code"] == code].set_index(["year", "b"])["value"]
    d = pd.DataFrame({"y": np.log(s), "x": np.log(tot)}).dropna().reset_index()
    d["y"] -= d.groupby("year")["y"].transform("mean"); d["x"] -= d.groupby("year")["x"].transform("mean")
    beta = float((d.x * d.y).sum() / (d.x ** 2).sum())
    resid = d.y - beta * d.x
    se = float(np.sqrt((resid ** 2).sum() / (len(d) - 1 - d.year.nunique()) / (d.x ** 2).sum()))
    per_year = {}
    for y, g in fu.groupby("year"):
        ss = g[g.code == code].sort_values("b")["value"].values; tt = g[g.code == "00"].sort_values("b")["value"].values
        if len(ss) == len(tt) == 5 and (ss > 0).all():
            per_year[int(y)] = round(float(np.polyfit(np.log(tt), np.log(ss), 1)[0]), 3)
    elast[code] = {"label": groups[code], "beta": round(beta, 3), "se": round(se, 3), "byYear": per_year}
engel["elasticity"] = elast

# 3. Prices: take-away vs fish vs beef vs CPI -------------------------------------------------------------
pr = dst("PRIS01", {"VAREGR": ["000000", "11111", "11112", "01131", "011221", "0119"], "ENHED": ["100"], "Tid": ["*"]})
pr.columns = ["group", "unit", "month", "value"]
pr = pr.pivot_table(index="month", columns="group", values="value").sort_index()
CODES = {"00": "cpi", "11.1.1.1": "restaurants", "11.1.1.2": "takeaway", "01.1.3.1": "fish",
         "01.1.2.2.1": "beef", "01.1.9": "readymeals"}
pnames = {c: CODES[c.split(" ")[0]] for c in pr.columns}
pr = pr.rename(columns=pnames)
prices = {"months": list(pr.index), **{k: [None if pd.isna(v) else round(float(v), 2) for v in pr[k]] for k in pr.columns}}

# December effect: average Dec/Nov change per series (is New Year food priced up?)
mon = pd.Series(pr.index).str[-2:].values
dec = {}
for k in pr.columns:
    ch = pr[k].pct_change() * 100
    dec[k] = {"dec": round(float(ch[mon == "12"].mean()), 2), "other": round(float(ch[mon != "12"].mean()), 2)}
prices["decEffect"] = dec

OUT.write_text(json.dumps({"longrun": longrun, "engel": engel, "prices": prices,
                           "labels": {"pr": pnames, "na": names}}, ensure_ascii=False, separators=(",", ":")))
print("wrote", OUT, OUT.stat().st_size // 1024, "KB")
print("elasticities:", {v["label"]: (v["beta"], v["se"]) for v in elast.values()})
print("long run restaurants/fish share:", share.iloc[[0, -1]].to_dict("index"))
print("price columns:", pnames)
print("dec effect:", dec)
