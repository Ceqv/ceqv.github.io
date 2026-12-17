# salary-guess

Hourly earnings by occupation (DISCO-08, 4 digits), Denmark 2025, from Statistics Denmark table LONS20
(all sectors, all forms of pay, "earnings in DKK per hour worked" and number of full-time employees, by sex).

Run: `python3 analysis/build.py` (downloads English and Danish CSV into `.cache/`, writes `data/salary.json`).

Findings: 230 occupations with at least 1,000 full-time employees; best-paid common job pays about 4.8x the worst-paid;
always guessing the best constant wage (about 359 kr./h) misses by about 21 %; within the same occupation the median
women-vs-men gap is about -5 %, against -9 % across all employees.
