# Pakkeleg Simulator

**What:** Monte Carlo of the Danish Christmas gift dice game (*pakkeleg*): phase 1 (a six takes a gift from the middle) then a timed phase 2 (a six steals).
Variants: `six`, `give1` (six takes, a one gives a gift to your left neighbour), `double` (two dice, a double takes, double-six takes two).

**Run:** `python3 analysis/build.py` (a few seconds) writes `data/results.json`.

**Contents:** 6,000 games per variant (5 players, 10 gifts, 8 min at 10 s/roll): phase-1 length, Gini of final gifts, P(zero), E[max], gifts by seat, P(zero) vs timer length.
Exact Markov-chain check: the state is gifts left in the pile; the six variant gives E = 6 x gifts rolls, double-dice 36/7 per gift (asserted against the simulation, within 4%).

**Findings (defaults):** phase 1 about 60 rolls (10 min), Gini about 0.41 and about one in five players ends with nothing when thieves steal at random.
If thieves always raid the richest player, Gini drops to about 0.18: stealing strategy matters more than the rule variant.

## Thief-strategy tournament (`analysis/tournament.py`, writes `data/tournament.json`)
Policies: richest, random, poorest, revenge (last thief), neighbour (next clockwise holder). Payoff matrix = mean final gifts of one row-policy player against a field of column-policy players (30,000 games per cell, 5 players, 10 gifts, 8 min, six variant).
Findings: all-richest Gini 0.18 / P(zero) 1%; all-poorest Gini 0.56 / P(zero) 41%. Richest is the best reply to random, revenge and poorest fields (+0.10 to +0.18 gifts) but poorest beats an all-richest field (2.24 vs 2.00), so best replies cycle; neighbour is the only policy nobody can profitably invade.
