# Coalition builder (real data: Statistics Denmark StatBank)

`python3 analysis/build.py` downloads (cached in `analysis/.cache/`) FVKOM (votes per party and kommune, 2007-2026), FVKAND (elected candidates = official mainland seats) and FVPANDEL (vote shares, cross-check) and writes `data/elections.json` and `data/kommuner2026.json`.

- **Model:** parties with >= 2 % of valid votes share 175 seats by largest remainder (Hare quota), nationally. Constituency vs compensatory split is not modelled (the compensatory seats make the national result proportional, so party totals are national).
- **Validation (printed by build.py):** exact match to the official seats in 2007, 2011, 2015, 2019 and 2026 (175/175); 2022 is off by one seat for two parties (A 49 vs 50, V 24 vs 23). Largest vote-share difference vs FVPANDEL 2026: 0.05 pp.
- **2026 facts used:** 3,567,625 valid votes; 2 % line = 71,353 votes; H cleared it by about 4,576 votes (71,352.5 line), Å by 20,418.
- The swing search (cheapest voter swing, over the sources offered, giving a group a majority of the 175 mainland seats (88; 90 of 179 if the North Atlantic seats are assigned)) runs in the browser (`index.html`).
