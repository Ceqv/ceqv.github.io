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
  checked on the final lines. No machine learning: geometry only.
  The square-painting grid of `../heart.js` is no longer offered on the page; its tests stay in `verify.mjs`.
- `../freehand.js` `analyseKeep` – "Keep my colours", the default: the guide's Pac-Man method (pages 8-10). Two
  small corner squares (a blue and a green line from a point near the corner to the two edges) sit in opposite
  corners, and red lines (cut in both sheets, so no colour change) thread every shape from one to the other. They
  are found by breadth-first search over free pixels (at least 1.5 px from any cut) and pulled tight. Each outline
  is split where red lines meet it: one side blue, the other green. A shape with holes gets two more meeting
  points and its holes are threaded inside it, recursively. Each sheet then has one edge-to-edge cut, and the
  colours are the drawing's everywhere except in the two corner squares. Both corner pairs are tried.
- `../freehand.js` `analyseWoven` – "Woven background", the default: a classic n x n heart with the picture on top in
  one colour, like the guide's Pac-Man on page 8. Strip edges are cut only outside the picture; along its outline a
  cut is needed only next to woven squares of the other colour, and each such stretch joins two strip edges. Where
  a stretch joins a left-sheet edge to a right-sheet edge (or is given to the other sheet), a red line starts at its
  end. The page enumerates the choices (sheet per stretch, pairing of red ends within each piece of the picture),
  keeps those where both sheets' cuts form edge-to-edge lines (a union-find check), routes the red lines by
  breadth-first search and checks rules 1-6 on the result. If nothing works it widens the strips under the picture
  (page 9 of the guide). `verify.mjs` also checks that crossing the cuts reproduces the colours shown.
- `verify.mjs` – `node projects/julehjerter/analysis/verify.mjs`: the pixel model's presets and random drawings,
  all strip presets, mirroring, the weave rule (exactly 22,730 of the 65,536 four-strip over/under patterns, the
  count from the earlier version of this project), and freehand shapes whose cuts must reach the edges.

Findings: on a 4-strip woven background, random drawings of one circle pass 98 %, two circles 90 %, three
circles 77 % (verify.mjs). Keeping the colours with red lines, random drawings of one circle always pass, two circles 99 % and
three circles 88 % (verify.mjs). With the woven background and the edge-to-edge extensions, random drawings of one circle braid 98 % of the time after
"Make it braidable", two circles 91 % and three circles 75 %. The failures are rule 3: an extension from one
shape runs into the side of another shape in the same sheet.
