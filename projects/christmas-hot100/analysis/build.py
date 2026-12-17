"""Holiday songs on the Billboard Hot 100, 1958-2020 (US data; the file ends 29 May 2021).

Sources (tidytuesday mirrors of Billboard data):
  billboard.csv        2021-09-14  weekly Hot 100, 1958-08-02 .. 2021-05-29
  christmas_songs.csv  2019-12-24  curated holiday-song chart rows 1958-2017
Holiday song = (title matches a Christmas keyword AND >=75 % of its chart weeks fall 10 Nov-5 Feb)
               OR (listed in christmas_songs.csv AND >=50 % of weeks in that window),
               minus a short manual exclusion list of obvious false positives.
Output: data/holiday.json  (season = year of the 1 Nov start; window 1 Nov .. 10 Jan)
"""
import json, re, urllib.request, pathlib
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = HERE.parent / "data"; OUT.mkdir(exist_ok=True)
BASE = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/"
FILES = {"billboard.csv": BASE + "2021/2021-09-14/billboard.csv", "xmas.csv": BASE + "2019/2019-12-24/christmas_songs.csv"}
for f, u in FILES.items():
    if not (CACHE / f).exists():
        urllib.request.urlretrieve(u, CACHE / f)

b = pd.read_csv(CACHE / "billboard.csv", parse_dates=["week_id"], date_format="%m/%d/%Y")
x = pd.read_csv(CACHE / "xmas.csv")
md = b.week_id.dt.month * 100 + b.week_id.dt.day
b["seas"] = (md >= 1110) | (md <= 205)
g = b.groupby("song_id").agg(song=("song", "first"), perf=("performer", "first"), s=("seas", "mean"),
                             fy=("week_id", lambda s: int(s.min().year)))
KW = (r"christmas|xmas|santa|rudolph|reindeer|jingle bell|sleigh|silent night|holly jolly|mistletoe|\bnoel\b|winter wonderland|"
      r"let it snow|drummer boy|frosty|snowman|holy night|joy to the world|adeste|holidays?\b|chipmunk song|navidad|kalikimaka|"
      r"little saint nick|home for the|most wonderful time|merry|\bsnow\b")
EXCLUDE = {"Back On Holiday", "Holiday", "Thug Holiday", "Amen", "Better Days", "Believe", "Winter World Of Love",
           "It Doesn't Have To Be That Way"}
ok = ((g.song.str.lower().str.contains(KW) & (g.s >= .75)) | (g.index.isin(x.songid) & (g.s >= .5))) & ~g.song.isin(EXCLUDE)
songs = g[ok].sort_values(["fy", "song"])
idx = {sid: i for i, sid in enumerate(songs.index)}
print(len(songs), "holiday recordings")

h = b[b.song_id.isin(idx)].copy()
h["season"] = (h.week_id - pd.Timedelta(days=31 + 0)).dt.year  # placeholder, fixed below
# season = year of the 1 Nov that starts the window; Jan weeks belong to previous year's season
h["season"] = h.week_id.dt.year.where(h.week_id.dt.month >= 11, h.week_id.dt.year - 1)
h = h[(md.loc[h.index] >= 1101) | (md.loc[h.index] <= 110)]
h["k"] = ((h.week_id - pd.to_datetime(h.season.astype(str) + "-11-01")).dt.days // 7)

weeks = {}   # season -> {date -> [(song, pos)]}
for r in h.itertuples():
    weeks.setdefault(int(r.season), {}).setdefault(r.week_id.strftime("%Y-%m-%d"), []).append([idx[r.song_id], int(r.week_position)])
# include empty chart weeks (Hot 100 weeks without a holiday song) so counts are real zeros
allw = b.drop_duplicates("week_id")[["week_id"]]
allw = allw[(allw.week_id.dt.month * 100 + allw.week_id.dt.day >= 1101) | (allw.week_id.dt.month * 100 + allw.week_id.dt.day <= 110)]
seasons = {}
for w in allw.week_id:
    s = int(w.year if w.month >= 11 else w.year - 1)
    if w.year == 2021 and w.month == 1: pass
    d = w.strftime("%Y-%m-%d"); k = int((w - pd.Timestamp(f"{s}-11-01")).days // 7)
    seasons.setdefault(s, []).append({"d": d, "k": k, "e": sorted(weeks.get(s, {}).get(d, []), key=lambda e: e[1])})
for s in seasons: seasons[s].sort(key=lambda w: w["d"])
# the 2021 season is incomplete (file ends in May 2021): drop
seasons = {s: v for s, v in seasons.items() if s <= 2020}

out = {"songs": [{"t": r.song, "a": r.perf, "fy": r.fy} for r in songs.itertuples()],
       "seasons": {str(s): v for s, v in sorted(seasons.items())},
       "first_week": str(b.week_id.min().date()), "last_week": str(b.week_id.max().date())}
(OUT / "holiday.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
print("bytes", (OUT / "holiday.json").stat().st_size)

# --- summary for checking text claims
rows = []
for s, ws in seasons.items():
    dec = [w for w in ws if w["d"][5:7] == "12"]
    n = sum(len(w["e"]) for w in dec)
    old = sum(1 for w in dec for e in w["e"] if int(w["d"][:4]) - out["songs"][e[0]]["fy"] >= 10)
    rows.append((s, len(dec), round(n / max(len(dec), 1), 1), old))
print(pd.DataFrame(rows, columns=["season", "dec_weeks", "avg_per_dec_week", "old_entries"]).to_string(index=False))
