# christmas-hot100

US Billboard Hot 100 (not Danish), 1958-08-02 to 2021-05-29. The last complete holiday season in the data is 2020.

`python3 analysis/build.py` downloads two tidytuesday files (cached in `.cache/`), identifies holiday recordings
(Christmas keyword in the title plus a seasonal-chart-timing test, plus the 2019 `christmas_songs.csv` list; 8 obvious false positives removed by hand),
and writes `data/holiday.json`: every chart week from 1 Nov to 10 Jan with the holiday entries and positions.

Findings: Dec weeks of 1958-62 averaged 5-8 holiday songs, then 1963-2011 almost none (0-2; Billboard moved Christmas records off its main charts from Nov 1963 and until Dec 1998 songs without a commercial single were ineligible, so this is largely a chart-rule effect), and Christmas week 2020 had 24 of the 100.
The weekly average in December rose from about 2 (2011-17) to 10 (2018), 12 (2019) and 20 (2020).
Caveats: "years since first Hot 100 week" is a floor on a song's real age; the holiday list is a heuristic; the cause of the 1963 drop is not in the data.
