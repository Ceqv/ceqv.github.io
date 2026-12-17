"""Would a Copenhagen flat have beaten Danish stocks?  Build data/flat.json.

Sources (Statistics Denmark StatBank API, cached in .cache/):
  EJ56   Price index for sold owner-occupied flats / one-family houses / weekend cottages,
         by area, quarterly 1992Q1-2026Q2 (1992Q1 values are the published index, not rebased)
  MPK13  OMXC all-share PRICE index (end-1995 = 100), monthly 1996M01-
  PRIS113 + PRIS01  Consumer price index, monthly (PRIS113 to 2025M12, PRIS01 chained on after)

Run:  python3 analysis/build.py
"""
import io, json, re, sys, urllib.request
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data/{t}/CSV?lang=en&{q}"
JOBS = {
    "ej56.csv": ("EJ56", "OMR%C3%85DE=*&EJENDOMSKATE=0111,0801,2103&TAL=100&Tid=*"),
    "mpk13.csv": ("MPK13", "TYPE=10&Tid=*"),
    "pris113.csv": ("PRIS113", "Tid=*"),
    "pris01.csv": ("PRIS01", "VAREGR=000000&ENHED=100&Tid=*"),
}

def get(name):
    f = CACHE / name
    if not f.exists():
        t, q = JOBS[name]
        with urllib.request.urlopen(API.format(t=t, q=q), timeout=60) as r:
            f.write_bytes(r.read())
    return pd.read_csv(f, sep=";", encoding="utf-8-sig", na_values=[".."])

def qlabel(m):  # "2024M05" -> "2024Q2"
    y, mm = m.split("M"); return f"{y}Q{(int(mm) - 1) // 3 + 1}"

# ---- property ----
ej = get("ej56.csv")
quarters = sorted(ej["TID"].unique())
TYPES = {"Owner-occupied flats, total": "flat", "One-family houses": "house", "Weekend cottages": "cottage"}
prop = {}
for (area, typ), g in ej.groupby(["OMRÅDE", "EJENDOMSKATE"]):
    s = g.set_index("TID")["INDHOLD"].reindex(quarters)
    name = area.replace("Province ", "").replace("Region ", "Region ") if area.startswith("Province") else area
    prop.setdefault(name, {})[TYPES[typ]] = [None if pd.isna(v) else round(float(v), 1) for v in s]

# ---- stocks: end-of-quarter month ----
mp = get("mpk13.csv").set_index("TID")["INDHOLD"]
stock = [float(mp[f"{q[:4]}M{int(q[-1]) * 3:02d}"]) if f"{q[:4]}M{int(q[-1]) * 3:02d}" in mp.index else None for q in quarters]

# ---- CPI: PRIS113 (2015=100-ish) chained forward with PRIS01 growth after 2025M12 ----
c1 = get("pris113.csv").set_index("TID")["INDHOLD"]
c2 = get("pris01.csv").set_index("TID")["INDHOLD"]
cpi = c1.to_dict()
link = c1["2025M12"] / c2["2025M12"]
for m, v in c2.items():
    if m > "2025M12": cpi[m] = v * link
qc = {}
for m, v in cpi.items(): qc.setdefault(qlabel(m), []).append(v)
cpi_q = [round(sum(qc[q]) / len(qc[q]), 2) if q in qc and len(qc[q]) == 3 else None for q in quarters]

out = {"quarters": quarters, "stock": stock, "cpi": cpi_q, "prop": prop}
(OUT / "flat.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))

# ---- reference numbers quoted on the page (unlevered, price only) ----
i0, i1 = quarters.index("1996Q1"), len(quarters) - 1
def real_mult(series):
    return series[i1] / series[i0] / (cpi_q[i1] / cpi_q[i0])
ref = {"window": [quarters[i0], quarters[i1]],
       "omxc_real": real_mult(stock),
       "cph_flat_real": real_mult(prop["Byen København"]["flat"]),
       "cph_flat_nominal_since_1992": prop["Byen København"]["flat"][i1] / prop["Byen København"]["flat"][0]}
(OUT / "reference.json").write_text(json.dumps(ref, indent=1))
print(json.dumps(ref, indent=1)); print("bytes", (OUT / "flat.json").stat().st_size)
