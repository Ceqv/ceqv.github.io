# lyset-vender: analysis

Pure astronomy, no data download. `python3 analysis/build.py` evaluates the NOAA solar-position algorithm (Meeus) for nine places and every day from 1 Nov 2026 to 28 Feb 2027, and writes `data/sun.json` (sunrise, sunset, solar noon, day length in minutes after local-standard midnight; equation of time and declination per day).

Sunrise/sunset = upper limb at the horizon (zenith 90.833 deg), local standard time (CET for Denmark). If `astral` is installed (`pip install astral`) the script cross-checks against it (worst difference about 0.5 min).

Findings (Copenhagen): earliest sunset 14 Dec (15:37), shortest day 21 Dec (7 h 01 min), latest sunrise 29 Dec (8:39).
