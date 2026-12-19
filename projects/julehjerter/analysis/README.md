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
- `../strips.js` – the strip designer. Each cut is a curve from lobe edge to fold edge (straight, slanted, wave,
  zigzag, semicircles) with any position, so strips can have any width. Checks rules 1-3 numerically, reports
  the narrowest strip and Mogensen's taper advice, and checks swapped crossings (over two, under two) with the
  strongly-connected over/under graph rule.
- `../freehand.js` – freehand mode. The drawing is rasterised (128 x 128), blurred, traced with marching squares,
  and each outline is split by direction into left-sheet and right-sheet cuts (hysteresis at 45°, short stretches
  merged). Outlines that run edge to opposite edge become one cut. Rules 1-6 are checked on the traced curves,
  plus near-touching cuts and very short cuts. No machine learning: geometry only.
- `verify.mjs` – `node projects/julehjerter/analysis/verify.mjs`: every preset passes, n x n checkerboards
  give n strips, 20,000 random drawings never break rules 1-4 or cut a piece loose, every failure has a
  mixed-colour outer ring, the ring fix always works, known bad designs are caught, all strip presets pass, mirroring is exact, and the weave rule accepts exactly
  22,730 of the 65,536 four-strip over/under patterns (the exact count from the earlier version of this project).

Findings: about a quarter of random drawings (27 % in verify.mjs, 44 % of the rectangle drawings on the page)
pass as drawn; every failure comes from a colour change that reaches the edge of the square without a
partner cut on the opposite edge (rules 5 and 6).
