# nissevenner-hat

Pure combinatorics, no external data. `python3 analysis/build.py` writes `data/hat.json`:

- exact probability that a hat draw has no forbidden pairing, for 2-30 people, with and without couples (inclusion-exclusion, rook polynomials for the couples board);
- the exact distribution of "who gives to whom" under the lazy "swap with your neighbour" fix, by enumerating all n! first draws for n = 3-8.

Findings: the hat works with probability D(n)/n! which is 36.8 % from about 6 people on (1/e); with couples it tends to e^-2 = 13.5 %. The swap fix always ends valid but is not uniform over valid assignments.
