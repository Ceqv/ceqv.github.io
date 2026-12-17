"""Pakkeleg (Danish Christmas gift dice game): Monte Carlo + Markov-chain check.

Run:  python3 analysis/build.py   ->  data/results.json

Rules modelled
  Phase 1: players roll in seat order. A "take" event takes one gift from the middle pile. Ends when the pile is empty.
  Phase 2: a timer of M minutes at `sec` seconds per roll (rolls = floor(60*M/sec)); a take event steals a gift
           from another player (random holder, or the richest holder).
Variants
  six      : one die; a six is a take.
  give1    : one die; six = take, one = hand one of your gifts to the player on your left (if you have any).
  double   : two dice; any double is a take, a double-six takes two.
"""
import json, math, pathlib, random
import numpy as np

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
VARIANTS = ["six", "give1", "double"]


def gini(x):
    x = np.sort(np.asarray(x, float)); n = len(x); s = x.sum()
    if s == 0: return 0.0
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * s))


def roll_effect(variant, rnd):
    """returns (takes, give) for one roll"""
    if variant == "six":
        return (1 if rnd.randint(1, 6) == 6 else 0), 0
    if variant == "give1":
        d = rnd.randint(1, 6)
        return (1 if d == 6 else 0), (1 if d == 1 else 0)
    a, b = rnd.randint(1, 6), rnd.randint(1, 6)
    return (0 if a != b else (2 if a == 6 else 1)), 0


def steal(g, p, k, target, rnd):
    for _ in range(k):
        holders = [q for q in range(len(g)) if q != p and g[q] > 0]
        if not holders: return
        if target == "richest":
            m = max(g[q] for q in holders); holders = [q for q in holders if g[q] == m]
        q = rnd.choice(holders); g[q] -= 1; g[p] += 1


def play(n, G, phase2_rolls, variant, target, rnd, checkpoints=()):
    g = [0] * n; pile = G; t = 0
    while pile > 0:
        p = t % n; t += 1
        take, give = roll_effect(variant, rnd)
        k = min(take, pile)
        g[p] += k; pile -= k
        if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
    p1 = t
    snaps = {}
    for r in range(phase2_rolls + 1):
        if r in checkpoints: snaps[r] = sum(1 for x in g if x == 0)
        if r == phase2_rolls: break
        p = t % n; t += 1
        take, give = roll_effect(variant, rnd)
        if take: steal(g, p, take, target, rnd)
        if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
    return p1, t, g, snaps


def markov_phase1(variant, G):
    """Exact expected number of rolls to empty a pile of G gifts. State = gifts left."""
    q1 = 1 / 6 if variant != "double" else 5 / 36      # prob of taking 1
    q2 = 0.0 if variant != "double" else 1 / 36        # prob of taking 2
    E = [0.0] * (G + 1)
    for g in range(1, G + 1):
        a = q1 + (q2 if g >= 2 else 0)
        # E[g] = 1 + (1-q1-q2')E[g] + q1 E[g-1] + q2' E[g-2]; with q2' = q2 if g>=2 else 0, and when g==1 a double-six takes 1
        q1g = q1 + (q2 if g == 1 else 0)
        q2g = q2 if g >= 2 else 0
        stay = 1 - q1g - q2g
        E[g] = (1 + q1g * E[g - 1] + (q2g * E[g - 2] if g >= 2 else 0)) / (1 - stay)
    return E[G]


def study_games(n, G, minutes, sec, variant, target, games, seed):
    """Main study: the game is played to the full phase-2 length; checkpoints give P(zero) at shorter timers."""
    rnd = random.Random(seed)
    rpm = 60 / sec
    p2 = int(minutes * 60 // sec)
    maxp2 = int(20 * rpm)
    cps = {int(m * rpm): m for m in range(0, 21)}
    p1s, ginis, mx, zany = [], [], [], []
    zpl = []; seat = np.zeros(n); zmin = np.zeros(21)
    for _ in range(games):
        g = [0] * n; pile = G; t = 0
        while pile > 0:
            p = t % n; t += 1
            take, give = roll_effect(variant, rnd)
            k = min(take, pile); g[p] += k; pile -= k
            if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
        p1s.append(t)
        for r in range(maxp2 + 1):
            if r in cps: zmin[cps[r]] += sum(1 for x in g if x == 0) / n
            if r == p2:
                fin = list(g)
            if r == maxp2: break
            p = t % n; t += 1
            take, give = roll_effect(variant, rnd)
            if take: steal(g, p, take, target, rnd)
            if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
        zpl.append(sum(1 for x in fin if x == 0) / n)
        zany.append(1 if 0 in fin else 0)
        ginis.append(gini(fin)); mx.append(max(fin)); seat += np.array(fin)
    p1 = np.array(p1s)
    return dict(
        p1_mean_rolls=float(p1.mean()), p1_sd_rolls=float(p1.std()), p1_mean_minutes=float(p1.mean() * sec / 60),
        total_mean_minutes=float((p1.mean() + p2) * sec / 60),
        p_zero_player=float(np.mean(zpl)), p_any_zero=float(np.mean(zany)),
        e_max=float(np.mean(mx)), gini=float(np.mean(ginis)),
        seat_mean_gifts=[round(float(x), 3) for x in seat / games],
        p_zero_by_minute=[round(float(x / games), 4) for x in zmin],
        p1_hist=np.bincount(p1, minlength=1).tolist()[:400],
    )


if __name__ == "__main__":
    cfg = dict(n=5, G=10, minutes=8, sec=10, target="random")
    GAMES = 6000
    res = {"config": cfg, "games": GAMES, "variants": {}, "markov": {}}
    for i, v in enumerate(VARIANTS):
        r = study_games(cfg["n"], cfg["G"], cfg["minutes"], cfg["sec"], v, cfg["target"], GAMES, 11 + i)
        r["markov_p1_rolls"] = markov_phase1(v, cfg["G"])
        res["variants"][v] = r
        print(f"{v:7s} P1 MC {r['p1_mean_rolls']:.1f} vs Markov {r['markov_p1_rolls']:.1f}  gini {r['gini']:.3f}  P0 {r['p_zero_player']:.3f}  Emax {r['e_max']:.2f}")
    # per-gift-count Markov table
    res["markov"] = {v: {str(G): round(markov_phase1(v, G), 3) for G in range(1, 31)} for v in VARIANTS}
    assert abs(res["markov"]["six"]["10"] - 60) < 1e-9
    for v in VARIANTS:
        r = res["variants"][v]
        assert abs(r["p1_mean_rolls"] - r["markov_p1_rolls"]) < 0.04 * r["markov_p1_rolls"], v
    # steal-target sensitivity
    res["target"] = {t: study_games(5, 10, 8, 10, "six", t, 3000, 99)["gini"] for t in ["random", "richest"]}
    print("steal target gini", res["target"])
    # players sweep for P(zero) six variant
    res["players_sweep"] = {str(n): round(study_games(n, 10, 8, 10, "six", "random", 1500, 5)["p_zero_player"], 4) for n in [3, 4, 5, 6, 8, 10]}
    print(res["players_sweep"])
    import tournament; (OUT / "tournament.json").write_text(json.dumps(tournament.run(), separators=(",", ":")))
    (OUT / "results.json").write_text(json.dumps(res))
