# julebonus-tax

How much of a Christmas bonus do you keep, and does your kommune matter?

- **Data:** municipal and church tax rates 2007-2027 for all 98 kommuner from Statistics Denmark StatBank table `PSKAT` (real). The national 2026 rules (AM-bidrag, bundskat, mellemskat, topskat, toptopskat, personfradrag, beskaeftigelsesfradrag, skatteloft) are hard-coded assumptions in `build.py` and editable on the page; verify them at skat.dk.
- **Run:** `python3 analysis/build.py` writes `data/rates.json` (downloads once, cached in `analysis/.cache/`).
- `build.py` also holds a reference implementation of the tax function; its `ref` cases are used by the page's JS to check parity.
- Not tax advice: no jobfradrag, pension or other deductions.
