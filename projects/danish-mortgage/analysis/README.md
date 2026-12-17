# Danish mortgage simulator: analysis

Clean reference implementation of a simplified realkredit engine.

- `mortgage.py` - annuity maths, fixed vs adjustable (F-kort/F3/F5) schedules, optional interest-only (afdragsfri), bidragssats, Vasicek short-rate Monte Carlo, bond buy-back price and kursgevinst. Conventions are in the module docstring.
- `test_mortgage.py` - `cd analysis && python3 -m pytest -q` (10 tests: known annuity value, amortisation to zero, IO phase, flat adjustable == fixed, price/kursgevinst, Vasicek moments).
- `build.py` - exports `data/default_scenario.json`; the dashboard re-implements the same logic in JavaScript and shows a parity check against these numbers.

All rates are assumptions the user sets; nothing here is a market quote. No taxes (rentefradrag), no loan fees (kurtage, stiftelsesprovision), no refinancing-auction spread, nominal DKK.
