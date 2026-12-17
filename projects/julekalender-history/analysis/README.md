# Danish TV julekalendere

`python3 analysis/build.py` -> `data/calendars.json`.

Dataset: 35 original premieres (DR1 and TV 2), year/title/channel taken from lex.dk's list "tv julekalender". Theme tags, setting and descriptions are my own classification and short summaries (title + general knowledge), so they may contain errors; corrections welcome. No rerun counts (not available). Reruns, DR2/adult late-night shows and anything uncertain were dropped.

Analysis: theme counts per decade, theme co-occurrence matrix, TF-IDF (scikit-learn) + KMeans (k=4) on titles + my descriptions. Because the text is my own, clusters mostly reflect my wording (series names, "comedy", "time travel"), not an independent signal.
Findings: family and magic dominate; nisser peak in the 1980s-90s and vanish after 2003; time travel only appears from 2003.
