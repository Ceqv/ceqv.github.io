# risalamande-almond: review

## Fixed
- Chart and KPI now agree: the bar matching your current seat / serving / strategy reuses the 20,000-game KPI run, other bars use 8,000+ games (before, "Follow the crowd" showed 13.3% in the strategy chart vs 12.5% in the KPI purely from noise).
- Hider game: the "8 guests" curve was hidden under "Your table" (identical at the default); it is now dropped when it equals your table, colours stay fixed per table size, and the "others finish" label no longer collides with the legend.
- Lede no longer hardcodes a stale "18%"; it is computed from the default scenario (about 21%).
- Ingredient price-change bars sorted biggest riser first; subtitle now says the bowl-share is in the hover (it claimed it was shown).
- "Which serving finds it" x-axis shows every serving number; "edge vs fair" colouring threshold made consistent with its "within noise" note.

## Expansion ideas (wow per effort)
1. **TOP PICK: Spoon-by-spoon animated bowl.** Render the bowl as a grid of cells, play the serving order and watch the almond's cell get hit; add a "stir" vs "dig" visual. Makes the model tangible and shareable. Data: simulation. Effort M.
2. **Real Danish dairy and sugar prices over time with a decomposition.** Add a Laspeyres-style contribution waterfall (which ingredient drove the inflation per year) and a "risalamande index vs headline CPI" back to 2000 using more PRIS01 items. Data: api.statbank.dk (PRIS01). Effort S.
3. **Bayesian "where is the almond" game.** Simulate the observed dessert: after each guest reports no almond, show the posterior for the remaining guests (exact, simple). Interesting because the poker-face game gets a decision-theoretic twist. Data: simulation. Effort M.
4. **Nash equilibrium of seconds.** Treat the number of spoons as a game among n guests with a finite bowl; compute the symmetric equilibrium by best-response iteration. Shows the tragedy-of-the-commons in greed. Data: simulation. Effort M.
5. **Fit the tell rate.** Replace the invented tell-rate with a small survey or a user-recorded "how long did your family hold out" input stored locally. Data: user input. Effort S.
