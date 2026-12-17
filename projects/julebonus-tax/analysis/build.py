"""Julebonus tax: municipal + church tax rates (REAL, Statistics Denmark StatBank table PSKAT) and a reference
implementation of the 2026 Danish income-tax rules used to cross-check the page's JavaScript.
Run: python3 analysis/build.py  ->  data/rates.json

PSKAT: https://api.statbank.dk/v1/data/PSKAT/CSV?lang=en&OMRÅDE=*&SKATPCT=KOM,KIRKE&Tid=*   (2007-2027)
National (state) rules are NOT in StatBank. They are hard-coded as ASSUMPTIONS below (and are editable on the page).
Verify at https://skat.dk/hjaelp/bundskat-mellemskat-topskat-og-toptopskat
"""
import json, pathlib, urllib.request, urllib.parse
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = ROOT.parent / "data" / "rates.json"; OUT.parent.mkdir(exist_ok=True)
URL = "https://api.statbank.dk/v1/data/PSKAT/CSV?lang=en&OMR%C3%85DE=*&SKATPCT=KOM,KIRKE&Tid=*"
DANISH = {"Copenhagen": "København"}

# ---- 2026 national assumptions (editable on the page) -----------------------------------------------
A = dict(year=2026, am=8.0, bund=12.01, mellem=7.5, top=7.5, toptop=5.0,
         mellem_gr=641200, top_gr=777900, toptop_gr=2592700, personfradrag=54100,
         besk_pct=12.75, besk_max=63300, loft_kbm=44.57, loft_all=52.07)

def tax(gross, k, c, a=A):
    """Total income tax on a gross salary (all A-income) in kr., k/c = kommune/church rate in %.
    Simplifications: no jobfradrag, no pension/other deductions, one person, whole year in one kommune."""
    am = a["am"] / 100 * gross
    pi = gross - am
    besk = min(a["besk_pct"] / 100 * pi, a["besk_max"])
    ti = max(0, pi - besk - a["personfradrag"])
    bund = a["bund"] / 100 * max(0, pi - a["personfradrag"])
    kom, kir = k / 100 * ti, c / 100 * ti
    m_eff = max(0, min(a["mellem"], a["loft_kbm"] - k - a["bund"]))           # cap on kommune+bund+mellem
    t_eff = max(0, min(a["top"], a["loft_all"] - k - a["bund"] - m_eff))     # cap incl. topskat
    mel = m_eff / 100 * max(0, pi - a["mellem_gr"])
    top = t_eff / 100 * max(0, pi - a["top_gr"])
    tt = a["toptop"] / 100 * max(0, pi - a["toptop_gr"])
    return dict(am=am, bund=bund, kommune=kom, kirke=kir, hoej=mel + top + tt, total=am + bund + kom + kir + mel + top + tt)

def main():
    f = CACHE / "pskat.csv"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(URL, timeout=60).read())
    d = pd.read_csv(f, sep=";", encoding="utf-8-sig"); d.columns = ["area", "kind", "year", "v"]
    d["kind"] = d.kind.map({"Municipal tax rate": "k", "Church tax rate": "c"})
    nat = d[d.area == "All Denmark"]
    km = d[~d.area.str.startswith("Region") & (d.area != "All Denmark")]
    assert km.area.nunique() == 98, km.area.nunique()
    years = sorted(km.year.unique().tolist())
    kom = []
    for a, g in km.groupby("area"):
        row = {"name": DANISH.get(a, a)}
        for kind in "kc":
            s = g[g.kind == kind].set_index("year").v
            row[kind] = [round(float(s[y]), 2) for y in years]
        kom.append(row)
    kom.sort(key=lambda r: r["name"])
    natd = {kind: [round(float(nat[nat.kind == kind].set_index("year").v[y]), 2) for y in years] for kind in "kc"}
    # reference cases for a parity check against the page's JS
    cases = []
    for sal, bon, nm, ch in [(480000, 20000, "København", 1), (300000, 20000, "Vejle", 0), (700000, 20000, "Vordingborg", 1),
                             (850000, 20000, "Gentofte", 1), (2500000, 50000, "København", 1)]:
        r = next(x for x in kom if x["name"] == nm); i = years.index(2026)
        k, c = r["k"][i], r["c"][i] * ch
        t0, t1 = tax(sal, k, c), tax(sal + bon, k, c)
        cases.append(dict(sal=sal, bonus=bon, kommune=nm, church=ch, keep=round(bon - (t1["total"] - t0["total"]), 2)))
    out = dict(years=years, kom=kom, nat=natd, assumptions=A, ref=cases, source="Statistics Denmark StatBank PSKAT")
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print("wrote", OUT, OUT.stat().st_size, "bytes;", len(kom), "kommuner;", years[0], "-", years[-1])
    for c in cases: print(c)

if __name__ == "__main__":
    main()
