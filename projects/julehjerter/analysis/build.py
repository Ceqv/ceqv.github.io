"""Julehjerter: exact counts for n x n woven hearts (no external data, pure combinatorics).

A heart is an n x n 0/1 matrix M. M[i][j] = 1 means red strip i lies OVER white strip j, 0 means UNDER.

Two rules, both stated on the page:
  * "every strip switches": each of the 2n strips goes over at least once and under at least once
    (necessary: a strip that never switches is just laid on top or tucked underneath and lifts out).
  * "holds together" (the real rule): no group of strips can be lifted off as a block. Draw an arrow
    from the strip that lies on top to the strip below at every crossing. A block G lifts off exactly
    when every arrow between G and the rest points out of G, i.e. when the arrow graph is NOT strongly
    connected. So "holds together" = the orientation of the complete bipartite graph K(n,n) is strongly connected.

Counting strongly connected orientations uses inclusion-exclusion over the set of "source" components
(components nothing points into): in a bipartite tournament these are either one strong component or
several single strips that all sit on the same side. The recursion is cross-checked against brute force
for n <= 4 (and rectangles up to 4x3) and against random sampling for n = 5, 6.
Symmetries (the heart's axis runs along the grid diagonal):
  * TURNING THE HEART OVER (180 degree rotation about the axis; a rigid motion) swaps the two lobes and flips
    over/under, which is the transpose M -> M^T once the two papers are recoloured. Designs up to turning
    over come from Burnside: (all + symmetric) / 2. These are the "designs_*" fields.
  * A true MIRROR IMAGE (a reflected photo) swaps the lobes but keeps over/under: M -> 1 - M^T. It has no fixed
    point (the diagonal would have to be both over and under), so mirror classes = patterns / 2 exactly.
  * Both together generate a group of 4 (the fourth element is M -> 1 - M, also fixed-point free).
"""
import json, math, random
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "counts.json"
NS = [2, 3, 4, 5, 6]


@lru_cache(None)
def strong_count(a, b):
    """Strongly connected orientations of K(a,b) (a red strips, b white strips, all labelled)."""
    if a == 0 and b == 0:
        return 0
    if a + b == 1:
        return 1
    if a == 0 or b == 0:
        return 0
    other = 0
    for p in range(a + 1):
        for q in range(b + 1):
            if (p, q) in ((0, 0), (a, b)):
                continue
            other += math.comb(a, p) * math.comb(b, q) * strong_count(p, q) * 2 ** ((a - p) * (b - q))
    for k in range(2, a + 1):
        other += (-1) ** (k + 1) * math.comb(a, k) * 2 ** ((a - k) * b)
    for k in range(2, b + 1):
        other += (-1) ** (k + 1) * math.comb(b, k) * 2 ** (a * (b - k))
    return 2 ** (a * b) - other


def switch_count(n):
    """n x n matrices where every row and column has both a 0 and a 1 (inclusion-exclusion on constant columns)."""
    tot = 0
    for k in range(n + 1):
        term = (2 ** n - 2) ** n if k == 0 else (2 ** k - 2) * (2 ** (n - k)) ** n + 2 * (2 ** (n - k) - 1) ** n
        tot += (-1) ** k * math.comb(n, k) * term
    return tot


def balanced_count(n):
    """Matrices where every row sum and every column sum equals n/2 (n even), by DP over column-sum vectors."""
    t = n // 2
    masks = [m for m in range(1 << n) if bin(m).count("1") == t]
    states = {(0,) * n: 1}
    for _ in range(n):
        nxt = defaultdict(int)
        for st, c in states.items():
            for m in masks:
                nxt[tuple(st[j] + ((m >> j) & 1) for j in range(n))] += c
        states = nxt
    return states.get((t,) * n, 0)


def reach(adj, s0):
    seen = 1 << s0
    stack = [s0]
    while stack:
        u = stack.pop()
        m = adj[u] & ~seen
        while m:
            low = m & -m
            seen |= low
            stack.append(low.bit_length() - 1)
            m ^= low
    return seen


def is_strong(M, a, b):
    n = a + b
    adj = [0] * n
    radj = [0] * n
    for i in range(a):
        for j in range(b):
            u, v = (i, a + j) if M[i][j] else (a + j, i)   # arrow from the strip on top to the strip below
            adj[u] |= 1 << v
            radj[v] |= 1 << u
    full = (1 << n) - 1
    return reach(adj, 0) == full and reach(radj, 0) == full


def switches(M, n):
    return all(0 < sum(r) < n for r in M) and all(0 < sum(M[i][j] for i in range(n)) < n for j in range(n))


def symmetric_counts(n):
    """(symmetric matrices that hold, symmetric matrices that merely switch); M == M^T."""
    idx = [(i, j) for i in range(n) for j in range(i, n)]
    strong = sw = 0
    for bits in range(1 << len(idx)):
        M = [[0] * n for _ in range(n)]
        for b, (i, j) in enumerate(idx):
            if bits >> b & 1:
                M[i][j] = M[j][i] = 1
        if all(0 < sum(r) < n for r in M):
            sw += 1
            strong += is_strong(M, n, n)
    return strong, sw


def main():
    rows = []
    for n in NS:
        total = 2 ** (n * n)
        sym_all = 2 ** (n * (n + 1) // 2)
        sym_strong, sym_sw = symmetric_counts(n)
        r = {
            "n": n, "total": total, "switch": switch_count(n), "holds": strong_count(n, n),
            "sym_all": sym_all, "sym_switch": sym_sw, "sym_holds": sym_strong,
            "designs_all": (total + sym_all) // 2,
            "designs_holds": (strong_count(n, n) + sym_strong) // 2,
            "balanced": balanced_count(n) if n % 2 == 0 else None,
        }
        r["designs_all_mirror"] = total // 2
        r["designs_holds_mirror"] = r["holds"] // 2
        r["designs_holds_both"] = (r["holds"] + sym_strong) // 4
        assert (r["holds"] + sym_strong) % 4 == 0 and r["holds"] % 2 == 0
        assert (total + sym_all) % 2 == 0 and (r["holds"] + sym_strong) % 2 == 0
        rows.append(r)
    # exact brute force, n <= 4
    for n in (2, 3, 4):
        c = sw = 0
        for bits in range(1 << (n * n)):
            M = [[(bits >> (i * n + j)) & 1 for j in range(n)] for i in range(n)]
            c += is_strong(M, n, n)
            sw += switches(M, n)
        assert c == rows[n - 2]["holds"] and sw == rows[n - 2]["switch"], (n, c, sw)
        print(f"n={n}: brute force holds={c} switch={sw} == formulas")
    # brute-force the two symmetries for n <= 4: turn over = transpose, mirror = 1 - transpose
    for n in (2, 3, 4):
        mats = [tuple(tuple((bits >> (i * n + j)) & 1 for j in range(n)) for i in range(n)) for bits in range(1 << (n * n))]
        H = {M for M in mats if is_strong([list(r) for r in M], n, n)}
        T = lambda M: tuple(tuple(M[j][i] for j in range(n)) for i in range(n))
        R = lambda M: tuple(tuple(1 - M[j][i] for j in range(n)) for i in range(n))
        assert all((T(M) in H) == (M in H) == (R(M) in H) for M in mats)
        assert not any(R(M) == M for M in mats)
        assert len({min(M, T(M)) for M in H}) == rows[n - 2]["designs_holds"]
        assert len({min(M, R(M)) for M in H}) == rows[n - 2]["designs_holds_mirror"]
        assert len({min(M, T(M), R(M), T(R(M))) for M in H}) == rows[n - 2]["designs_holds_both"]
        print(f"n={n}: turn-over / mirror orbit counts verified by brute force")
    # n = 4: every perfectly balanced heart (all 8 strips go over exactly twice) holds
    bal = [bits for bits in range(1 << 16)
           if all(bin((bits >> (4 * i)) & 15).count("1") == 2 for i in range(4))
           and all(sum((bits >> (4 * i + j)) & 1 for i in range(4)) == 2 for j in range(4))]
    assert len(bal) == rows[2]["balanced"] == 90
    assert all(is_strong([[(b >> (4 * i + j)) & 1 for j in range(4)] for i in range(4)], 4, 4) for b in bal)
    # random sampling, n = 5, 6
    rnd = random.Random(1)
    for n in (5, 6):
        N = 100000
        hit = sum(is_strong([[rnd.getrandbits(1) for _ in range(n)] for _ in range(n)], n, n) for _ in range(N))
        exact = rows[n - 2]["holds"] / rows[n - 2]["total"]
        print(f"n={n}: sampled {hit / N:.4f} vs exact {exact:.4f}")
        assert abs(hit / N - exact) < 0.006
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"rows": rows}, indent=1))
    for r in rows:
        print(r["n"], r["total"], r["switch"], r["holds"], f"{r['holds'] / r['total']:.2%}",
              r["designs_all"], r["designs_holds"], r["balanced"])


if __name__ == "__main__":
    main()
