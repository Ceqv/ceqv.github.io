"""Risalamande almond model: exact/analytic probabilities + explicit-cell Monte Carlo.

Run:  python3 analysis/build.py   ->  writes data/*.json

Model (all assumptions are adjustable in the dashboard):
  * The bowl holds V cells (spoonfuls), ordered by depth (0 = top).  One almond sits in one cell.
    Depth u = U^(1/(1+a)); a = 0 is uniform, a > 0 means the almond sinks toward the bottom.
  * n guests serve in turn.  Round 0 everybody serves; in each of R extra rounds ("seconds")
    a guest comes back with probability p2 (you: always, if your strategy is "go for seconds").
  * Serving size: others take `so` +/- jitter spoons; you take `sy` (big-first: 2*sy on your 1st).
  * Scoop style: others scoop from the top with prob `lazy`, else a random stir-and-scoop;
    "dig deep" takes the deepest remaining cells.
  * If the bowl runs dry the later guests get less (or nothing).  The finder is whoever's
    serving contains the almond's cell; if nobody, it stays in the bowl.
"""
import json, random, pathlib, math
import numpy as np

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
STRATS = ["baseline", "big_first", "seconds", "dig_deep"]


def simulate(rnd, n, V, seat, sy, strat, R, a, lazy, so, jitter=1, p2=0.5):
    """One game with an explicit list of remaining cells. Returns (winner_seat or -1, serving_no)."""
    almond = min(V - 1, int(rnd.random() ** (1.0 / (1.0 + a)) * V))
    remaining = list(range(V))
    count = 0
    for rnd_no in range(R + 1):
        for g in range(n):
            you = g == seat
            if rnd_no > 0:
                if you and strat == "seconds":
                    pass
                elif rnd.random() >= p2:
                    continue
            if you:
                size = sy * 2 if (strat == "big_first" and rnd_no == 0) else sy
                mode = "deep" if strat == "dig_deep" else "rand"
            else:
                size = max(1, so + (rnd.randint(-jitter, jitter) if jitter else 0))
                mode = "top" if rnd.random() < lazy else "rand"
            if not remaining:
                return -1, 0
            k = min(size, len(remaining))
            if mode == "top":
                taken, remaining = remaining[:k], remaining[k:]
            elif mode == "deep":
                taken, remaining = remaining[-k:], remaining[:-k]
            else:
                idx = set(rnd.sample(range(len(remaining)), k))
                taken = [remaining[i] for i in idx]
                remaining = [c for i, c in enumerate(remaining) if i not in idx]
            count += 1
            if almond in taken:
                return g, count
    return -1, 0


def mc(n_games, seed, **kw):
    rnd = random.Random(seed)
    wins = np.zeros(kw["n"]); found_at = []
    lost = 0
    for _ in range(n_games):
        w, c = simulate(rnd, **kw)
        if w < 0: lost += 1
        else: wins[w] += 1; found_at.append(c)
    return wins / n_games, lost / n_games, float(np.mean(found_at)) if found_at else float("nan")


def cdf_mass(c0, c1, V, a):
    """P(almond cell in [c0, c1)) for sink parameter a."""
    f = lambda c: (c / V) ** (1 + a)
    return f(c1) - f(c0)


def analytic_schedule(n, V, schedule, a):
    """schedule: list of (guest, size, mode). Returns win prob per guest."""
    win = np.zeros(n)
    modes = {m for _, _, m in schedule}
    if "rand" in modes:
        assert a == 0 and modes == {"rand"}, "rand scoops only exact for uniform almond & all-random"
        left = V
        for g, s, _ in schedule:
            k = min(s, left); win[g] += k / V; left -= k
        return win
    lo, hi = 0, V
    for g, s, m in schedule:
        k = min(s, hi - lo)
        if m == "top": win[g] += cdf_mass(lo, lo + k, V, a); lo += k
        else:          win[g] += cdf_mass(hi - k, hi, V, a); hi -= k
    return win


def schedule(n, rounds, size, mode_fn, seats_second=None, you=None, you_size=None, you_mode=None):
    s = []
    for r in range(rounds + 1):
        for g in range(n):
            sz = you_size if g == you else size
            md = you_mode if g == you else mode_fn
            s.append((g, sz, md))
    return s


def validation():
    rows = []
    cases = [
        ("Uniform, random scoops, everyone 3 spoons, bowl 40, n=8, no seconds", dict(n=8, V=40, R=0, a=0.0),
         "rand"), 
        ("Uniform, bowl too small: n=10, 4 spoons each, bowl 30 (last seats starve)", dict(n=10, V=30, R=0, a=0.0, so=4), "rand"),
        ("Uniform, 1 round of seconds for all, bowl 36, n=6, 3 spoons", dict(n=6, V=36, R=1, a=0.0, so=3), "rand"),
        ("Sinking almond a=2, everyone scoops from the top (lazy=1), n=6, 3 spoons, bowl 30", dict(n=6, V=30, R=0, a=2.0, so=3), "top"),
        ("Sinking almond a=2, others lazy, YOU dig deep at seat 3 (4 spoons), n=6, bowl 30", dict(n=6, V=30, R=0, a=2.0, so=3), "deep"),
    ]
    for title, p, kind in cases:
        n, V, R, a = p["n"], p["V"], p["R"], p["a"]
        so = p.get("so", 3)
        you = 2
        if kind == "rand":
            sched = schedule(n, R, so, "rand", you=None)
            lazy, strat = 0.0, "baseline"
        elif kind == "top":
            sched = schedule(n, R, so, "top", you=None); lazy, strat = 1.0, "baseline"
        else:
            sched = schedule(n, R, so, "top", you=you, you_size=4, you_mode="deep"); lazy, strat = 1.0, "dig_deep"
        ex = analytic_schedule(n, V, sched, a)
        # MC: in the MC, "baseline" seconds need p2=1 -> deterministic schedule
        kw = dict(n=n, V=V, seat=(you if kind == "deep" else -1), sy=(4 if kind == "deep" else so), strat=strat, R=R, a=a, lazy=lazy, so=so, jitter=0, p2=1.0)
        w, lost, _ = mc(40000, 7, **kw)
        diff = float(np.max(np.abs(w - ex)))
        rows.append(dict(case=title, exact=[round(float(x), 4) for x in ex], mc=[round(float(x), 4) for x in w], max_abs_diff=round(diff, 4)))
    return rows


def tables():
    base = dict(n=8, V=40, a=0.0, lazy=0.5, so=3, R=1)
    out = {"defaults": dict(base, sy=3), "games_per_cell": 6000}
    # 1. win by seat per strategy (you at each seat)
    by_seat = {}
    for st in STRATS:
        by_seat[st] = []
        for seat in range(base["n"]):
            w, lost, c = mc(6000, 100 + seat, seat=seat, sy=3, strat=st, **base)
            by_seat[st].append(round(float(w[seat]), 4))
    out["by_seat"] = by_seat
    # 2. strategy comparison at seat 4 for sinking almond levels
    comp = {}
    for a in [0.0, 1.0, 2.0]:
        comp[str(a)] = {}
        for st in STRATS:
            b = dict(base, a=a)
            w, lost, c = mc(6000, 55, seat=3, sy=3, strat=st, **b)
            comp[str(a)][st] = round(float(w[3]), 4)
    out["strategy_by_sink"] = comp
    # 3. win vs serving size (baseline)
    out["by_size"] = {str(s): round(float(mc(6000, 9, seat=3, sy=s, strat="baseline", **base)[0][3]), 4) for s in range(1, 9)}
    return out


if __name__ == "__main__":
    val = validation()
    for r in val: print(f"{r['max_abs_diff']:.4f}  {r['case']}")
    assert all(r["max_abs_diff"] < 0.012 for r in val), "MC and analytic disagree"
    tab = tables()
    (OUT / "validation.json").write_text(json.dumps(val, indent=1))
    (OUT / "strategy_tables.json").write_text(json.dumps(tab, indent=1))
    print("by_seat", tab["by_seat"]); print("sink", tab["strategy_by_sink"]); print("size", tab["by_size"])
    # real data: risalamande basket from Statistics Denmark CPI (data/prices.json), see prices.py
    import prices
    out = prices.build()
    (OUT / "prices.json").write_text(json.dumps(out, separators=(",", ":")))
    print("prices.json written:", out["table"], out["months"][0], "-", out["months"][-1])
