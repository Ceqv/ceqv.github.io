# Juleferie optimiser (computed from calendar rules, no data download)

`python3 analysis/build.py` writes `data/calendar.json`:
- Danish public holidays 2020-2042 from the rules (Easter via the Anonymous Gregorian algorithm; store bededag only up to 2023), cross-checked against PyPI `holidays` (`pip install holidays`, optional);
- a reference table of the optimiser's answers (year x 24/12 toggle x 31/12 toggle x 0-10 feriedage). The page runs the same optimiser live in JavaScript and checks itself against this table.

Optimiser: longest run of days off that contains 25 December inside 1 Dec - 31 Jan, costing at most K ordinary working days (ties: fewer days booked, earlier start).

Findings (24 and 31 Dec off): 3 feriedage give 11 days in 2026 and between 6 and 12 across 2020-2040, depending on the weekday of 24 Dec.
