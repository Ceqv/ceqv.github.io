"""Julefrokost plate optimizer: MILP (scipy.optimize.milp) + Pareto frontier + validation grid.

Run:  python3 analysis/build.py   ->  data/dishes.json, data/milp_grid.json, data/pareto.json

Model.  Binary variable y[i,k] = 1 if portion k (k=1..3) of dish i is on the plate.
  maximise  sum score_i * MULT[k] * y[i,k]
  score_i = wT*tradition_i + wP*min(10, protein_i/2.5) + wC*max(0, 10*(1 - price_i/45))
  s.t.  kcal <= K,  price <= B,  protein >= Pmin,  alcoholic portions <= maxDrinks,
        a herring portion (sild or karrysild) >= 1,  risalamande >= 1,  cherry sauce portions <= risalamande portions.
Because MULT is decreasing, portion k+1 is never chosen before portion k.
"""
import json, pathlib, itertools
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from dishes import DISHES, MULT, MAXP, COURSES

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
IDX = {d["id"]: i for i, d in enumerate(DISHES)}
N = len(DISHES)


def score(d, w):
    wT, wP, wC = w
    return wT * d["tradition"] + wP * min(10, d["protein_g"] / 2.5) + wC * max(0, 10 * (1 - d["price_dkk"] / 45))


def solve(K, B, w, pmin=30, max_drinks=3, price_min_obj=None, fest_min=None):
    """Returns dict(counts, kcal, cost, protein, festivity) or None if infeasible.
    If price_min_obj is True: minimise cost subject to festivity >= fest_min (used for the Pareto frontier)."""
    nv = N * MAXP
    var = lambda i, k: i * MAXP + k
    sc = np.array([score(DISHES[i], w) * MULT[k] for i in range(N) for k in range(MAXP)])
    col = lambda key: np.array([DISHES[i][key] for i in range(N) for k in range(MAXP)], float)
    kcal, price, prot, alc = col("kcal"), col("price_dkk"), col("protein_g"), col("alcohol")
    rows, lo, hi = [], [], []
    rows.append(kcal); lo.append(-np.inf); hi.append(K)
    rows.append(price); lo.append(-np.inf); hi.append(B)
    rows.append(prot); lo.append(pmin); hi.append(np.inf)
    rows.append(alc); lo.append(-np.inf); hi.append(max_drinks)
    h = np.zeros(nv); h[var(IDX["sild"], 0)] = 1; h[var(IDX["karrysild"], 0)] = 1
    rows.append(h); lo.append(1); hi.append(np.inf)
    r = np.zeros(nv); r[var(IDX["risalamande"], 0)] = 1
    rows.append(r); lo.append(1); hi.append(1)
    # cherry sauce only comes with risalamande: portions of sauce <= portions of risalamande
    q = np.zeros(nv)
    for k in range(MAXP): q[var(IDX["kirsebaer"], k)] = 1; q[var(IDX["risalamande"], k)] = -1
    rows.append(q); lo.append(-np.inf); hi.append(0)
    if price_min_obj:
        rows.append(sc); lo.append(fest_min); hi.append(np.inf)
        c = price.copy() + 1e-4 * kcal
    else:
        c = -sc
    res = milp(c, constraints=LinearConstraint(np.array(rows), lo, hi), integrality=np.ones(nv), bounds=Bounds(0, 1))
    if not res.success: return None
    y = np.round(res.x).astype(int)
    counts = [int(sum(y[var(i, k)] for k in range(MAXP))) for i in range(N)]
    tot = lambda key: float(sum(c_ * DISHES[i][key] for i, c_ in enumerate(counts)))
    fest = float(sum(sum(score(DISHES[i], w) * MULT[k] for k in range(counts[i])) for i in range(N)))
    return dict(counts=counts, kcal=tot("kcal"), cost=tot("price_dkk"), protein=tot("protein_g"), festivity=fest)


PROFILES = {"tradition": (9, 2, 1), "protein": (3, 9, 2), "thrifty": (3, 2, 9), "balanced": (6, 4, 4)}

if __name__ == "__main__":
    (OUT / "dishes.json").write_text(json.dumps(dict(
        label="Curated approximations", mult=MULT, max_portions=MAXP, courses=COURSES, dishes=DISHES,
        note="Rounded estimates per typical serving; reference style Frida (DTU Fodevareinstituttet); prices approximate supermarket cost in DKK for home cooking."), indent=0))
    grid = []
    for K, B, (pn, w), md in itertools.product([1200, 1600, 2000, 2400, 3000], [60, 100, 150, 220, 350], PROFILES.items(), [0, 2, 4]):
        s = solve(K, B, w, 30, md)
        grid.append(dict(K=K, B=B, profile=pn, w=list(w), drinks=md, pmin=30, sol=s))
    feas = [g for g in grid if g["sol"]]
    print("grid scenarios", len(grid), "feasible", len(feas))
    (OUT / "milp_grid.json").write_text(json.dumps(grid))
    # Pareto frontier: min cost for festivity >= F (default weights 6/4/4, kcal <= 3500, protein >= 30, drinks <= 3)
    w0 = (6, 4, 4)
    fmax = solve(3500, 1000, w0, 30, 3)["festivity"]
    pts = []
    for F in np.linspace(0.15 * fmax, fmax, 40):
        s = solve(3500, 1000, w0, 30, 3, price_min_obj=True, fest_min=float(F))
        if s: pts.append(dict(F=round(float(F), 1), **{k: v for k, v in s.items() if k != "festivity"}, festivity=round(s["festivity"], 1)))
    # keep only non-dominated (cost, kcal, -festivity)
    keep = [p for p in pts if not any(q is not p and q["cost"] <= p["cost"] and q["kcal"] <= p["kcal"] and q["festivity"] >= p["festivity"] and (q["cost"], q["kcal"], -q["festivity"]) != (p["cost"], p["kcal"], -p["festivity"]) for q in pts)]
    (OUT / "pareto.json").write_text(json.dumps(dict(weights=list(w0), constraints=dict(kcal_max=3500, protein_min=30, drinks_max=3), fmax=round(fmax, 1), points=keep)))
    print("pareto points", len(keep), "fmax", round(fmax, 1))
    import prices                      # real CPI data (Statistics Denmark PRIS01) -> data/prices.json
    (OUT / "prices.json").write_text(json.dumps(prices.build(), separators=(",", ":")))
    import yearly; (OUT / "yearly.json").write_text(json.dumps(yearly.run(), separators=(",", ":")))
    ex = solve(2200, 250, (6, 4, 4), 40, 3)
    print({DISHES[i]["id"]: c for i, c in enumerate(ex["counts"]) if c}, {k: round(v) for k, v in ex.items() if k != "counts"})
