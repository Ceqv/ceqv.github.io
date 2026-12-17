# time-in-the-market review

## Fixed
- Default start year was 1900 while the hero and insights quote full-sample (1871) numbers; now defaults to 1871 so KPIs match the text.
- Insight 3 claimed the nominal/real toggle changes the lines in the last chart, but that chart always shows both; reworded to say what the toggle really changes.
- No console errors; light and dark verified.

## Expansion ideas (wow per effort)
1. **TOP PICK: "Miss the N best days/months" simulator.** Slider removes the best N months (or the worst N) and shows the growth curve and CAGR collapse; makes the timing-vs-time argument vivid. Data: existing Shiller monthly series (GitHub raw). Effort S.
2. **Danish investor view: C25/MSCI World in DKK, with real wealth tax/ASK vs. lagerbeskatning.** Wealth-after-tax comparison for Danish rules. Data: StatBank (api.statbank.dk) for CPI (PRIS), plus parameterised tax rates as sliders. Effort M.
3. **Regular saver vs lump sum.** Monthly DCA vs lump sum across all start months, win-rate and regret chart. Data: Shiller series. Effort S.
4. **Bootstrap/block-bootstrap fan chart** of future 10-20y outcomes with block length slider, to address overlapping-window dependence honestly. Data: simulation on Shiller series. Effort M.
5. **Behaviour gap model:** simulate an investor who sells after a -20% drawdown and re-enters after N months of recovery; compare to buy-and-hold. Data: simulation. Effort M.
