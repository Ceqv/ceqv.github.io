# white-christmas-odds review

## Fixed
- Map card no longer sits alone in a wide empty card: now half width next to a new "threshold decides everything" chart (years reaching each coverage threshold, your slider highlighted), which directly visualises the sensitivity the write-up claims.
- N-year chart: 50 % reference line and a dynamic takeaway title ("even odds take about N years"); the three near-identical curves are unchanged because the data say so.
- Comparison strip title now states the takeaway (nine official white Christmases in 110 years, none since 2010).
- No console errors; light/dark checked.

## Ideas
1. TOP PICK: Backtest the Beta-Binomial against DMI data: walk-forward predictive log score for different era splits and prior strengths (model upgrade + honest answer to "is the recent era different?"). Source: existing DMI obs. Effort S.
2. Add depth-based definitions (>=1 cm / >=5 cm, afternoon obs) and a toggle for time of day via DMI metObs snow_depth_man/snow_cover. Source: opendataapi.dmi.dk. Effort M.
3. Animated 1971-2025 station map with play button and area-weighted (Voronoi-ish grid) coverage instead of station share. Source: DMI. Effort M.
4. Temperature-conditioned odds: logistic regression of snow event on 24 Dec mean temp and the preceding 5 days, then plug in forecast scenarios. Source: DMI climateData. Effort M.
5. Add Greenland/Faroes or Swedish SMHI comparison via other open data. Effort L, reachability unchecked.
