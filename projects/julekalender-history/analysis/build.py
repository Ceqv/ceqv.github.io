"""Danish TV julekalendere: curated dataset -> theme counts, co-occurrence, TF-IDF keyword clusters.
Run: python3 analysis/build.py   ->  data/calendars.json

PROVENANCE. Year / title / channel come from the list on lex.dk ("tv-julekalender", Den Store Danske), original
premieres only (reruns, DR2/DR Ramasjang/adult late-night series and anything I was unsure about are left out).
Theme tags, setting and the one-line descriptions are MY OWN classification/summaries from the titles and general
knowledge, not an official catalogue: some may be wrong. Rerun counts were not available and are omitted.
The TF-IDF clustering runs on those self-written descriptions, so it mostly recovers my own wording.
"""
import json, pathlib, itertools
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "calendars.json"
N, T, M, F, H, C = "nisser", "time travel", "magic", "family", "historical", "comedy"
# (year, title, channel, tags, setting, own short description)
R = [
 (1963, "Nisserne Tim og Tam", "DR", [N], "fantasy", "Early children's calendar about two nisser, Tim and Tam."),
 (1972, "Noget om Nisser", "DR", [N], "fantasy", "Calendar about nisser, the Danish Christmas folklore creatures."),
 (1974, "Jullerup Færgeby", "DR", [F, C], "contemporary", "Comedy calendar set in a small ferry town with quirky local characters."),
 (1979, "Jul i Gammelby", "DR", [F], "contemporary", "Calendar set in the small community of Gammelby around Christmas preparations."),
 (1984, "Nissebanden", "DR", [N, F, C], "fantasy", "A band of mischievous nisser living alongside a human family at Christmas."),
 (1986, "Jul på Slottet", "DR", [F, C], "contemporary", "Christmas comedy set in a castle and among the people who live and work there."),
 (1989, "Nissebanden i Grønland", "DR", [N, F], "fantasy", "The nisser gang continues, this time on an adventure in Greenland."),
 (1990, "Trolderik og Nisserne", "TV 2", [N, M], "fantasy", "Children's calendar with the troll Trolderik and the nisser."),
 (1991, "The Julekalender", "TV 2", [C], "contemporary", "Adult comedy calendar that became a cult classic, still rerun every year on TV 2 Charlie."),
 (1993, "Andersens Julehemmelighed", "TV 2", [C], "contemporary", "Adult comedy in which a lazy Santa must win over the anti-Christmas Andersen family to keep his job (corrected in v3 from thelocal.dk; was tagged historical)."),
 (1994, "Alletiders Jul", "TV 2", [M, F], "fantasy", "First in the Alletiders series, a family fantasy Christmas calendar."),
 (1995, "Alletiders Nisse", "TV 2", [N, M, F], "fantasy", "Alletiders series entry centred on a nisse."),
 (1996, "Krummernes Jul", "TV 2", [F, C], "contemporary", "Family comedy calendar with the Krumme family."),
 (1996, "Bamses Julerejse", "DR", [F, M], "fantasy", "Journey calendar with the cartoon bear Bamse and his friend Kylling."),
 (1997, "Alletiders Julemand", "TV 2", [M, F], "fantasy", "Alletiders series entry centred on Santa Claus."),
 (1998, "Brødrene Mortensens Jul", "TV 2", [F, C], "contemporary", "Family comedy about the Mortensen brothers at Christmas."),
 (1999, "Olsen-Bandens Første Kup", "TV 2", [C, H], "historical", "Prequel comedy showing how the Olsen Gang's first heist came about."),
 (2000, "Jul på Kronborg", "DR", [H, F], "historical", "Calendar set at Kronborg castle, drawing on the castle's history."),
 (2000, "Pyrus i Alletiders Eventyr", "TV 2", [M, F], "fantasy", "Alletiders series entry following the character Pyrus through fairy tales."),
 (2003, "Nissernes Ø", "DR", [N, M], "fantasy", "Calendar about an island inhabited by nisser."),
 (2003, "Jesus & Josefine", "TV 2", [T, H, F], "fantasy", "Time-travel calendar in which a girl meets Jesus in Biblical times."),
 (2005, "Jul i Valhal", "TV 2", [M, C], "fantasy", "Comic calendar set among the Norse gods in Valhalla."),
 (2006, "Absalons Hemmelighed", "DR", [H, F], "historical", "Mystery calendar about a secret from the medieval bishop Absalon."),
 (2007, "Jul i Svinget", "DR", [F, C], "contemporary", "Family comedy set in a residential street (Svinget)."),
 (2011, "Ludvig og Julemanden", "TV 2", [M, F], "fantasy", "Calendar in which the puppet character Ludvig helps Santa Claus."),
 (2013, "Tvillingerne og Julemanden", "TV 2", [M, F], "fantasy", "Twins get involved with Santa Claus and his Christmas work."),
 (2014, "Tidsrejsen", "DR", [T, F], "fantasy", "Children travel through time in a Christmas adventure."),
 (2016, "Den Anden Verden", "DR", [M], "fantasy", "Fantasy calendar in which characters enter another, hidden world."),
 (2017, "Tinkas Juleeventyr", "TV 2", [M, F], "fantasy", "Fantasy adventure calendar around the girl Tinka."),
 (2019, "Tinka og Kongespillet", "TV 2", [M, F], "fantasy", "Tinka sequel about a kingdom and its royal game."),
 (2022, "Tinka og Sjælens Spejl", "TV 2", [M, F], "fantasy", "Tinka sequel built around a magical mirror."),
 (2023, "Det Magiske Tivoliteater", "DR", [M, F], "contemporary", "Calendar set in Tivoli's theatre with magical events."),
 (2023, "Valdes Jul – Skovens Vogter", "TV 2", [M, F], "fantasy", "Valdes Jul series entry about the guardian of the forest."),
 (2024, "Tidsrejsen 2", "DR", [T, F], "fantasy", "Sequel to Tidsrejsen: another time-travel adventure for children."),
 (2025, "Valdes Jul – Vintermiraklet", "TV 2", [M, F], "fantasy", "Valdes Jul series entry about a winter miracle."),
]

# --- Added in v2: calendars verified against skjalden.com's channel-by-year list (DR / TV 2 only, reruns excluded), with titles
# cross-checked in icheckmovies.com, kb.dk and an AAU thesis where those mention them. Titles/years/channels are sourced; tags,
# setting and descriptions are mine and deliberately cautious ("n/a" setting where I do not know the plot). Not added: entries whose
# channel was ambiguous across sources (Den hemmelige tunnel, 1997), compilations (Kalenderkavalkade, 1987), anything from 2020 on I could not verify.
R += [
 (1962, "Historier fra hele verden", "DR", [F], "n/a", "The first Danish TV calendar: children's stories from around the world."),
 (1964, "Bonus og Minus", "DR", [F], "n/a", "Early children's calendar; I know little more than the title."),
 (1965, "Juleteatret - Kasper og Lisette", "DR", [F], "n/a", "Children's Christmas theatre with the characters Kasper and Lisette."),
 (1966, "Kaninen Langøre", "DR", [F], "n/a", "Short children's calendar about a rabbit, Langøre."),
 (1966, "Hvordan man opdrager sine forældre", "DR", [F, C], "contemporary", "Children's calendar in which kids try to bring up their parents."),
 (1966, "Det store træ", "DR", [F], "n/a", "Short children's calendar; I know little more than the title."),
 (1966, "Jul på Skovly", "DR", [F], "contemporary", "Children's calendar set at a place called Skovly at Christmas."),
 (1967, "Kender du Decembervej?", "DR", [F], "contemporary", "Children's calendar set on a street, Decembervej, and its residents."),
 (1968, "Besøg på Decembervej", "DR", [F], "contemporary", "Follow-up to Kender du Decembervej?, visiting the same street."),
 (1969, "De to i Ledvogterhuset", "DR", [F], "contemporary", "Children's calendar about two people living in a railway crossing keeper's house."),
 (1970, "Hvad en møller kan komme ud for", "DR", [F], "n/a", "Children's calendar about the experiences of a miller."),
 (1971, "Hos Ingrid og Lillebror", "DR", [F], "contemporary", "Children's calendar about siblings Ingrid and Lillebror."),
 (1973, "Vinterbyøster", "DR", [F], "n/a", "Children's calendar; I know little more than the title."),
 (1975, "Vumserne og juleforberedelser", "DR", [F], "fantasy", "Children's calendar about the Vumser creatures preparing for Christmas."),
 (1977, "Kikkebakke Boligby", "DR", [F], "contemporary", "Calendar set in a housing estate and the lives of its residents."),
 (1978, "Fru Pigalopp og juleposten", "DR", [F], "contemporary", "Children's calendar about Mrs Pigalopp and the Christmas mail."),
 (1980, "Jul og grønne skove", "DR", [F], "n/a", "Children's calendar; I know little more than the title."),
 (1981, "Torvet", "DR", [F], "contemporary", "Calendar set around a town market square and the people there."),
 (1982, "Tryksen", "DR", [F], "n/a", "Children's calendar; I know little more than the title."),
 (1985, "Eldorado for dyr", "DR", [F], "n/a", "Children's calendar with animals as the theme, going by the title."),
 (1988, "Cirkus Julius", "DR", [F], "contemporary", "Calendar set in a circus."),
 (1990, "Jul i den gamle trædemølle", "TV 2", [C], "contemporary", "Adult calendar set around an old treadmill; a comedy as far as I know."),
 (1991, "Trolderiks julekalender", "TV 2", [M, F], "fantasy", "Children's calendar with the troll Trolderik."),
 (1992, "Trolderiks posthule", "TV 2", [M, F], "fantasy", "Children's calendar with the troll Trolderik, now at his post cave."),
 (1992, "Skibet i skilteskoven", "TV 2", [F, M], "fantasy", "Children's adventure calendar about a ship in a forest of signs."),
 (1993, "Jul i Juleland", "TV 2", [M, F], "fantasy", "Children's fantasy calendar set in Christmas land."),
 (1995, "Hallo, det er jul", "DR", [F], "n/a", "Children's calendar; I know little more than the title."),
 (1995, "Juletestamentet", "TV 2", [C], "contemporary", "Adult comedy calendar built around a Christmas will."),
 (1997, "Gufol Mysteriet", "TV 2", [C], "contemporary", "Adult mystery comedy calendar around the Gufol mystery."),
 (2008, "Mikkel og guldkortet", "TV 2", [F], "contemporary", "Children's adventure calendar about a boy, Mikkel, and a gold card."),
 (2009, "Pagten", "DR", [M, F], "fantasy", "Mystery calendar built around a pact, with fantasy elements."),
 (2010, "Sebastians jul", "DR", [F], "contemporary", "Calendar about a boy, Sebastian, at Christmas."),
 (2012, "Julestjerner", "DR", [F], "contemporary", "Family calendar about Christmas stars."),
 (2015, "Juleønsket", "TV 2", [M, F], "fantasy", "Family fantasy calendar about a Christmas wish."),
 (2017, "Snefald", "DR", [M, F], "fantasy", "Fantasy family calendar about snowfall and winter magic."),
 (2018, "Theo & den magiske talisman", "DR", [M, F], "fantasy", "Children's adventure with a boy, Theo, and a magical talisman."),
]
# --- v3: original premieres added for 2011-2026 (title/year/channel from lex.dk's year-by-year list, where "(R)" = rerun is excluded; Kometernes Jul
# and Julehjertets Hemmelighed plots from thetvdb.com; 2026 entries from thelocal.dk). DR Ramasjang counts as DR. Features/tags stay cautious.
R += [
 (2011, "Hotel Krølle på halen", "DR", [F], "n/a", "DR Ramasjang children's calendar; I know little more than the title."),
 (2017, "Ramajetternes Jul", "DR", [F], "n/a", "DR Ramasjang calendar: the Ramajetterne await a package from Santa Claus at Ramasjang Airport."),
 (2018, "Selmas Saga", "DR", [F], "n/a", "DR Ramasjang children's calendar; I know little more than the title."),
 (2019, "Storm på Stillevænget", "DR", [F], "n/a", "DR Ramasjang children's calendar; I know little more than the title."),
 (2020, "Julefeber", "DR", [F], "n/a", "DR1 calendar; I know little more than the title."),
 (2021, "Kometernes Jul", "TV 2", [F], "n/a", "Four friends at an astrophysics camp; two are teleported to Planet 9 and the others try to bring them home (adventure/sci-fi for children and families)."),
 (2022, "Julehjertets Hemmelighed", "DR", [M, F], "fantasy", "A girl and her elf friend try to make a magical Christmas heart so they can keep seeing each other."),
 (2023, "En hæderlig jul", "DR", [F], "n/a", "DR Ramasjang children's calendar; I know little more than the title."),
 (2025, "Troldetider", "DR", [F], "n/a", "DR Ramasjang children's calendar; I know little more than the title."),
 (2026, "Den Store Julefortælling", "DR", [N, M, F], "contemporary", "Family fantasy about siblings who bring a nisse named Rolfe to life in a small town."),
 (2026, "I Nissernes Tjeneste", "TV 2", [N, F], "contemporary", "Family adventure: a normal-looking family is really nisser working undercover and the kids must rescue their kidnapped parents."),
]
df = pd.DataFrame(R, columns=["year", "title", "channel", "tags", "setting", "desc"])
df = df.sort_values(["year", "title"]).reset_index(drop=True)
df["decade"] = df.year // 10 * 10
THEMES = [N, T, M, F, H, C]
ex = df.explode("tags")
by_dec = ex.pivot_table(index="decade", columns="tags", values="title", aggfunc="count", fill_value=0).reindex(columns=THEMES, fill_value=0)
by_dec = by_dec.reindex(range(df.decade.min(), df.decade.max() + 10, 10), fill_value=0)
co = pd.DataFrame(0, index=THEMES, columns=THEMES)
for tg in df.tags:
    for a, b in itertools.product(tg, tg): co.loc[a, b] += 1

# TF-IDF + KMeans on my own descriptions (+ titles). Simple, illustrative.
docs = (df.title + ". " + df.desc).str.lower()
vec = TfidfVectorizer(stop_words="english", min_df=2, ngram_range=(1, 1))
X = vec.fit_transform(docs)
km = KMeans(n_clusters=4, n_init=20, random_state=0).fit(X)
terms = np.array(vec.get_feature_names_out())
cl_terms = [terms[np.argsort(-km.cluster_centers_[i])[:4]].tolist() for i in range(4)]
df["cluster"] = km.labels_
print(df.groupby("cluster").title.apply(lambda s: ", ".join(s)).to_string()); print(cl_terms)
# Normalised co-occurrence (diagonal masked): Jaccard = both / either; lift = P(a,b) / (P(a) P(b)), >1 = go together more than chance.
n = len(df); tot = np.diag(co.values).astype(float)
jac = co.values / (tot[:, None] + tot[None, :] - co.values); lift = co.values * n / np.outer(tot, tot)
for m in (jac, lift): np.fill_diagonal(m, np.nan)
print(pd.DataFrame(jac, THEMES, THEMES).round(2)); print(pd.DataFrame(lift, THEMES, THEMES).round(2))
# ---- Second, independent-ish tagging pass: deterministic keyword rules on title + my one-line description (rules fixed here, no tuning).
import re
RULES = {N: r"\bnisse|\bnisser|tim og tam|gnome", T: r"time[- ]travel|through time|tidsrejse", M: r"magic|fantasy|troll|wish|fairy|santa|julemand|norse|enchant|talisman|mirror|wizard|hidden world|pact|eventyr",
         F: r"family|children|child|\bboy\b|\bgirl\b|twins|\bkids?\b|siblings", H: r"histor|medieval|castle|century|andersen|biblical|prequel|kronborg|absalon", C: r"comed|funny|comic|joke|farce|humou?r|satire|quirky|mischiev"}
def kw_tags(r): txt = (r.title + " " + r.desc).lower(); return [t for t in THEMES if re.search(RULES[t], txt)]
df["tags_kw"] = [kw_tags(r) for r in df.itertuples()]
from scipy.stats import fisher_exact
def has(tg, t): return df[tg].apply(lambda x: t in x).values.astype(int)
# Cohen's kappa per theme between hand tags and keyword tags
def kappa(a, b):
    po = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()); return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")
agree = {t: dict(kappa=kappa(has("tags", t), has("tags_kw", t)), hand=int(has("tags", t).sum()), kw=int(has("tags_kw", t).sum()), both=int((has("tags", t) & has("tags_kw", t)).sum())) for t in THEMES}
print({t: (round(v["kappa"], 2), v["hand"], v["kw"], v["both"]) for t, v in agree.items()})

# ---- Is the comedy decline real? Cut at 2008 (the observed gap: last hand-tagged comedy 2007) -> post hoc, so also scan all cuts with a permutation max-test.
rng = np.random.default_rng(0); yrs = df.year.values
def cut_stats(y, c, cut): 
    pre, post = y < cut, y >= cut
    return c[pre].mean(), c[post].mean(), int(c[pre].sum()), int(pre.sum()), int(c[post].sum()), int(post.sum())
def test(tag, cut=2008, B=10000):
    c = has(tag, C); p0, p1, kp, npre, kq, npost = cut_stats(yrs, c, cut)
    fp = float(fisher_exact([[kp, npre-kp], [kq, npost-kq]])[1])
    d = np.empty(B); n = len(df)
    for i in range(B):
        ix = rng.integers(0, n, n); yy, cc = yrs[ix], c[ix]; pre, post = yy < cut, yy >= cut
        d[i] = cc[pre].mean() - cc[post].mean() if pre.any() and post.any() else np.nan   # drop in comedy share, resampling calendars
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    # permutation max-test over all cuts with >=8 calendars each side (shuffle comedy labels across years)
    def best(cc):
        m = 0
        for ct in range(1970, 2020):
            pre, post = yrs < ct, yrs >= ct
            if pre.sum() < 8 or post.sum() < 8: continue
            m = max(m, cc[pre].mean() - cc[post].mean())
        return m
    obs = best(c); perm = np.array([best(rng.permutation(c)) for _ in range(2000)])
    return dict(cut=cut, pre_n=npre, pre_comedy=kp, post_n=npost, post_comedy=kq, pre_share=float(p0), post_share=float(p1), fisher_p=fp, drop=float(p0 - p1),
                boot_lo=float(lo), boot_hi=float(hi), boot_share_zero=float(np.nanmean(d <= 0)), scan_best_drop=float(obs), scan_perm_p=float((perm >= obs).mean()))
comedy_hand, comedy_kw = test("tags"), test("tags_kw")
# Robustness: only the 35 calendars of the first release (written before this question was on my mind), and a cut at 1990-2007 vs 2008+ (excluding the 1960s-80s children's calendars)
orig = df.title.isin([r[1] for r in R[:35]]).values
def sub_test(tag, mask, cut=2008):
    c = has(tag, C)[mask]; y = yrs[mask]; pre, post = y < cut, y >= cut
    kp, kq = int(c[pre].sum()), int(c[post].sum())
    return dict(pre=f"{kp}/{int(pre.sum())}", post=f"{kq}/{int(post.sum())}", fisher_p=float(fisher_exact([[kp, pre.sum()-kp], [kq, post.sum()-kq]])[1]))
robust = dict(first_release_hand=sub_test("tags", orig), first_release_kw=sub_test("tags_kw", orig), since1990_hand=sub_test("tags", yrs >= 1990), since1990_kw=sub_test("tags_kw", yrs >= 1990))
comedy_test = dict(hand=comedy_hand, kw=comedy_kw, kappa_comedy=agree[C]["kappa"], robust=robust, cut=2008, n_total=len(df), n_added=len(df) - 35)
# keep the old flat keys the page reads
comedy_test.update({k: comedy_hand[k] for k in ("pre_n", "pre_comedy", "post_n", "post_comedy", "fisher_p")})
print(json.dumps(comedy_test, indent=1))
# Comedy share by era, both taggers (for the chart)
eras = [(1960, 1979), (1980, 1989), (1990, 1999), (2000, 2007), (2008, 2026)]
era_rows = []
for lo_, hi_ in eras:
    m = (yrs >= lo_) & (yrs <= hi_); era_rows.append(dict(label=f"{lo_}-{str(hi_)[2:]}", n=int(m.sum()), hand=int(has("tags", C)[m].sum()), kw=int(has("tags_kw", C)[m].sum())))
print(era_rows)
print(by_dec); print(co)
print(ex.tags.value_counts(), (df.channel.value_counts()))

from features import FEATURES
missing = [t for t in df.title if t not in FEATURES]; assert not missing, missing
out = dict(themes=THEMES, calendars=[dict(**FEATURES[r.title], year=int(r.year), title=r.title, channel=r.channel, tags=r.tags, tags_kw=r.tags_kw, setting=r.setting, desc=r.desc, cluster=int(r.cluster)) for r in df.itertuples()],
           clusters=[dict(id=i, top_terms=cl_terms[i]) for i in range(4)], by_decade=by_dec.reset_index().to_dict("list"),
           cooccurrence=co.values.tolist(), jaccard=np.where(np.isnan(jac), None, np.round(jac, 4)).tolist(), lift=np.where(np.isnan(lift), None, np.round(lift, 3)).tolist(), comedy_test=comedy_test, agreement=agree, comedy_eras=era_rows, source="lex.dk/tv-julekalender + skjalden.com channel lists")
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print(len(df), "calendars; wrote", OUT)
