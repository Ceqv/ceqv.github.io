# Julehjerter: design your own braided heart

The page turns a drawing on the heart into two cutting templates, following Torben Mogensen's
"Braided Christmas Hearts" (DIKU / KU Alumni, 2021,
https://alumni.ku.dk/medlemsfordele/jul/filer/christmashearts.pdf). No data, no build step.

- `../heart.js` – the model. A design is a 16 x 16 grid on the heart's square (1 = right sheet outermost).
  Every colour change is a cut in exactly one sheet: changes along the left sheet's strips are cut in the
  left sheet (blue), changes along the right sheet's strips in the right sheet (green). Unit edges are merged
  into straight lines and checked against Mogensen's six rules (edge colours, no same-sheet touching, red line
  ends, and edge-to-edge pairing of cuts via union-find), plus a flood fill that flags paper that would fall out.
  `fixRing` paints the outer ring one colour, which provably makes any drawing valid.
- `verify.mjs` – `node projects/julehjerter/analysis/verify.mjs`: every preset passes, n x n checkerboards
  give n strips, 20,000 random drawings never break rules 1-4 or cut a piece loose, every failure has a
  mixed-colour outer ring, the ring fix always works, and known bad designs are caught.

Findings: about a quarter of random drawings (27 % in verify.mjs, 44 % of the rectangle drawings on the page)
pass as drawn; every failure comes from a colour change that reaches the edge of the square without a
partner cut on the opposite edge (rules 5 and 6).
