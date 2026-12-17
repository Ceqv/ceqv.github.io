# julefrokost-optimizer: review

## Fixed
- "The price of festivity" plotted kcal against cost while its title and caption talked about festivity, and the plate marker was not on the same scale; it now plots festivity vs cost (exact MILP frontier, de-duplicated step line) and scores your plate with the same 6/4/4 weights so the gap to the frontier is meaningful. Title states a takeaway computed live ("first 100 kr. buy X% of best possible festivity").
- Legends no longer crowd the macro-split and category-price charts (extra top margin).
- Frontier data table de-duplicated.

## Expansion ideas (wow per effort)
1. **TOP PICK: Real nutrient data.** Replace curated kcal/protein with real Frida/USDA values from open datasets, and add vegan and halal/no-pork toggles. Makes the optimizer trustworthy. Data: GitHub raw nutrient datasets (e.g. datasets/ or tidytuesday food data), PyPI packages. Effort M.
2. **Price of the julefrokost plate over time, solved each year.** Re-solve the MILP at every December price vector (already in prices.json) and animate how the optimal plate changes. Data: api.statbank.dk PRIS01. Effort S.
3. **Shadow prices.** Show the Lagrangian-like value of one more kcal, kr. or gram of protein from MILP relaxation. Data: simulation. Effort S.
4. **Multi-guest knapsack.** Share one buffet among k guests with different constraints (kids, vegetarian). Data: curated. Effort L.
5. **Pareto in 3D (cost vs festivity vs kcal).** Contour view of trade-offs. Effort S.
