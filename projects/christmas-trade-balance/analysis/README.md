# christmas-trade-balance

**Question:** Is Denmark a net exporter of Christmas?

`python3 analysis/build.py` downloads Statistics Denmark (StatBank) tables **KN8Y** (annual foreign trade by CN8 code and country) and **KN8MEST** (monthly totals), plus World Bank population (`datasets/population`), caches them in `analysis/.cache/` and writes `data/trade.json` (about 35 KB).

Six explicit CN8 codes: 06042020 fresh Christmas trees (data from 2012), 06042040 conifer branches, 94053100 LED tree lights, 94053900 other electric tree lights, 95051010 glass Christmas articles, 95051090 other Christmas articles (excl. candles, stands, trees, lights).

Values are export/import values at the border, not retail prices.

**Findings (2025):** exports 1,300 mio. kr., imports 321 mio. kr., net +979 mio. kr. Trees alone: 7.9 million exported, 892 mio. kr. (113 kr. each). Tree lights are the one net-import item. Denmark also re-exports and imports almost equal amounts of "other Christmas articles".
