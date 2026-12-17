"""Julefrokost price index from Statistics Denmark CPI (table PRIS01).

Run:  python3 prices.py  ->  data/prices.json

PRIS01 "Consumer price index by commodity group, unit and time" (ECOICOP v2), monthly, 2000M12-latest, 2025 = 100.
Variables: VAREGR (commodity group), ENHED (100 = Index), Tid.  Detailed items exist from 2008M12 only; earlier
values are back-cast with the item's 4-digit parent group:  item(t) = item(2008M12) * parent(t) / parent(2008M12).
Each curated dish is mapped to one CPI item (or a weighted mix for risalamande); price_dkk in dishes.py is read as
a 2025-level price (the CPI base year), and the dashboard scales it by index(year)/index(Dec 2025).
"""
import json, pathlib
import statbank

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
TABLE = "PRIS01"
FIRST_DETAIL = "2008M12"
CPI = "000000"

# category key -> (label, PRIS01 code, parent, note)
CATS = {
    "pork":     ("Pork (fresh/frozen)",         "011222", "0112", "exact: meat of pigs"),
    "poultry":  ("Poultry",                      "011224", "0112", "proxy for duck: meat of poultry"),
    "charcut":  ("Cold cuts, pate, meatballs",   "01125",  "0112", "proxy: preparations of meat (pate, frikadeller)"),
    "cured":    ("Cured/smoked meat",            "01123",  "0112", "proxy for rullepolse: dried, salted or smoked meat"),
    "herring":  ("Herring and fish preparations","01133",  "0113", "close: fish preparations (marinated/curried herring)"),
    "smoked":   ("Smoked fish",                  "01132",  "0113", "close: fish dried, salted, in brine or smoked (smoked salmon)"),
    "shrimp":   ("Shrimp and seafood preps",     "01136",  "0113", "proxy: other seafood preparations (shrimp)"),
    "eggs":     ("Eggs",                         "01148",  "0114", "exact"),
    "cheese":   ("Cheese",                       "01145",  "0114", "exact"),
    "butter":   ("Butter",                       "01152",  "0115", "close: butter and other milk fats"),
    "bread":    ("Bread and bakery",             "01113",  "0111", "close: bread and bakery products (rye bread; also proxy for aebleskiver)"),
    "potatoes": ("Potatoes",                     "01175",  "0117", "exact"),
    "cabbage":  ("Cabbage and salad veg",        "01171",  "0117", "close: salad, salad mixes, cabbage etc. (red cabbage)"),
    "rootveg":  ("Root vegetables",              "01174",  "0117", "proxy for beetroot: carrots, onions, leeks, mushrooms etc."),
    "cherry":   ("Processed fruit",              "01169",  "0116", "proxy for cherry sauce: fruits and nuts, ground and in other preparations"),
    "beer":     ("Beer",                         "02130",  "0213", "exact"),
    "spirits":  ("Spirits",                      "02110",  "0211", "exact"),
    "wine":     ("Wine",                         "02121",  "0212", "close: wine from grapes (also proxy for gloegg)"),
    "softdrink":("Soft drinks",                  "01260",  "0126", "proxy for alcohol-free Christmas beer"),
    # risalamande ingredients (see risalamande-almond project; same assumed recipe weights)
    "rice": ("Cereals", "01111", "0111", "risalamande ingredient"),
    "milk": ("Whole milk", "01141", "0114", "risalamande ingredient"),
    "cream": ("Milk and cream", "01143", "0114", "risalamande ingredient"),
    "almond": ("Nuts", "01168", "0116", "risalamande ingredient"),
    "sugar": ("Sugar", "01181", "0118", "risalamande ingredient"),
    "vanilla": ("Spices", "01194", "0119", "risalamande ingredient"),
}
RISALAMANDE_MIX = {"rice": 5.0, "milk": 13.0, "cream": 28.0, "almond": 18.0, "sugar": 1.0, "vanilla": 25.0, "cherry": 22.0}  # assumed 2025 DKK, as in the risalamande project

DISH_CAT = {"sild": "herring", "karrysild": "herring", "rugbrod": "bread", "smor": "butter", "aeg_rejer": "shrimp", "laks": "smoked",
            "leverpostej": "charcut", "rullepolse": "cured", "ost": "cheese", "frikadeller": "charcut", "flaeskesteg": "pork",
            "ribbensteg": "pork", "and": "poultry", "svaer": "pork", "brunede": "potatoes", "rodkal": "cabbage", "rodbeder": "rootveg",
            "risalamande": "risalamande", "kirsebaer": "cherry", "aebleskiver": "bread", "snaps": "spirits", "juleol": "beer",
            "gloegg": "wine", "rodvin": "wine", "alkfri": "softdrink"}
# categories shown in the dashboard chart (dish categories; risalamande is a basket)
CHART = ["pork", "poultry", "herring", "eggs", "bread", "potatoes", "cabbage", "beer", "spirits"]


def build():
    codes = sorted({CPI} | {c[1] for c in CATS.values()} | {c[2] for c in CATS.values()})
    df = statbank.cpi_table(TABLE, codes)
    months = list(dict.fromkeys([m for m in df.index if m.endswith("M12")] + [df.index[-1]]))
    iB = "2025M12"

    def series(code, parent):
        s = df[code].where(df[code].notna(), df[parent] / df.loc[FIRST_DETAIL, parent] * df.loc[FIRST_DETAIL, code])
        return s
    cats = {}
    for k, (label, code, parent, note) in CATS.items():
        s = series(code, parent)
        cats[k] = dict(label=label, code=code, parent=parent, note=note, idx=[round(float(s[m]), 2) for m in months])
    # risalamande = weighted basket (weights = assumed base prices; index relative to Dec 2025 = 100)
    rb = []
    for j, m in enumerate(months):
        rb.append(round(100 * sum(p * cats[k]["idx"][j] / cats[k]["idx"][months.index(iB)] for k, p in RISALAMANDE_MIX.items()) / sum(RISALAMANDE_MIX.values()), 2))
    cats["risalamande"] = dict(label="Risalamande basket", code="mix of " + ", ".join(RISALAMANDE_MIX), parent="-", note="weighted mix of the recipe items (weights = assumed 2025 prices)", idx=rb)
    info = statbank.tableinfo(TABLE)
    return dict(table=TABLE, table_title=info["description"], updated=info["updated"], base_month=iB, base="2025 = 100",
                months=months, labels=[m[:4] if m.endswith("M12") else m[:4] + " (Nov)" for m in months],
                first_detail_month=FIRST_DETAIL, cpi=[round(float(df.loc[m, CPI]), 2) for m in months],
                categories=cats, dish_category=DISH_CAT, chart=CHART)


if __name__ == "__main__":
    out = build()
    (OUT / "prices.json").write_text(json.dumps(out, separators=(",", ":")))
    m = out["months"]; i15 = m.index("2015M12")
    for k in CHART + ["risalamande"]:
        v = out["categories"][k]["idx"]; print(f"{k:12s} 2015->latest {100*(v[-1]/v[i15]-1):+.1f}%   Dec2025=100, latest {v[-1]}")
    print("CPI 2015->latest %+.1f%%" % (100 * (out["cpi"][-1] / out["cpi"][i15] - 1)))
