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
 (1993, "Andersens Julehemmelighed", "TV 2", [H], "historical", "Adult calendar about a secret linked to the author Hans Christian Andersen."),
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
df = pd.DataFrame(R, columns=["year", "title", "channel", "tags", "setting", "desc"])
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
# Is "no comedies since 2008" real? Fisher exact on my tags, post-hoc cut at the gap -> treat p as descriptive only.
from scipy.stats import fisher_exact
pre, post = df[df.year < 2008], df[df.year >= 2008]
cp, cq = int(pre.tags.apply(lambda t: C in t).sum()), int(post.tags.apply(lambda t: C in t).sum())
comedy_test = dict(cut=2008, pre_n=len(pre), pre_comedy=cp, post_n=len(post), post_comedy=cq, fisher_p=float(fisher_exact([[cp, len(pre)-cp], [cq, len(post)-cq]])[1]))
print(comedy_test)
print(by_dec); print(co)
print(ex.tags.value_counts(), (df.channel.value_counts()))

out = dict(themes=THEMES, calendars=[dict(year=int(r.year), title=r.title, channel=r.channel, tags=r.tags, setting=r.setting, desc=r.desc, cluster=int(r.cluster)) for r in df.itertuples()],
           clusters=[dict(id=i, top_terms=cl_terms[i]) for i in range(4)], by_decade=by_dec.reset_index().to_dict("list"),
           cooccurrence=co.values.tolist(), jaccard=np.where(np.isnan(jac), None, np.round(jac, 4)).tolist(), lift=np.where(np.isnan(lift), None, np.round(lift, 3)).tolist(), comedy_test=comedy_test, source="lex.dk/tv-julekalender")
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print(len(df), "calendars; wrote", OUT)
