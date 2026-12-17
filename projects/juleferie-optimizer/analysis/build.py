"""Juleferie optimiser: calendar computation, no external data.

Writes data/calendar.json with
  * Danish public holidays 2020-2042 (own rules, cross-checked against PyPI `holidays`),
  * a reference table of the optimiser's answers (year x vacation days x toggles) that the
    page's JavaScript optimiser is checked against in the browser-free parity test.

Rules (own implementation): Nytaarsdag, Skaertorsdag, Langfredag, Paaskedag, 2. paaskedag,
Store bededag (4th Friday after Easter, abolished from 2024), Kristi himmelfartsdag (Easter+39),
Pinsedag (+49), 2. pinsedag (+50), 1. juledag, 2. juledag.
"Usual" days off (24 Dec, 31 Dec, 5 June) are NOT public holidays: they are toggles.

Optimiser: the longest run of consecutive days off that contains 25 December (the juleferie),
inside a window 1 Dec - 31 Jan, when you may book K ordinary working days. A run [a,b] costs
the number of working days inside it; it is feasible if cost <= K. Ties: fewest days booked,
then earliest start.
"""
import json, datetime as dt
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
Y0, Y1 = 2020, 2042
D = dt.date


def easter(y):  # Anonymous Gregorian algorithm
    a, b, c = y % 19, y // 100, y % 100
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mo, da = divmod(h + l - 7 * m + 114, 31)
    return D(y, mo, da + 1)


def holidays(y):
    e, td = easter(y), dt.timedelta
    h = {D(y, 1, 1): "Nytårsdag", e - td(3): "Skærtorsdag", e - td(2): "Langfredag", e: "Påskedag",
         e + td(1): "2. påskedag", e + td(39): "Kristi himmelfartsdag", e + td(49): "Pinsedag",
         e + td(50): "2. pinsedag", D(y, 12, 25): "1. juledag", D(y, 12, 26): "2. juledag"}
    if y <= 2023:
        h[e + td(26)] = "Store bededag"  # abolished by law from 2024
    return h


def crosscheck():
    try:
        import holidays as hl
    except ImportError:
        print("holidays package not installed, skipping cross-check"); return "skipped"
    bad = 0
    for y in range(Y0, Y1 + 1):
        mine = set(holidays(y))
        theirs = set(hl.country_holidays("DK", years=y).keys())
        if mine != theirs:
            bad += 1; print("MISMATCH", y, sorted(mine ^ theirs))
    print(f"cross-check vs PyPI holidays {Y0}-{Y1}: {bad} mismatching years")
    return "ok" if bad == 0 else "mismatch"


def off_days(y, x24=True, x31=True):
    """Set of days off (weekends + holidays + toggles) for 1 Dec y .. 31 Jan y+1."""
    hs = {**holidays(y), **holidays(y + 1)}
    out = set()
    d = D(y, 12, 1)
    while d <= D(y + 1, 1, 31):
        if d.weekday() >= 5 or d in hs:
            out.add(d)
        d += dt.timedelta(1)
    if x24: out.add(D(y, 12, 24))
    if x31: out.add(D(y, 12, 31))
    return out


def best_run(y, k, x24=True, x31=True):
    off = off_days(y, x24, x31)
    lo, hi, xmas = D(y, 12, 1), D(y + 1, 1, 31), D(y, 12, 25)
    one = dt.timedelta(1)
    days = [lo + dt.timedelta(i) for i in range((hi - lo).days + 1)]
    best = None
    for a in days:
        if a > xmas: break
        for b in days:
            if b < xmas: continue
            cost = sum(1 for d in days if a <= d <= b and d not in off)
            if cost > k: continue
            n = (b - a).days + 1
            key = (-n, cost, a)
            if best is None or key < best[0]:
                best = (key, a, b, cost)
    _, a, b, cost = best
    return a, b, cost, (b - a).days + 1


def main():
    status = crosscheck()
    hol = {str(y): {d.isoformat(): n for d, n in sorted(holidays(y).items())} for y in range(Y0, Y1 + 1)}
    ref = {}
    for y in range(Y0, 2041):
        for x24 in (0, 1):
            for x31 in (0, 1):
                key = f"{y}-{x24}{x31}"
                ref[key] = []
                for k in range(0, 11):
                    a, b, cost, n = best_run(y, k, bool(x24), bool(x31))
                    ref[key].append([n, a.isoformat(), b.isoformat(), cost])
    OUT.mkdir(exist_ok=True)
    (OUT / "calendar.json").write_text(json.dumps({"holidays": hol, "ref": ref, "crosscheck": status,
        "generated": "python analysis/build.py"}, ensure_ascii=False, separators=(",", ":")))
    for y in (2025, 2026, 2027):
        print(y, [ref[f"{y}-11"][k][0] for k in range(11)])


if __name__ == "__main__":
    main()
