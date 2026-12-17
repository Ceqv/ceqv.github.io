"""Re-solve the optimal julefrokost plate at every December price vector (2008-2026).

Run:  python3 yearly.py  ->  data/yearly.json   (also called by build.py)

For each year the curated 2025-level dish prices are scaled by index(year)/index(Dec 2025) of the dish's CPI category
(data/prices.json), then the exact MILP from build.py is solved. Prices enter the budget AND the 'cheap' term of the
festivity score, so the optimum can change even when the budget is slack. Two scenarios are solved:
  default: 2,200 kcal, 250 kr., weights 6/4/4, 40 g protein, 3 drinks (the dashboard default)
  tight:   2,200 kcal, 110 kr., same weights (price-constrained guest)
  thrifty: 2,200 kcal, 250 kr., weights tradition 3 / protein 2 / cheap 9 (price-driven taste)
"""
import json, pathlib, copy
import build
from dishes import DISHES

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
SCEN = {"default": dict(K=2200, B=250, w=(6, 4, 4), pmin=40, drinks=3),
        "tight": dict(K=2200, B=110, w=(6, 4, 4), pmin=40, drinks=3),
        "thrifty": dict(K=2200, B=250, w=(3, 2, 9), pmin=40, drinks=3)}


def run():
    pr = json.loads((OUT / "prices.json").read_text())
    M = pr["months"]; iB = M.index(pr["base_month"]); first = M.index(pr["first_detail_month"])
    base = copy.deepcopy(DISHES)
    ids = [d["id"] for d in base]
    out = dict(scenarios={k: dict(v, w=list(v["w"])) for k, v in SCEN.items()}, ids=ids, names={d["id"]: d["da"] for d in base},
               courses={d["id"]: d["course"] for d in base}, years=[], labels=[], cpi=[], solutions={k: [] for k in SCEN})
    for j in range(first, len(M)):
        for d, b in zip(DISHES, base):
            c = pr["categories"][pr["dish_category"][b["id"]]]["idx"]
            d["price_dkk"] = b["price_dkk"] * c[j] / c[iB]
        out["years"].append(M[j]); out["labels"].append(pr["labels"][j]); out["cpi"].append(pr["cpi"][j])
        for k, s in SCEN.items():
            r = build.solve(s["K"], s["B"], s["w"], s["pmin"], s["drinks"])
            out["solutions"][k].append(None if r is None else dict(counts=r["counts"], cost=round(r["cost"], 2), kcal=round(r["kcal"]), protein=round(r["protein"]), festivity=round(r["festivity"], 2)))
    for d, b in zip(DISHES, base): d["price_dkk"] = b["price_dkk"]
    return out


if __name__ == "__main__":
    o = run()
    (OUT / "yearly.json").write_text(json.dumps(o, separators=(",", ":")))
    for k in SCEN:
        S = o["solutions"][k]; prev = None
        print("scenario", k)
        for lab, s in zip(o["labels"], S):
            cur = {i: c for i, c in zip(o["ids"], s["counts"]) if c} if s else {}
            ch = "" if prev is None else "  +" + ",".join(sorted(set(cur) - set(prev))) + " -" + ",".join(sorted(set(prev) - set(cur)))
            print(f"{lab:11s} cost {s['cost'] if s else None} fest {s['festivity'] if s else None}{ch}"); prev = cur
