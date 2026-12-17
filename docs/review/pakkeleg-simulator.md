# pakkeleg-simulator: review

## Fixed
- Seat chart was flat bars at about 2.0 gifts (axis from zero) that said nothing; it now shows mean gifts minus fair share with 95% Monte Carlo error bars, single colour, and an honest takeaway title ("all within noise").
- "P(a player ends with zero)" KPI note compared a share of players with a "share of gifts" (confusing units); reworded.
- Fair-share dashed line in the final-gifts histogram is now labelled; histogram title says the spread is 1 SD.
- Seat data table now includes deviation and CI.

## Expansion ideas (wow per effort)
1. **TOP PICK: Strategy tournament.** Let thieves choose victims by policy (richest, poorest-nonzero, last thief, revenge) and show the equilibrium and Gini for each in a payoff matrix. Simple model upgrade, real game-theory insight. Data: simulation. Effort M.
2. **Exact Markov solution of phase 2.** Compute the full distribution of final gift vectors for small n, G and compare with Monte Carlo (and show the stationary distribution). Adds rigor recruiters like. Data: simulation. Effort M.
3. **Dice-rule explorer.** Let users define which roll steals/gives (e.g. sum 7, double 1) and see Gini and game length; heat map over rules. Data: simulation. Effort S.
4. **Family-size calculator.** "How long should my game run to keep P(zero) under X%?" with a solved inverse curve. Data: simulation. Effort S.
5. **Replay sharing.** Seed in the URL hash so a funny game can be shared. Effort S.
