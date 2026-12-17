# candy-power-ranking review

## Fixed
- Added a "flip one trait" chart: predicted win% change from toggling each ingredient on the current design. It updates live, and its title names the best single change. Previously the checkboxes only moved one number.
- Existing charts checked in light, dark and mobile; layout holds, no console errors.
- Noted that the unused partial-dependence output in candy.json could still feed a future chart.

## Expansion ideas
1. **TOP PICK: Candy-genome optimizer.** Search all trait combinations for the highest predicted win% with a plausibility penalty (distance from any real candy), and show the "best realistic invention" plus uncertainty. Data: the existing 538 CSV. Effort M.
2. Bootstrap rank uncertainty: show each candy's win% rank with a 90% interval, to show that many ranks are statistical ties. Data: same CSV. Effort S.
3. Interaction model: chocolate x peanut/caramel interaction terms with a Bayesian shrinkage prior, comparing against OLS and the forest. Data: same CSV. Effort M.
4. Residual hunter: list candies that beat the model most (for example Reese's) and ask what is missing (brand, nostalgia). Data: same CSV. Effort S.
5. Price vs win Pareto frontier: best win% per price percentile. Data: same CSV. Effort S.
