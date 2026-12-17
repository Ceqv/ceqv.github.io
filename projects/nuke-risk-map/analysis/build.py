"""Build the data for 'Where in Denmark would a nuke land?'.

Downloads kommune boundaries (GitHub) and population + road deaths (Statistics Denmark),
rasterises Denmark into ~1.6 km cells, and writes data/map.json for the dashboard.
The risk model itself runs live in the browser; risk_at() below mirrors it for the README numbers.

    python3 projects/nuke-risk-map/analysis/build.py
"""
import io, json, math, pathlib, urllib.request
import numpy as np, pandas as pd
import shapely
from shapely.geometry import shape
from shapely.ops import unary_union

from targets import TARGETS, SCENARIOS

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)

GEO_URL = "https://raw.githubusercontent.com/magnuslarsen/geoJSON-Danish-municipalities/master/municipalities/municipalities.geojson"
STATBANK = "https://api.statbank.dk/v1/data"


def fetch(url, name, body=None):
    p = CACHE / name
    if not p.exists():
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                     headers={"Content-Type": "application/json"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return p.read_bytes()


def statbank(table, variables, name):
    raw = fetch(STATBANK, name, {"table": table, "format": "CSV", "lang": "en", "variables": variables})
    return pd.read_csv(io.BytesIO(raw), sep=";", encoding="utf-8-sig")


# ---------- effects model (Glasstone & Dolan scaling; same constants as the page) ----------
def radii_km(y_kt):
    c = y_kt ** (1 / 3)
    return {"fireball": 0.066 * y_kt ** 0.4, "psi20": 0.30 * c, "psi5": 0.70 * c,
            "burn3": 0.67 * y_kt ** 0.41, "psi1": 1.85 * c}


KM_PER_DEG_LAT = 111.2


def km(lat1, lon1, lat2, lon2):
    x = (lon2 - lon1) * KM_PER_DEG_LAT * np.cos(np.radians((lat1 + lat2) / 2))
    y = (lat2 - lat1) * KM_PER_DEG_LAT
    return np.hypot(x, y)


def risk_at(lat, lon, effect="psi5", war_per_year=0.0038):
    """P(you are inside `effect` of at least one Danish strike), per year, default assumptions."""
    cond = 0.0
    for s_i, s in enumerate(SCENARIOS):
        r = radii_km(s["yield_kt"])[effect]
        miss = 1.0
        for t in TARGETS:
            if km(lat, lon, t["lat"], t["lon"]) <= r:
                miss *= 1 - t["p"][s_i]
        cond += s["weight"] * (1 - miss)
    return cond, cond * war_per_year


def main():
    # --- kommune shapes, merged per kommune code
    gj = json.loads(fetch(GEO_URL, "municipalities.geojson"))
    by_code = {}
    for f in gj["features"]:
        code = int(f["properties"]["lau_1"])
        by_code.setdefault(code, {"name": f["properties"]["label_dk"], "geoms": []})["geoms"].append(shape(f["geometry"]).buffer(0))
    # Christiansø is not a kommune (state-run); keep it out of the ranking
    kom = {c: dict(name=v["name"], geom=unary_union(v["geoms"])) for c, v in by_code.items() if v["name"] != "Christiansø"}

    # --- population per kommune (StatBank FOLK1A, latest quarter)
    pop = statbank("FOLK1A", [{"code": "OMRÅDE", "values": ["*"]}, {"code": "Tid", "values": ["(1)"]}], "folk1a.csv")
    info = json.loads(fetch("https://api.statbank.dk/v1/tableinfo/FOLK1A?lang=en&format=JSON", "folk1a_info.json"))
    name2code = {v["text"]: v["id"] for v in info["variables"][0]["values"]}
    pop["code"] = pop["OMRÅDE"].map(name2code)
    pop = pop[pop["code"].str.fullmatch(r"\d{3}") & (pop["code"] != "000")]
    pop_by = {int(c): int(n) for c, n in zip(pop["code"], pop["INDHOLD"])}
    quarter = pop["TID"].iloc[0]
    missing = [v["name"] for c, v in kom.items() if c not in pop_by]
    assert not missing, missing

    # --- road deaths (StatBank UHELDK1) for scale
    rd = statbank("UHELDK1", [{"code": "OMRÅDE", "values": ["000"]}, {"code": "UHELD", "values": ["1"]},
                              {"code": "Tid", "values": ["*"]}], "uheldk1.csv")
    rd = rd.tail(5)
    road = dict(years=rd["TID"].astype(int).tolist(), killed=rd["INDHOLD"].astype(int).tolist())
    road["annual_risk"] = float(np.mean(road["killed"]) / pop_by_total(pop_by))

    # --- raster: ~1.6 km cells
    lon0, lon1, dlon = 8.00, 15.25, 0.025
    lat0, lat1, dlat = 54.53, 57.78, 0.0145
    lons = np.round(np.arange(lon0, lon1 + 1e-9, dlon), 4)
    lats = np.round(np.arange(lat0, lat1 + 1e-9, dlat), 4)
    LON, LAT = np.meshgrid(lons, lats)
    codes = sorted(kom)
    cell_kom = np.full(LON.shape, -1, dtype=int)
    for i, c in enumerate(codes):
        g = kom[c]["geom"]
        shapely.prepare(g)
        inside = shapely.contains_xy(g, LON, LAT)
        cell_kom[inside & (cell_kom < 0)] = i
    # small islands with no cell centre inside: give them their representative point
    for i, c in enumerate(codes):
        if not (cell_kom == i).any():
            rp = kom[c]["geom"].representative_point()
            cell_kom[int(round((rp.y - lat0) / dlat)), int(round((rp.x - lon0) / dlon))] = i

    # --- outlines (simplified) as one long polyline with None breaks
    xs, ys = [], []
    for c in codes:
        g = kom[c]["geom"].simplify(0.003, preserve_topology=True)
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for p in polys:
            if p.area < 2e-6:
                continue
            x, y = p.exterior.xy
            xs += [round(v, 3) for v in x] + [None]
            ys += [round(v, 3) for v in y] + [None]

    komuner = []
    for i, c in enumerate(codes):
        rp = kom[c]["geom"].representative_point()
        komuner.append(dict(code=c, name=kom[c]["name"], pop=pop_by[c], lat=round(rp.y, 4), lon=round(rp.x, 4),
                            cells=int((cell_kom == i).sum())))
    # nicer pin locations for a few kommuner: the main town rather than the shape's middle
    towns = {"Slagelse": (55.403, 11.354), "København": (55.676, 12.568), "Århus": (56.157, 10.203),
             "Odense": (55.396, 10.388), "Aalborg": (57.048, 9.919), "Esbjerg": (55.476, 8.459)}
    for k in komuner:
        if k["name"] in towns:
            k["lat"], k["lon"] = towns[k["name"]]
    for k in komuner:
        if k["name"] == "Århus": k["name"] = "Aarhus"

    out = dict(
        grid=dict(lon0=lon0, dlon=dlon, nlon=len(lons), lat0=lat0, dlat=dlat, nlat=len(lats),
                  # kommune index per cell, row-major from the south-west corner; -1 = sea / abroad
                  kom=cell_kom.ravel().tolist()),
        outline=dict(x=xs, y=ys),
        kommuner=komuner, targets=TARGETS, scenarios=SCENARIOS, road=road,
        sources=dict(population_quarter=quarter),
    )
    (OUT / "map.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
    print(f"map.json {(OUT / 'map.json').stat().st_size/1e3:.0f} kB, {len(komuner)} kommuner, {int((cell_kom>=0).sum())} land cells")

    # --- headline numbers for the README (default assumptions)
    rows = []
    for k, i in zip(komuner, range(len(codes))):
        jj = np.argwhere(cell_kom == i)
        cr = [risk_at(lats[a], lons[b])[0] for a, b in jj]
        rows.append((k["name"], k["pop"], float(np.mean(cr))))
    df = pd.DataFrame(rows, columns=["kommune", "pop", "p_if_war"]).sort_values("p_if_war", ascending=False)
    print(df.head(8).to_string(index=False))
    print("safe (0 risk) kommuner:", int((df.p_if_war == 0).sum()), "pop share", round(df[df.p_if_war == 0]["pop"].sum() / df["pop"].sum(), 3))
    print("pop-weighted P(if war):", round((df.p_if_war * df["pop"]).sum() / df["pop"].sum(), 4))
    for nm, (la, lo) in {"Slagelse town": towns["Slagelse"], "Copenhagen": towns["København"]}.items():
        print(nm, [round(v, 5) for v in risk_at(la, lo)])
    print("road deaths annual risk", road)


def pop_by_total(d):
    return sum(d.values())


if __name__ == "__main__":
    main()
