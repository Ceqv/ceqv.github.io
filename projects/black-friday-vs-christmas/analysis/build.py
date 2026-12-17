"""Black Friday vs Christmas: monthly retail sales by shop type (Statistics Denmark DETA212A).
Run: python3 analysis/build.py  ->  data/bf.json

Source: https://api.statbank.dk/v1/data/DETA212A/CSV  (retail trade indices, not seasonally adjusted,
INDEKSTYPE VAERDI = value (nominal), MAENGDE = quantity/volume), 2015M01 onward.
For every complete calendar year (2015-2025) each month is divided by that year's 12-month mean, so 1.00 = a normal month.
Partial years (2026) are left out because an annual mean needs 12 months.
"""
import csv, io, json, pathlib, urllib.request
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = ROOT.parent / "data" / "bf.json"
URL = ("https://api.statbank.dk/v1/data/DETA212A/CSV?lang=en&BRANCHEDB25UDVALG=*"
       "&INDEKSTYPE=VAERDI,MAENGDE&Tid=*")
SHORT = {  # display names (G47xxx codes as in the table)
    "G47": "All retail", "G47001": "Supermarkets", "G47002": "Fuel stations",
    "G47003": "Electronics", "G47004": "Household, furniture & DIY",
    "G47005": "Culture & leisure (books, toys)", "G47006": "Clothing & jewellery",
    "G47007": "Pharmacies & personal care", "G47009": "Second-hand & other"}
BASIS = {"Index of values": "value", "Quantity indices": "volume"}

f = CACHE / "deta212a.csv"
if not f.exists():
    f.write_bytes(urllib.request.urlopen(URL, timeout=90).read())
rows = list(csv.reader(io.StringIO(f.read_text(encoding="utf-8-sig")), delimiter=";"))[1:]

raw = {}   # (basis, code, year) -> {month: value}
last = ""
for name, typ, tid, val in rows:
    code = name.split()[0]; y, m = int(tid[:4]), int(tid[5:])
    raw.setdefault((BASIS[typ], code, y), {})[m] = float(val); last = max(last, tid)

years = sorted({y for (_, _, y) in raw if all(len(raw[(b, c, y)]) == 12 for (b, c, yy) in raw if yy == y)})
out = {"years": years, "last_month": last, "shops": [], "basis": {}}
for code, nm in SHORT.items():
    out["shops"].append({"id": code, "name": nm})
for b in ("value", "volume"):
    out["basis"][b] = {}
    for code in SHORT:
        out["basis"][b][code] = {str(y): [round(raw[(b, code, y)][m] / np.mean(list(raw[(b, code, y)].values())), 4) for m in range(1, 13)] for y in years}

# plain-text findings for the README / sanity
for code in ("G47", "G47003", "G47005"):
    m = out["basis"]["value"][code]
    print(SHORT[code], "2015 Nov/Dec", m["2015"][10], m["2015"][11], "| 2025", m["2025"][10], m["2025"][11])
OUT.write_text(json.dumps(out, separators=(",", ":")))
print("wrote", OUT, OUT.stat().st_size, "bytes; years", years[0], "-", years[-1], "; latest month in table", last)
