# global-temperature review

## Fixed
- KPI "Warming since 1970 +0.20 C" was ambiguous: now "Warming rate since 1970, +0.20 C/decade".
- "Years warmer than X" bar chart showed raw counts with empty decades: now share of each decade's years with years/total labels.
- STL panel taller with fewer ticks so the seasonal and remainder axes no longer collide; model names capitalised in titles/KPI notes.
- Checked insight numbers against build output (rate 0.20/decade since 1970, 0.03 before, break 1974-75): consistent.

## Ideas
1. TOP PICK: Danish angle: DMI climateData countryValue mean_temp annual series vs global, showing Denmark warming faster than the globe, with the same STL/piecewise stack and a "warming stripes for Denmark" toggle. Source: opendataapi.dmi.dk. Effort S-M.
2. Carbon-budget remaining-years calculator: slider for emissions pathway and TCRE gives crossing date, compared with the statistical crossing. Source: simulation with documented assumptions. Effort M.
3. Remove ENSO/volcano/solar effects by regression (MEI from a reachable GitHub dataset if present) to show the "adjusted" trend. Effort M.
4. Backtest forecast models: refit up to 1990/2000/2010 and score the forecasts against what happened. Source: same data. Effort S.
5. Bayesian changepoint (PyMC-free, grid posterior) for the breakpoint year instead of a point estimate. Effort S.
