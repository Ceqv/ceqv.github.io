"""Christmas trade balance: Statistics Denmark (StatBank) foreign trade in Christmas goods.

Run: python3 analysis/build.py   (downloads into analysis/.cache/, writes data/trade.json)

Tables: KN8Y (annual, CN8 x country, 1988-2025) and KN8MEST (monthly totals, 2016M01-).
Values are export/import *values at the border* (DKK) and supplementary units (pieces).
"""
import json, os, urllib.request, urllib.parse
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache"); OUT = os.path.join(HERE, "..", "data")
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)

ITEMS = [  # id, CN8 code, label, short
    ("trees",  "06042020", "Fresh Christmas trees", "Trees"),
    ("greens", "06042040", "Conifer branches (pyntegrønt)", "Pyntegrønt"),
    ("led",    "94053100", "LED tree lights", "LED lights"),
    ("lamps",  "94053900", "Other electric tree lights", "Other lights"),
    ("glass",  "95051010", "Glass Christmas articles (baubles)", "Glass baubles"),
    ("other",  "95051090", "Other Christmas articles", "Other articles"),
]
CODES = ",".join(c for _, c, _, _ in ITEMS)
YEARS = list(range(2012, 2026))
BASE = "https://api.statbank.dk/v1/data/{t}/CSV?lang=en&INDUD=1,2&VARE=" + CODES + "&ENHED=97,98,99"


def fetch(name, url):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        print("downloading", name)
        urllib.request.urlretrieve(url, path)
    return path


def read(path):
    d = pd.read_csv(path, sep=";", encoding="utf-8-sig", na_values=[".."])
    d["code"] = d.VARE.str[:8]
    d["dir"] = d.INDUD.map({"Exports": "exp", "Imports": "imp"})
    d["unit"] = d.ENHED.map({"DKK": "dkk", "Kg": "kg", "Supplementary unit": "pcs"})
    return d


annual = read(fetch("kn8y.csv", BASE.format(t="KN8Y") + "&LAND=*&Tid=" + ",".join(map(str, YEARS))))
monthly = read(fetch("kn8mest.csv", BASE.format(t="KN8MEST") + "&LAND=TOT&DATAKILDE=TOT&Tid=*"))
pop = pd.read_csv(fetch("pop.csv", "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"))

tot = annual[annual.LAND == "Total"]


def series(df, code, d, u, times):
    s = df[(df.code == code) & (df.dir == d) & (df.unit == u)].set_index("TID").INDHOLD
    return [None if t not in s.index or pd.isna(s[t]) else float(s[t]) for t in times]


items = []
for iid, code, label, short in ITEMS:
    it = dict(id=iid, cn=code, name=label, short=short)
    for d in ("exp", "imp"):
        for u in ("dkk", "pcs", "kg"):
            it[f"{d}_{u}"] = series(tot, code, d, u, YEARS)
    items.append(it)

# --- destinations of Christmas trees (CN 06042020 exports) with population
ALIAS = {"France and Monaco": "France", "Czech Republic": "Czechia", "Russia": "Russian Federation",
         "Slovakia": "Slovak Republic", "Hongkong": "Hong Kong SAR, China", "Kyrgyzstan": "Kyrgyz Republic",
         "Vietnam": "Viet Nam", "Turkey": "Turkiye"}
popy = pop[pop.Year <= 2025].sort_values("Year").groupby("Country Name").last()["Value"].to_dict()
tr = annual[(annual.code == "06042020") & (annual.dir == "exp") & (annual.LAND != "Total")]
countries = []
for land, g in tr.groupby("LAND"):
    p = g[g.unit == "pcs"].set_index("TID").INDHOLD; k = g[g.unit == "dkk"].set_index("TID").INDHOLD
    pcs = [float(p.get(y, 0) or 0) if not pd.isna(p.get(y, 0)) else 0.0 for y in YEARS]
    if sum(pcs) < 20000:
        continue
    dkk = [float(k.get(y, 0)) if not pd.isna(k.get(y, 0)) else 0.0 for y in YEARS]
    population = popy.get(ALIAS.get(land, land))
    countries.append(dict(name=land, pop=population, pcs=pcs, dkk=dkk))
missing = [c["name"] for c in countries if not c["pop"]]
print("no population for:", missing)
countries.sort(key=lambda c: -c["pcs"][-1])

# --- monthly totals
months = sorted(monthly.TID.unique())
mon = dict(months=months, items={})
for iid, code, *_ in ITEMS:
    mon["items"][iid] = {f"{d}_{u}": series(monthly, code, d, u, months) for d in ("exp", "imp") for u in ("dkk", "pcs")}

dk_pop = float(pop[(pop["Country Name"] == "Denmark") & (pop.Year == 2025)].Value.iloc[0])
out = dict(years=YEARS, items=items, countries=countries, monthly=mon, dk_pop=dk_pop,
           source="Statistics Denmark StatBank KN8Y, KN8MEST; World Bank population via datasets/population")
with open(os.path.join(OUT, "trade.json"), "w") as f:
    json.dump(out, f, separators=(",", ":"))
print("written", os.path.getsize(os.path.join(OUT, "trade.json")) // 1024, "KB;", len(countries), "countries; months", months[0], months[-1])

# sanity: headline
i = len(YEARS) - 1
e = sum(it["exp_dkk"][i] for it in items); m = sum(it["imp_dkk"][i] for it in items)
print(f"2025 exports {e/1e6:.0f} mio, imports {m/1e6:.0f} mio, net {(e-m)/1e6:+.0f} mio")
