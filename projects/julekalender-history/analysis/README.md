# Danish TV julekalendere

`python3 analysis/build.py` -> `data/calendars.json`.

Dataset v2: 71 original DR and TV 2 premieres. The first 35 follow lex.dk; 36 were added from skjalden.com channel lists (cross-checked with icheckmovies, kb.dk, an AAU thesis). Tags, settings and descriptions are my own. A second tagger (fixed keyword regexes, `RULES` in build.py) and a comedy-decline test (Fisher, bootstrap over calendars, all-cuts permutation, Cohen kappa) were added; headline: comedy 13/53 before 2008, 0/18 after, bootstrap CI excludes zero, but the all-cuts permutation p is 0.09, so not significant once the post-hoc cut is accounted for.

Analysis: theme counts per decade, theme co-occurrence matrix, TF-IDF (scikit-learn) + KMeans (k=4) on titles + my descriptions. Because the text is my own, clusters mostly reflect my wording (series names, "comedy", "time travel"), not an independent signal.
Findings: family and magic dominate; nisser peak in the 1980s-90s and vanish after 2003; time travel only appears from 2003.
