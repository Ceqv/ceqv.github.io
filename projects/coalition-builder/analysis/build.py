"""Coalition builder: fetch Danish general-election results from Statistics Denmark (StatBank)
and write the small JSON files the page needs.

Sources (api.statbank.dk, no key):
  FVKOM   votes per party and kommune, elections 2007-2026   -> national votes, kommune view
  FVKAND  elected candidates (men + women) per party         -> OFFICIAL seats, used to validate the model
  FVPANDEL vote shares (%) per party                         -> cross-check of the vote totals

Run:  python3 analysis/build.py      (caches downloads in analysis/.cache/)
"""
import io, json, re, sys, urllib.request
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE, OUT = HERE / ".cache", HERE.parent / "data"
CACHE.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data/{t}/CSV?lang=en&{q}"
YEARS = [2007, 2011, 2015, 2019, 2022, 2026]
SEATS, THRESHOLD = 175, 0.02
ORDER = "ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ"


def fetch(name, table, query):
    f = CACHE / f"{name}.csv"
    if not f.exists():
        with urllib.request.urlopen(API.format(t=table, q=query), timeout=120) as r:
            f.write_bytes(r.read())
    return pd.read_csv(f, sep=";", encoding="utf-8-sig", na_values=[".."])


def letter(label):
    return "Ind" if label.startswith("Independent") else label.split(".")[0]


def largest_remainder(votes, n=SEATS):
    """Hare quota, largest remainder, over the given {party: votes}."""
    q = sum(votes.values()) / n
    seats = {p: int(v // q) for p, v in votes.items()}
    rest = sorted(votes, key=lambda p: -(votes[p] / q - seats[p]))
    for p in rest[: n - sum(seats.values())]:
        seats[p] += 1
    return seats


def main():
    kom = fetch("fvkom", "FVKOM", "VALRES=*&OMR%C3%85DE=*&Tid=*"); kom.columns = ["res", "area", "year", "n"]
    kand = fetch("fvkand", "FVKAND", "KANDIDAT=*&PARTI=*&Tid=*"); kand.columns = ["kind", "party", "year", "n"]
    share = fetch("fvpandel", "FVPANDEL", "VALRES=*&OMR%C3%85DE=000&Tid=*"); share.columns = ["res", "area", "year", "pct"]

    official = kand[kand.kind.str.startswith("Elected")].groupby(["year", "party"]).n.sum()
    elections, report = {}, []
    for y in YEARS:
        k = kom[kom.year == y]
        valid = int(k[k.res == "VALID VOTES"].n.sum())
        parties = k[k.res.str.match(r"^[A-ZÆØÅ]\. ") | (k.res == "Independent candidates")]
        tot = parties.groupby("res").n.sum()
        tot = tot[tot > 0]
        off = official.xs(y, level="year")
        offl = {letter(p): int(n) for p, n in off.items() if n and n > 0}
        names = {letter(p): re.sub(r"^[A-ZÆØÅ]\. ", "", p) for p in tot.index}
        rows = [dict(k=letter(p), name=names[letter(p)], votes=int(v), official=offl.get(letter(p), 0)) for p, v in tot.items()]
        rows.sort(key=lambda r: ORDER.index(r["k"]) if r["k"] in ORDER else 99)  # official letter order (Danish alphabet), independents last
        # model: parties >= 2 % of valid votes share 175 seats by largest remainder
        qual = {r["k"]: r["votes"] for r in rows if r["votes"] / valid >= THRESHOLD and r["k"] != "Ind"}
        model = largest_remainder(qual)
        diff = {p: (model.get(p, 0), offl.get(p, 0)) for p in set(model) | set(offl) if model.get(p, 0) != offl.get(p, 0)}
        report.append((y, sum(abs(a - b) for a, b in diff.values()), diff, sum(offl.values())))
        elections[y] = dict(valid=valid, parties=rows, official_total=sum(offl.values()))
    # cross-check: our vote shares vs StatBank's published shares for 2026
    s26 = share[(share.year == 2026) & share.res.str.match(r"^[A-ZÆØÅ]\. ")]
    worst = 0.0
    for _, r in s26.iterrows():
        mine = next((p["votes"] for p in elections[2026]["parties"] if p["k"] == letter(r.res)), 0) / elections[2026]["valid"] * 100
        worst = max(worst, abs(mine - r.pct))
    print(f"max |share diff| vs FVPANDEL 2026: {worst:.2f} pp")
    for y, d, diff, tot in report:
        print(y, "official seats", tot, "| seats differing from model (abs sum):", d, diff)

    # kommune view, 2026
    k = kom[(kom.year == 2026)]
    areas = sorted(a for a in k.area.unique())
    pk = k[k.res.str.match(r"^[A-ZÆØÅ]\. ") | (k.res == "Independent candidates")]
    piv = pk.pivot_table(index="area", columns="res", values="n", aggfunc="sum").fillna(0)
    valid = k[k.res == "VALID VOTES"].set_index("area").n
    piv = piv[valid.reindex(piv.index) > 0]  # Christiansø reports no votes in 2026
    keys = [letter(c) for c in piv.columns]
    kommuner = dict(areas=list(piv.index), parties=keys,
                    valid=[int(valid[a]) for a in piv.index],
                    votes=[[int(piv.loc[a, c]) for c in piv.columns] for a in piv.index])
    (OUT / "elections.json").write_text(json.dumps(dict(
        seats=SEATS, threshold=THRESHOLD, years=YEARS, elections=elections,
        sources=dict(votes="StatBank FVKOM", official_seats="StatBank FVKAND (elected men + women)")),
        ensure_ascii=False, separators=(",", ":")))
    (OUT / "kommuner2026.json").write_text(json.dumps(kommuner, ensure_ascii=False, separators=(",", ":")))
    print("kommuner:", len(kommuner["areas"]), "| written", [f.name for f in OUT.glob("*.json")])


if __name__ == "__main__":
    main()
