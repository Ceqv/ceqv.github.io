# Julehjerter: how many woven hearts hold together?

`python3 analysis/build.py` writes `data/counts.json` (exact integers, n = 2..6 strips per side). No external data, no network.

A heart is an n x n 0/1 matrix (1 = the red strip lies over the white strip at that crossing).

- **Every strip switches**: each of the 2n strips goes over at least once and under at least once. Closed form by inclusion-exclusion.
- **Holds together** (the real rule): no group of strips can be lifted off as a block. Put an arrow from the strip on top to the strip underneath at every crossing; the heart holds exactly when this arrow graph (an orientation of the complete bipartite graph K(n,n)) is strongly connected. Counted with an inclusion-exclusion recursion over "source components".
- **Distinct designs up to turning the heart over** (a rigid motion = transpose of the matrix): Burnside's lemma, (all + symmetric) / 2. A true mirror image maps M to 1 - transpose, has no fixed pattern, so mirror classes are exactly half the patterns (11,365 for 4 strips that hold).
- **Checks**: brute force over all 2^(n^2) matrices for n <= 4 (and rectangles up to 4 x 3 in development); 100,000 random hearts each for n = 5 and 6 against the exact share; all 90 perfectly balanced 4 x 4 hearts hold.

Findings: with 4 strips per side, 22,730 of 65,536 patterns hold (34.7 %); 22,874 have every strip switching, so only 144 patterns fail purely because a block lifts off (the first appear at n = 4). Up to mirror image there are 11,656 four-strip designs that hold. At n = 6 the share rises to 68.3 % of 68.7 billion patterns.
