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
- `../freehand.js` – freehand mode (the page's main mode). The drawing is rasterised (128 x 128), blurred, traced
  with marching squares, and each outline is split by direction into left-sheet and right-sheet stretches
  (hysteresis at 45°, stretches under 5 % merged). As in the guide's letter A (page 13), both ends of every
  stretch are then extended with straight cuts along its sheet's strips to the edges, so every cut belongs to a
  line from one edge of its sheet to the opposite edge and nothing floats in the middle of a sheet. The direction
  that crosses fewest other cuts is kept, and an extension that would hit a same-sheet cut is bent to that cut's
  nearest end. The colour preview is the drawing XOR the parity of extensions crossed (`flipsAt`). Rules 1-6 are
  checked on the final lines. Red lines (holes) are not placed automatically. No machine learning: geometry only.
  The square-painting grid of `../heart.js` is no longer offered on the page; its tests stay in `verify.mjs`.
- `verify.mjs` – `node projects/julehjerter/analysis/verify.mjs`: the pixel model's presets and random drawings,
  all strip presets, mirroring, the weave rule (exactly 22,730 of the 65,536 four-strip over/under patterns, the
  count from the earlier version of this project), and freehand shapes whose cuts must reach the edges.

Findings: with the edge-to-edge extensions, random drawings of one circle braid 98 % of the time after
"Make it braidable", two circles 91 % and three circles 75 %. The failures are rule 3: an extension from one
shape runs into the side of another shape in the same sheet.
