"""When do Danish afternoons start getting lighter?  Pure astronomy, no data download.

Implements the NOAA solar-position algorithm (Meeus-based, as in the NOAA Solar
Calculator spreadsheet) and evaluates it for every day of winter 2026/27 in nine places.
Sunrise/sunset = upper limb of the sun at the horizon, zenith 90.833 deg (includes
standard refraction 34' and solar radius 16'). Times are local STANDARD time
(CET = UTC+1 for Denmark; Torshavn UTC+0; Nuuk UTC-2). Denmark is on CET all winter.

Cross-check: if the optional PyPI package `astral` is installed, the script compares
its sunrise/sunset with ours (differences are typically < 1 minute).

Run:  python3 analysis/build.py      ->  data/sun.json
"""
import json, math, datetime as dt
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

TOWNS = [  # name, lat, lon (east +), standard UTC offset (h), note
    ("København", 55.676, 12.568, 1, "DK"),
    ("Skagen", 57.721, 10.587, 1, "DK"),
    ("Aalborg", 57.048, 9.919, 1, "DK"),
    ("Aarhus", 56.157, 10.211, 1, "DK"),
    ("Odense", 55.396, 10.388, 1, "DK"),
    ("Gedser", 54.574, 11.926, 1, "DK"),
    ("Rønne (Bornholm)", 55.100, 14.706, 1, "DK"),
    ("Tórshavn", 62.011, -6.772, 0, "FO"),
    ("Nuuk", 64.175, -51.739, -2, "GL"),
]
START, END = dt.date(2026, 11, 1), dt.date(2027, 2, 28)


def julian_day(y, m, d):
    if m <= 2:
        y -= 1; m += 12
    A = y // 100
    B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5


def solar(jd_frac):
    """jd_frac = Julian day incl. time (UT). Returns (declination deg, equation of time min)."""
    T = (jd_frac - 2451545.0) / 36525.0
    L0 = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    Mr = math.radians(M)
    C = (math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T))
         + math.sin(2 * Mr) * (0.019993 - 0.000101 * T) + math.sin(3 * Mr) * 0.000289)
    true_long = L0 + C
    omega = 125.04 - 1934.136 * T
    app = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(app))))
    y = math.tan(math.radians(eps / 2)) ** 2
    L0r = math.radians(L0)
    eqt = 4 * math.degrees(y * math.sin(2 * L0r) - 2 * e * math.sin(Mr)
                           + 4 * e * y * math.sin(Mr) * math.cos(2 * L0r)
                           - 0.5 * y * y * math.sin(4 * L0r) - 1.25 * e * e * math.sin(2 * Mr))
    return decl, eqt


def sun_times(date, lat, lon, tz):
    """Sunrise, sunset, solar noon in minutes after local-standard midnight (None = no event)."""
    jd0 = julian_day(date.year, date.month, date.day)  # 0h UT
    rise = sset = None
    noon = 720 - 4 * lon - solar(jd0 + 0.5)[1]  # UT minutes, first guess
    for _ in range(4):  # iterate: evaluate the sun at the event time itself
        decl, eqt = solar(jd0 + noon / 1440)
        noon = 720 - 4 * lon - eqt
    decl, eqt = solar(jd0 + noon / 1440)
    lr, dr = math.radians(lat), math.radians(decl)
    cosH = (math.cos(math.radians(90.833)) / (math.cos(lr) * math.cos(dr))) - math.tan(lr) * math.tan(dr)
    if abs(cosH) > 1:
        return None, None, noon + 60 * tz, eqt, decl
    H = math.degrees(math.acos(cosH))
    r, s = noon - 4 * H, noon + 4 * H
    for _ in range(3):  # refine each event with the sun at that moment
        dr = math.radians(solar(jd0 + r / 1440)[0]); c = math.cos(math.radians(90.833)) / (math.cos(lr) * math.cos(dr)) - math.tan(lr) * math.tan(dr)
        r = (720 - 4 * lon - solar(jd0 + r / 1440)[1]) - 4 * math.degrees(math.acos(max(-1, min(1, c))))
        dr = math.radians(solar(jd0 + s / 1440)[0]); c = math.cos(math.radians(90.833)) / (math.cos(lr) * math.cos(dr)) - math.tan(lr) * math.tan(dr)
        s = (720 - 4 * lon - solar(jd0 + s / 1440)[1]) + 4 * math.degrees(math.acos(max(-1, min(1, c))))
    return r + 60 * tz, s + 60 * tz, noon + 60 * tz, eqt, decl


def hm(m):
    m = round(m)
    return f"{m // 60}:{m % 60:02d}"


days = [START + dt.timedelta(d) for d in range((END - START).days + 1)]
out = {"dates": [d.isoformat() for d in days], "towns": []}
for name, lat, lon, tz, cc in TOWNS:
    rows = [sun_times(d, lat, lon, tz) for d in days]
    rise = [round(r[0], 3) for r in rows]; sset = [round(r[1], 3) for r in rows]
    noon = [round(r[2], 3) for r in rows]
    length = [round(s - r, 3) for r, s in zip(rise, sset)]
    # extremes within 1 Dec - 15 Jan (the winter turn), by date of the minimum/maximum
    win = [i for i, d in enumerate(days) if dt.date(2026, 12, 1) <= d <= dt.date(2027, 1, 20)]
    i_es = min(win, key=lambda i: sset[i]); i_lr = max(win, key=lambda i: rise[i])
    i_sd = min(win, key=lambda i: length[i])
    out["towns"].append({"name": name, "lat": lat, "lon": lon, "tz": tz, "cc": cc,
                         "rise": rise, "set": sset, "noon": noon, "len": length,
                         "earliest_sunset": days[i_es].isoformat(), "earliest_sunset_time": hm(sset[i_es]),
                         "latest_sunrise": days[i_lr].isoformat(), "latest_sunrise_time": hm(rise[i_lr]),
                         "shortest_day": days[i_sd].isoformat(), "shortest_len": length[i_sd]})
# equation of time & declination (location independent), 2026-11-01..2027-02-28
eq = [solar(julian_day(d.year, d.month, d.day) + 0.5) for d in days]
out["eqt"] = [round(e[1], 3) for e in eq]
out["decl"] = [round(e[0], 4) for e in eq]
(OUT / "sun.json").write_text(json.dumps(out, separators=(",", ":")))

for t in out["towns"]:
    print(f"{t['name']:18s} earliest sunset {t['earliest_sunset']} {t['earliest_sunset_time']}  "
          f"latest sunrise {t['latest_sunrise']} {t['latest_sunrise_time']}  "
          f"shortest day {t['shortest_day']} {hm(t['shortest_len'])}")

# optional cross-check with astral
try:
    from astral import LocationInfo
    from astral.sun import sun
    import zoneinfo
    worst = 0
    for t in out["towns"][:7]:
        li = LocationInfo(t["name"], "DK", "UTC", t["lat"], t["lon"])
        for i in range(0, len(days), 5):
            s = sun(li.observer, date=days[i])
            r = s["sunrise"].hour * 60 + s["sunrise"].minute + s["sunrise"].second / 60 + 60 * t["tz"]
            ss = s["sunset"].hour * 60 + s["sunset"].minute + s["sunset"].second / 60 + 60 * t["tz"]
            worst = max(worst, abs(r - t["rise"][i]), abs(ss - t["set"][i]))
    print(f"astral cross-check: worst difference {worst:.2f} min")
except ImportError:
    print("astral not installed; skipping cross-check")
