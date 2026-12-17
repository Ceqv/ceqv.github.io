"""Real Danish prices for the risalamande basket (Statistics Denmark, table PRIS01).

Run:  python3 analysis/prices.py  ->  data/prices.json

Table PRIS01 "Consumer price index by commodity group, unit and time" (ECOICOP v2), monthly, 2000M12-latest,
index 2025 = 100 (variables: VAREGR commodity group, ENHED unit [100 = Index], Tid).  It replaced PRIS111 (ECOICOP v1,
2001M01-2025M12, no longer updated).  Detailed (5-digit) items exist only from 2008M12, the 4-digit groups from 2000M12,
so earlier values of an item are BACKCAST with its parent group:  item(t) = item(2008M12) * parent(t) / parent(2008M12).
"""
import json, pathlib
import pandas as pd
import statbank

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
TABLE = "PRIS01"
FIRST_DETAIL = "2008M12"

# recipe: key -> (label, PRIS01 code, parent group code, quantity, assumed 2025 price in DKK, mapping note)
# Prices are ASSUMPTIONS (rounded supermarket-style 2025 prices, not looked up): they only set the basket's
# composition; the real index only sets how each item moves over time.
RECIPE = [
    ("rice",   "Grødris (250 g pudding rice)", "01111", "0111", "250 g",  5.0,  "proxy: 'Cereals' (rice is the main cereal bought; no rice-only series in PRIS01)"),
    ("milk",   "Sødmælk (1 L whole milk)",    "01141", "0114", "1 L",   13.0,  "exact: 'Raw and whole milk'"),
    ("cream",  "Piskefløde (5 dl cream)",     "01143", "0114", "5 dl",  28.0,  "close: 'Other milk and cream'"),
    ("almond", "Mandler (100 g)",             "01168", "0116", "100 g", 18.0,  "close: 'Nuts, in shell or shelled'"),
    ("sugar",  "Sukker (50 g)",               "01181", "0118", "50 g",   1.0,  "exact: 'Cane sugar and beet sugar'"),
    ("vanilla","Vaniljestang (1 pod)",        "01194", "0119", "1 pod", 25.0,  "proxy: 'Spices, culinary herbs and seeds'"),
    ("cherry", "Kirsebærsauce (1 jar)",       "01169", "0116", "~3 dl", 22.0,  "proxy: 'Fruits and nuts, ground, and in other preparations' (processed fruit)"),
]
CPI_CODE = "000000"


def december_series(df, code, parent):
    s = df[code].copy()
    s = s.where(s.notna(), df[parent] / df.loc[FIRST_DETAIL, parent] * df.loc[FIRST_DETAIL, code])
    return s


def build(recipe=RECIPE):
    codes = sorted({CPI_CODE} | {r[2] for r in recipe} | {r[3] for r in recipe})
    df = statbank.cpi_table(TABLE, codes)
    months = [m for m in df.index if m.endswith("M12")] + [df.index[-1]]
    months = list(dict.fromkeys(months))
    info = statbank.tableinfo(TABLE)
    items = {}
    for key, label, code, parent, qty, price, note in recipe:
        s = december_series(df, code, parent)
        items[key] = dict(label=label, code=code, parent=parent, qty=qty, base_price=price, note=note,
                          idx=[round(float(s[m]), 2) for m in months])
    return dict(
        table=TABLE, table_title=info["description"], updated=info["updated"], base="2025 = 100",
        variables=dict(VAREGR="commodity group", ENHED="100 = Index", Tid="month"),
        first_detail_month=FIRST_DETAIL,
        months=months, labels=[m[:4] if m.endswith("M12") else f"{m[:4]} (to {m[5:]})" for m in months],
        cpi=[round(float(df.loc[m, CPI_CODE]), 2) for m in months], items=items)


if __name__ == "__main__":
    out = build()
    (OUT / "prices.json").write_text(json.dumps(out, separators=(",", ":")))
    m = out["months"]
    i20 = m.index("2020M12")
    basket = lambda j: sum(v["base_price"] * v["idx"][j] / v["idx"][m.index("2025M12")] for v in out["items"].values())
    print("months", m[0], "...", m[-2], m[-1])
    print("basket 2020M12 %.1f, 2025M12 %.1f, latest %.1f DKK" % (basket(i20), basket(m.index("2025M12")), basket(len(m) - 1)))
    print("basket since Dec 2020: %+.1f%%, CPI: %+.1f%%" % ((basket(len(m) - 1) / basket(i20) - 1) * 100, (out["cpi"][-1] / out["cpi"][i20] - 1) * 100))
