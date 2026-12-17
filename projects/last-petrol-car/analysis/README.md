# When will the last petrol car leave Danish roads?

`python3 analysis/build.py` downloads four Statistics Denmark StatBank tables (cached in `analysis/.cache/`) and writes `data/lpc.json`:
BIL51 (new passenger-car registrations by fuel, monthly), BIL52 (stock by fuel, monthly), BIL10 (stock 1 Jan by fuel) and BIL21 (stock 1 Jan by age x fuel).

- **Model:** annual cohort model, 4 fuel classes x ages 0-24 + 25+. Survival by age from cohort ratios 2011-2025 (hazard forced non-decreasing), fleet follows a growth path, new registrations fill the gap, electric share follows a logistic fit up to a cap. The same model runs in the browser (`index.html`); `simulate()` here is the reference.
- **Calibration:** scrappage speed and used-EV imports are set so the model reproduces the November 2026 stock. One-year-ahead petrol errors from earlier years: under 1.1 %, diesel about 2.5 %.
- **Findings (default settings):** fleet 50 % electric in 2031, 90 % in 2041, everyday petrol cars (under 25 years) below 100,000 in 2044. If even 2 % of new cars are not electric, petrol never reaches zero. Cars aged 25+ barely leave the data (about 3 % a year), so old-timers outlive everyday petrol cars.
- **Caveats:** plug-in hybrids are coded petrol/diesel at registration but have their own stock class; the 25+ survival and the S-curve plateau are extrapolations.
