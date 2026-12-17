"""Exact maths for the nissevenner hat: derangements, couples, and the 'swap fix' bias.

No external data: everything here is combinatorics. Writes ../data/hat.json.
    python3 analysis/build.py
"""
import itertools, json, math
from fractions import Fraction
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "hat.json"
NMAX = 30


def partner(i, n):
    """Couples are (0,1), (2,3), ...; with odd n the last person is single."""
    if i % 2 == 0:
        return i + 1 if i + 1 < n else None
    return i - 1


def forbidden(i, j, n, couples):
    return i == j or (couples and partner(i, n) == j)


def valid_count(n, couples):
    """Permutations with no forbidden (giver, receiver) pair, by rook polynomials.
    Forbidden board = disjoint blocks: a couple is a full 2x2 block (1+4x+2x^2), a single
    person is one cell (1+x). Count = sum_k (-1)^k r_k (n-k)!."""
    poly = [1]
    blocks = [[1, 4, 2]] * (n // 2) + ([[1, 1]] if n % 2 else []) if couples else [[1, 1]] * n
    for b in blocks:
        new = [0] * (len(poly) + len(b) - 1)
        for i, x in enumerate(poly):
            for j, y in enumerate(b):
                new[i + j] += x * y
        poly = new
    return sum((-1) ** k * r * math.factorial(n - k) for k, r in enumerate(poly))


def swap_fix(perm, couples):
    """The lazy fix. perm[i] = receiver drawn by person i. Walk round the circle; whoever holds a
    forbidden slip swaps slips with the next person (going clockwise) for whom the swap is legal
    for both. Without couples that is simply the next person. Returns None if no swap exists."""
    n = len(perm)
    p = list(perm)
    for i in range(n):
        if forbidden(i, p[i], n, couples):
            for k in range(1, n):
                j = (i + k) % n
                if not forbidden(i, p[j], n, couples) and not forbidden(j, p[i], n, couples):
                    p[i], p[j] = p[j], p[i]
                    break
            else:
                return None
    return p


def swapfix_matrix(n, couples):
    """Exact P(i gives to j) after the swap fix, over all n! equally likely first draws."""
    cnt = [[0] * n for _ in range(n)]
    total = 0
    for perm in itertools.permutations(range(n)):
        p = swap_fix(perm, couples)
        if p is None:
            continue
        total += 1
        for i, j in enumerate(p):
            cnt[i][j] += 1
    return cnt, total


def main():
    rows = []
    for n in range(2, NMAX + 1):
        row = {"n": n}
        for key, c in (("plain", False), ("couples", True)):
            v = valid_count(n, c)
            row["p_" + key] = v / math.factorial(n) if n < 171 else None
            row["count_" + key] = str(v)
        rows.append(row)
    swap = {}
    for n in range(3, 9):
        for key, c in (("plain", False), ("couples", True)):
            cnt, tot = swapfix_matrix(n, c)
            if tot == 0:
                continue
            allowed = [(i, j) for i in range(n) for j in range(n) if not forbidden(i, j, n, c)]
            # fair reference: uniform over valid assignments gives each allowed pair its own share;
            # the simple benchmark used on the page is 1/(n-1) (plain) or 1/(n-1-couple) for couples
            ref = {}
            for i in range(n):
                k = sum(1 for j in range(n) if not forbidden(i, j, n, c))
                ref[i] = 1 / k
            ratio = [[(cnt[i][j] / tot) / ref[i] if not forbidden(i, j, n, c) else None for j in range(n)] for i in range(n)]
            vals = [ratio[i][j] for i, j in allowed]
            swap[f"{n}_{key}"] = {"n": n, "couples": c, "ratio": [[None if x is None else round(x, 4) for x in r] for r in ratio],
                                  "max": round(max(vals), 3), "min": round(min(vals), 3), "worked": tot}
    OUT.write_text(json.dumps({"rows": rows, "swap": swap, "e": math.e}, separators=(",", ":")))
    for n in (2, 3, 4, 5, 6, 8, 30):
        r = rows[n - 2]
        print(n, f"plain {r['p_plain']:.4f}  couples {r['p_couples']:.4f}")
    for n in (4, 6, 8):
        print("swap fix", n, swap[f"{n}_plain"]["max"], swap[f"{n}_plain"]["min"])
    print("1/e =", 1 / math.e, " 8: D=", valid_count(8, False))


if __name__ == "__main__":
    main()
