"""Thief-strategy tournament for pakkeleg.

Run:  python3 tournament.py  ->  data/tournament.json   (also called by build.py)

Every player follows a victim-choice POLICY whenever their dice say "steal":
  richest  : steal from the richest other holder (ties random)
  random   : a random other holder
  poorest  : the poorest other player who still holds a gift
  revenge  : whoever last stole from me (if they still hold a gift), otherwise random
  neighbor : the next player clockwise who holds a gift
Payoff matrix cell (row r, column c): mean final gifts of ONE player using r at a table where the other n-1 use c
(the focal seat is random). Diagonal cells are all-same tables, so they equal the fair share G/n by symmetry.
A policy c is an evolutionarily stable strategy (ESS) if no row policy does strictly better against a field of c
(payoff(r,c) < payoff(c,c) for all r != c); we call a deviation "significant" if it beats the fair share by > 2 standard errors.
"""
import json, pathlib, random, math
import numpy as np
from build import roll_effect, gini

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
POLICIES = ["richest", "random", "poorest", "revenge", "neighbor"]


def pick(pol, g, p, last, rnd):
    n = len(g)
    holders = [q for q in range(n) if q != p and g[q] > 0]
    if not holders: return -1
    if pol == "richest":
        m = max(g[q] for q in holders); holders = [q for q in holders if g[q] == m]
    elif pol == "poorest":
        m = min(g[q] for q in holders); holders = [q for q in holders if g[q] == m]
    elif pol == "revenge":
        if last[p] in holders: return last[p]
    elif pol == "neighbor":
        for d in range(1, n):
            if g[(p + d) % n] > 0: return (p + d) % n
    return rnd.choice(holders)


def play(n, G, p2, variant, pols, rnd):
    g = [0] * n; last = [-1] * n; pile = G; t = 0
    while pile > 0:
        p = t % n; t += 1
        take, give = roll_effect(variant, rnd)
        k = min(take, pile); g[p] += k; pile -= k
        if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
    for _ in range(p2):
        p = t % n; t += 1
        take, give = roll_effect(variant, rnd)
        for _ in range(take):
            q = pick(pols[p], g, p, last, rnd)
            if q < 0: break
            g[q] -= 1; g[p] += 1; last[q] = p
        if give and g[p] > 0: g[p] -= 1; g[(p + 1) % n] += 1
    return g


def run(n=5, G=10, minutes=8, sec=10, variant="six", games=30000, seed=2024):
    p2 = int(minutes * 60 // sec); rnd = random.Random(seed); P = len(POLICIES)
    mean = np.zeros((P, P)); se = np.zeros((P, P)); pz = np.zeros((P, P)); gin = np.zeros(P); gpz = np.zeros(P)
    for ci, c in enumerate(POLICIES):
        # all-c table: Gini and P(zero)
        gs, zs = [], []
        for _ in range(games):
            f = play(n, G, p2, variant, [c] * n, rnd); gs.append(gini(f)); zs.append(sum(1 for x in f if x == 0) / n)
        gin[ci] = np.mean(gs); gpz[ci] = np.mean(zs)
        for ri, r in enumerate(POLICIES):
            if ri == ci:
                mean[ri, ci] = G / n; pz[ri, ci] = gpz[ci]; se[ri, ci] = 0; continue
            x = []; z = []
            for _ in range(games):
                s = rnd.randrange(n); pols = [c] * n; pols[s] = r
                f = play(n, G, p2, variant, pols, rnd); x.append(f[s]); z.append(1 if f[s] == 0 else 0)
            mean[ri, ci] = np.mean(x); se[ri, ci] = np.std(x) / math.sqrt(games); pz[ri, ci] = np.mean(z)
    fair = G / n
    br = [POLICIES[int(np.argmax(mean[:, ci]))] for ci in range(P)]
    ess = []
    for ci, c in enumerate(POLICIES):
        better = [POLICIES[ri] for ri in range(P) if ri != ci and mean[ri, ci] > fair - 1e-9 and (mean[ri, ci] - fair) > 2 * se[ri, ci]]
        ess.append(dict(policy=c, invaders=better, stable=not better))
    return dict(config=dict(n=n, G=G, minutes=minutes, sec=sec, variant=variant, games=games), policies=POLICIES, fair=fair,
                mean=mean.round(4).tolist(), se=se.round(4).tolist(), p_zero=pz.round(4).tolist(), gini_all=gin.round(4).tolist(),
                p_zero_all=gpz.round(4).tolist(), best_response=br, ess=ess)


if __name__ == "__main__":
    r = run()
    (OUT / "tournament.json").write_text(json.dumps(r, separators=(",", ":")))
    print("fair", r["fair"])
    for ri, row in zip(POLICIES, r["mean"]): print(f"{ri:9s}", " ".join(f"{x:6.3f}" for x in row))
    print("gini all-same", dict(zip(POLICIES, r["gini_all"]))); print("pzero all-same", dict(zip(POLICIES, r["p_zero_all"])))
    print("best response vs column", dict(zip(POLICIES, r["best_response"]))); print(r["ess"])
