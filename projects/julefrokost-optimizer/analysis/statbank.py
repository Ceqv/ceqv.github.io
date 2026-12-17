"""Tiny Statistics Denmark (StatBank) client with an on-disk cache (analysis/.cache/, gitignored)."""
import hashlib, io, json, pathlib
import pandas as pd
import requests

API = "https://api.statbank.dk/v1/"
CACHE = pathlib.Path(__file__).resolve().parent / ".cache"
CACHE.mkdir(exist_ok=True)


def _cached(name, fetch):
    f = CACHE / name
    if f.exists():
        return f.read_text(encoding="utf-8")
    txt = fetch()
    f.write_text(txt, encoding="utf-8")
    return txt


def tableinfo(table):
    url = f"{API}tableinfo/{table}?format=JSON&lang=en"
    return json.loads(_cached(f"tableinfo_{table}.json", lambda: requests.get(url, timeout=60).text))


def data(table, variables):
    """variables: {code: [values]}; returns long DataFrame (columns = variable ids + INDHOLD, '..' -> NaN)."""
    body = {"table": table, "format": "CSV", "lang": "en",
            "variables": [{"code": k, "values": v} for k, v in variables.items()]}
    key = hashlib.md5(json.dumps(body, sort_keys=True).encode()).hexdigest()[:12]
    def go():
        r = requests.post(API + "data", json=body, timeout=120)
        r.raise_for_status()
        return r.text
    txt = _cached(f"data_{table}_{key}.csv", go)
    return pd.read_csv(io.StringIO(txt), sep=";", na_values=[".."])


def cpi_table(table, codes, tid="*", unit="100"):
    """Return DataFrame index = month label ('2008M12'), columns = commodity code, values = index (2025=100)."""
    df = data(table, {"VAREGR": codes, "ENHED": [unit], "Tid": [tid]})
    info = tableinfo(table)
    text2code = {v["text"]: v["id"] for v in next(x for x in info["variables"] if x["id"] == "VAREGR")["values"]}
    df["code"] = df["VAREGR"].map(text2code)
    return df.pivot(index="TID", columns="code", values="INDHOLD")
