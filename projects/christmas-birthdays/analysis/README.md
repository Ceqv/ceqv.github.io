# Christmas birthdays (real data, Statistics Denmark)

`python3 analysis/build.py` downloads (cached in `analysis/.cache/`) and writes `data/cb.json` (~110 kB):

- **FODDAG**: live births by day of birth x month x year, 2007-2025 (1.146 million births). 29 Feb exists in 5 of 19 years, so every calendar day is reported as a *per-occurrence mean*.
- **BEV3A** (series B02): monthly live births 1901-2026M09, turned into births per day (days-in-month adjusted) and indexed to the era average for 1901-30, 1950-79 and 1995-2025.

Two indices per calendar day:

- **raw** = mean births on that date / mean births on any date-year (165.1).
- **adjusted** = actual births / births expected from a Poisson GLM `births ~ year-month + weekday`, fitted on ordinary days only (fixed holidays, Easter-linked days and Store bededag excluded), so weekday mix and season drop out.

Findings: 24 Dec is the rarest of 366 days (raw 67 %, adjusted 71 %), then 25 Dec (70 / 74 %), 1 Jan (73 / 75 %), 26 Dec (74 / 78 %), 31 Dec (80 / 84 %). Saturday and Sunday run 14 and 18 % below Monday (weekday factors 0.86 / 0.82). The birth-month peak moved from March-April (1901-30, 1950-79) to July (1995-2025).
