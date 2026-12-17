"""Recipe roulette: macros and Danish price estimates for 128 world-kitchen recipes.

Run:  python3 build.py   ->  ../data/recipes.json

1. Ingredient nutrition x grams -> kcal, protein, fat, carbs per serving (ingredients.py, recipes.py).
2. Ingredient prices: an assumed 2025-level regular shelf price per kg, rescaled to the latest month with
   Statistics Denmark's consumer price index for the matching food item (table PRIS01, ECOICOP v2, monthly).
3. "Usually on sale": per sale group an assumed weekly offer chance and discount (ingredients.SALE). As a real-data
   check, the month-to-month noise of each PRIS01 item index (the CPI is built from scanner data that include offer
   prices) and the latest two months vs the prior twelve are exported next to it.
"""
import json, pathlib
import numpy as np
import pandas as pd
import ingredients, recipes, statbank
import steps_a, steps_b, steps_c, steps_d

STEPS = {**steps_a.STEPS, **steps_b.STEPS, **steps_c.STEPS, **steps_d.STEPS}

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
TABLE = "PRIS01"
MEAT, FISH = {"meat", "cured", "fish"}, set()
NOT_VEG = {"fish_sauce", "oyster_sauce", "dashi"}            # hidden animal products
ANIMAL = {"egg", "milk", "cream", "sour_cream", "skyr", "yogurt", "butter", "cheese", "parmesan", "mozzarella", "feta", "paneer", "honey"}


def cpi_items(codes):
    df = statbank.cpi_table(TABLE, sorted(codes))
    df = df.sort_index()
    return df


def main():
    I = ingredients.load()
    R = recipes.load()
    codes = {d["cpi"] for d in I.values()}
    df = cpi_items(codes)
    months = list(df.index)
    latest = months[-1]
    y2025 = [m for m in months if m.startswith("2025M")]
    last2 = months[-2:]
    prev12 = months[-14:-2]
    recent = [m for m in months if m >= "2021M01"]

    items = {}
    for code in sorted(codes):
        s = df[code].astype(float)
        if s[recent].isna().any():
            raise SystemExit(f"missing data for {code}")
        dl = np.log(s[recent]).diff().dropna()
        items[code] = dict(
            scale=round(float(s[latest] / s[y2025].mean()), 4),
            now_vs_usual=round(float(s[last2].mean() / s[prev12].mean() - 1), 4),
            noise=round(float(dl.std()), 4),          # monthly log-change std since 2021
            yoy=round(float(s[latest] / s[months[-13]] - 1), 4),
            series=[round(float(x), 2) for x in s[months[-25:]]],
        )
    info = statbank.tableinfo(TABLE)
    names = {v["id"]: v["text"].split(" ", 1)[1] for v in next(x for x in info["variables"] if x["id"] == "VAREGR")["values"]}
    for code in items:
        items[code]["name"] = names.get(code, code)

    ing_out = {}
    for k, d in I.items():
        it = items[d["cpi"]]
        p, depth, glabel = ingredients.SALE[d["group"]]
        ing_out[k] = dict(en=d["en"], da=d["da"], kcal=d["kcal"], p=d["protein"], f=d["fat"], c=d["carbs"],
                          base=d["kr_kg"], kr=round(d["kr_kg"] * it["scale"], 1), group=d["group"], cpi=d["cpi"])

    rec_out = []
    for i, r in enumerate(R):
        tot = dict(kcal=0, p=0, f=0, c=0, kr=0, grams=0)
        keys = []
        for ing in r["ingredients"]:
            d = ing_out[ing["key"]]
            g = ing["g"]
            for a in ["kcal", "p", "f", "c"]:
                tot[a] += d[a] * g / 100
            tot["kr"] += d["kr"] * g / 1000
            tot["grams"] += g
            keys.append(ing["key"])
        groups = {I[k]["group"] for k in keys}
        veg = not (groups & {"meat", "cured", "fish"}) and not (set(keys) & NOT_VEG)
        vegan = veg and not (set(keys) & ANIMAL)
        rec_out.append(dict(
            id=i, kitchen=r["kitchen"], name=r["name"], local=r["local"], minutes=r["minutes"], method=r["method"], steps=STEPS[r["name"]],
            ing=[[x["key"], x["g"], x["label"]] for x in r["ingredients"]],
            kcal=round(tot["kcal"]), p=round(tot["p"], 1), f=round(tot["f"], 1), c=round(tot["c"], 1),
            kr=round(tot["kr"], 2), grams=round(tot["grams"]), diet="vegan" if vegan else "vegetarian" if veg else "meat/fish"))

    sale = {g: dict(p=v[0], depth=v[1], label=v[2]) for g, v in ingredients.SALE.items()}
    out = dict(table=TABLE, table_title=info["description"], updated=info["updated"], latest=latest,
               last2=last2, months=months[-25:], items=items, ingredients=ing_out, sale=sale, recipes=rec_out)
    OUT.mkdir(exist_ok=True)
    (OUT / "recipes.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))

    # Summary for the README
    t = pd.DataFrame(rec_out)
    t["p_per_100kcal"] = t.p / t.kcal * 100
    t["kcal_per_kr"] = t.kcal / t.kr
    print(f"{len(t)} recipes, {t.kitchen.nunique()} kitchens, latest CPI month {latest}")
    print(t[["kcal", "p", "f", "c", "kr"]].describe().round(1))
    print("cheapest:\n", t.nsmallest(5, "kr")[["kitchen", "name", "kr", "kcal", "p"]])
    print("dearest:\n", t.nlargest(5, "kr")[["kitchen", "name", "kr", "kcal", "p"]])
    print("protein dense:\n", t.nlargest(5, "p_per_100kcal")[["kitchen", "name", "p", "kcal", "kr"]])
    print(t.groupby("kitchen")[["kr", "kcal", "p"]].mean().round(1).sort_values("kr"))
    it = pd.DataFrame(items).T[["name", "scale", "now_vs_usual", "noise", "yoy"]].sort_values("noise", ascending=False)
    print(it.to_string())


if __name__ == "__main__":
    main()
