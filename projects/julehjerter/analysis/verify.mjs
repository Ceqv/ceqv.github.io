// Checks the julehjerte designer's rule checker (../heart.js).
// Run: node projects/julehjerter/analysis/verify.mjs
import { createRequire } from "module";
const req = createRequire(import.meta.url);
const J = req("../heart.js"), S = req("../strips.js"), FH = req("../freehand.js");
const N = J.N0;
let fails = 0;
const assert = (c, msg) => { if (!c) { fails++; console.log("FAIL", msg); } };

// 1. Every preset passes all of Mogensen's rules.
for (const [k, p] of Object.entries(J.PRESETS)) {
  const c = J.check(p.grid);
  console.log(`${k.padEnd(10)} ${c.ok ? "ok " : "BAD"} cuts L/R ${c.stats.cutsL}/${c.stats.cutsR}, strips ${c.stats.strips.L}+${c.stats.strips.R}, shortest ${c.stats.shortest}`);
  assert(c.ok, `preset ${k}`);
}
// 2. The classic n x n checkerboards pass and give n strips per sheet.
for (const n of [2, 4, 8]) {
  const G = J.blank(N).map((row, r) => row.map((_, x) => ((r / (N / n) | 0) + (x / (N / n) | 0)) & 1));
  const c = J.check(G); assert(c.ok && c.stats.strips.L === n && c.stats.strips.R === n, `checkerboard ${n}`);
}
// 3. Random drawings: pass rate as drawn, and the ring fix always yields a valid design.
let rnd = 12345; const rand = () => ((rnd = (rnd * 1103515245 + 12345) % 2147483648) / 2147483648);
let pass = 0, edgeFail = 0, interiorFail = 0, looseSeen = 0; const T = 20000;
for (let t = 0; t < T; t++) {
  const G = J.blank(N);
  if (t % 2) { for (let r = 0; r < N; r++) for (let x = 0; x < N; x++) G[r][x] = rand() < 0.3 ? 1 : 0; }   // noise
  else for (let b = 0, nb = 1 + (rand() * 4 | 0); b < nb; b++) {                                    // rectangles
    const w = 2 + (rand() * 7 | 0), h = 2 + (rand() * 7 | 0), x0 = rand() * (N - w + 1) | 0, y0 = rand() * (N - h + 1) | 0;
    for (let r = y0; r < y0 + h; r++) for (let x = x0; x < x0 + w; x++) G[r][x] = 1;
  }
  const c = J.check(G);
  const ring = []; for (let r = 0; r < N; r++) for (let x = 0; x < N; x++) if (r === 0 || x === 0 || r === N - 1 || x === N - 1) ring.push(G[r][x]);
  const ringUniform = ring.every(v => v === ring[0]);
  if (c.ok) pass++; else if (!ringUniform) edgeFail++; else interiorFail++;
  if (!c.rules[6].ok) looseSeen++;
  assert(c.rules[2].ok && c.rules[0].ok && c.rules[1].ok && c.rules[3].ok, `rules 1-4 always hold for grid drawings (trial ${t})`);
  assert(J.check(J.fixRing(G)).ok, `ring fix (trial ${t})`);
}
console.log(`random drawings: ${pass}/${T} pass as drawn; failures with a mixed outer ring ${edgeFail}, with a one-colour ring ${interiorFail}; loose pieces ${looseSeen}`);
assert(interiorFail === 0, "a design with a one-colour outer ring always passes");
// 4. The checker catches the known bad cases.
{ const G = J.blank(N); G[0][5] = 1; assert(!J.check(G).ok, "blob touching the top edge fails"); }
{ const G = J.blank(N); for (let r = 0; r < N; r++) { G[r][7] = 1; G[r][8] = 1; } for (let x = 0; x < N; x++) { G[7][x] = 1; G[8][x] = 1; }
  const c = J.check(G); assert(!c.ok && !c.rules[4].ok, "full-width ribbon cross fails rule 5"); }
{ const G = J.blank(N); for (let r = 0; r < N; r++) { G[r][7] = 1; G[r][8] = 1; } assert(J.check(G).ok, "one full-height band passes"); }
// 5. Strip designer: every strip preset passes; mirroring is exact; checks catch touching cuts and lift-off.
for (const [k, p] of Object.entries(S.STRIP_PRESETS)) {
  const c = S.check(S.design(p.d)); console.log(`strips ${k.padEnd(9)} ${c.ok ? "ok " : "BAD"} narrowest ${c.minWidthMm.toFixed(1)} mm${c.warn.length ? " (" + c.warn.length + " warning)" : ""}`);
  assert(c.ok, `strip preset ${k}`);
}
{ const D = S.design(S.STRIP_PRESETS.wave.d); let bad = 0;
  for (let t = 0; t < 5000; t++) { const x = rand(), y = rand(), [i, j] = S.stripAt(D, x, y), [i2, j2] = S.stripAt(D, 1 - y, 1 - x); if (i !== D.green.length - j2 || j !== D.blue.length - i2) bad++; }
  assert(bad === 0, "mirrored green cuts are the exact mirror image of the blue cuts"); }
{ const d = JSON.parse(JSON.stringify(S.STRIP_PRESETS.classic.d)); d.blue[0].shape = "scallops"; d.blue[0].amp = 1.5; d.blue[0].n = 1;
  assert(!S.check(S.design(d)).rules[1].ok, "a semicircle that runs into the next cut breaks rule 3"); }
{ const d = JSON.parse(JSON.stringify(S.STRIP_PRESETS.classic.d)); d.blue[0].a = -0.1;
  assert(!S.check(S.design(d)).rules[0].ok, "a cut leaving through a side edge breaks rules 1-2"); }
{ const d = JSON.parse(JSON.stringify(S.STRIP_PRESETS.classic.d));
  d.flips = Array.from({ length: 4 }, (_, i) => Array.from({ length: 4 }, (_, j) => i === 0 ? (i + j + 1) & 1 : 0));   // left strip 0 outermost at every crossing
  { const c = S.check(S.design(d)); assert(c.rules.slice(0, 3).every(r => r.ok), "cuts unchanged"); }
  assert(!S.check(S.design(d)).rules[3].ok, "a strip that never goes over makes the weave fall apart"); }
// Random strip designs: the old counting result (22,730 of 65,536 four-strip weaves hold) as a cross-check.
{ let hold = 0; const d = JSON.parse(JSON.stringify(S.STRIP_PRESETS.classic.d));
  for (let m = 0; m < 65536; m++) { d.flips = Array.from({ length: 4 }, (_, i) => Array.from({ length: 4 }, (_, j) => (m >> (4 * i + j)) & 1)); if (S.check(S.design(d)).rules[3].ok) hold++; }
  console.log(`4 x 4 over/under patterns that lock: ${hold} of 65536`); assert(hold === 22730, "matches the exact count 22,730"); }
// 6. Freehand: traced outlines plus straight extensions to the edges (Mogensen's letter A) give edge-to-edge cuts.
{ const M = 128, field = (f) => { const A = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) A[y * M + x] = f((x + .5) / M, (y + .5) / M) ? 1 : 0; return A; };
  const ok = { circle: (x, y) => (x - .5) ** 2 + (y - .5) ** 2 < .09, ring: (x, y) => { const r = (x - .5) ** 2 + (y - .5) ** 2; return r < .1 && r > .04; },
    band: (x, y) => Math.abs(x - .5 - .1 * Math.sin(6 * y)) < .1, hband: (x, y) => Math.abs(y - .5) < .1 };
  for (const [k, f] of Object.entries(ok)) { const r = FH.analyse(field(f), M); console.log(`freehand ${k.padEnd(7)} ${r.ok ? "ok " : "BAD"} cuts ${r.stats.cutsL}/${r.stats.cutsR}`); assert(r.ok, `freehand ${k}`); }
  { const r = FH.analyse(field((x, y) => (x - .5) ** 2 + y ** 2 < .05), M);   // a blob cut off by the top edge: its sides become strips
    assert(r.ok, "blob touching one edge passes"); }
  // Every cut is part of a line from one edge of its sheet to the opposite edge (rules 5-6): no floating slits.
  for (const [k, f] of Object.entries(ok)) { const r = FH.analyse(field(f), M);
    const edgeHits = (t) => r.pieces.filter(p => p.t === t).flatMap(p => [p.pts[0], p.pts[p.pts.length - 1]]).filter(([x, y]) => Math.min(x, y, 1 - x, 1 - y) < 1e-6).length;
    assert(edgeHits("b") >= 2 && edgeHits("g") >= 2 || k.endsWith("band"), `freehand ${k}: cuts reach the edges`); }
  const rates = [[1, 0.95], [2, 0.85], [3, 0.7]];
  for (const [n, need] of rates) {         // random circles after the edge fix
    let rp = 0, raw = 0; const rt = 150;
    for (let t = 0; t < rt; t++) {
      const cs = Array.from({ length: n }, () => [rand(), rand(), 0.05 + rand() * 0.25]);
      const F0 = field((x, y) => cs.some(([cx, cy, r]) => (x - cx) ** 2 + (y - cy) ** 2 < r * r));
      if (FH.analyse(F0, M).ok) raw++;
      if (FH.analyse(FH.ringFix(F0, M, 6), M).ok) rp++;
    }
    console.log(`freehand ${n} random circle(s): ${raw}/${rt} braidable as drawn, ${rp}/${rt} after the edge fix`);
    assert(rp / rt >= need, `edge fix: at least ${need * 100}% of ${n}-circle drawings braidable`);
  }
}
// The colours shown must follow from the cuts: crossing a cut in one sheet swaps the colour, a red line
// (cut in both) doesn't. Walk from random points to a reference point and count crossings.
function cutsMatchColours(r, M) {
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const hit = (p, q, a, b) => { const d1 = cr(a, b, p), d2 = cr(a, b, q), d3 = cr(p, q, a), d4 = cr(p, q, b); return (d1 > 0) !== (d2 > 0) && (d3 > 0) !== (d4 > 0); };
  const segs = r.pieces.filter(l => l.t !== "r").flatMap(l => l.pts.slice(1).map((p, k) => [l.pts[k], p]));
  const col = (p) => r.field[Math.min(M - 1, Math.floor(p[1] * M)) * M + Math.min(M - 1, Math.floor(p[0] * M))] > .5 ? 1 : 0;
  const near = (p) => segs.some(([a, b]) => FH.polyDist([p, p], [a, b]) < 2.5 / M);
  let R; do R = [rand(), rand()]; while (near(R));
  let bad = 0;
  for (let t = 0; t < 300; t++) { const P = [rand(), rand()]; if (near(P)) continue; let f = 0; for (const [a, b] of segs) if (hit(P, R, a, b)) f ^= 1; if ((col(P) ^ col(R)) !== f) bad++; }
  return bad;
}
// 7. Keep my colours (the guide's Pac-Man method): red lines from corner square to corner square through every shape.
{ const M = 128, field = (f) => { const A = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) A[y * M + x] = f((x + .5) / M, (y + .5) / M) ? 1 : 0; return A; };
  const shapes = { blank: () => 0, circle: (x, y) => (x - .5) ** 2 + (y - .5) ** 2 < .09, ring: (x, y) => { const r = (x - .5) ** 2 + (y - .5) ** 2; return r < .1 && r > .03; },
    pacman: (x, y) => { const dx = x - .45, dy = y - .5; return (dx * dx + dy * dy < .08 && Math.abs(Math.atan2(dy, dx) + Math.PI / 4) > 0.6) || (x - .75) ** 2 + (y - .25) ** 2 < .003; },
    nested: (x, y) => { const r = (x - .5) ** 2 + (y - .5) ** 2; return r < .12 && r > .06 || r < .02; } };
  for (const [k, f] of Object.entries(shapes)) {
    const r = FH.analyseKeep(field(f), M);
    console.log(`keep colours ${k.padEnd(7)} ${r.ok ? "ok " : "BAD"} red lines ${r.stats.reds}, strips ${r.stats.stripsL}+${r.stats.stripsR}`);
    assert(r.ok, `keep colours: ${k}`); assert(r.stats.stripsL === 2 && r.stats.stripsR === 2, `keep colours: ${k} gives one edge-to-edge cut per sheet`);
    // colours: away from the corner squares, the braided colour is the drawn colour
    let wrong = 0; for (let t = 0; t < 400; t++) { const x = .1 + .8 * rand(), y = .1 + .8 * rand(); if (FH.flipsAt(r.conns, x, y)) wrong++; }
    assert(!wrong, `keep colours: ${k} keeps the drawn colour outside the corner squares`);
  }
  for (const [n, need] of [[1, 0.95], [2, 0.9], [3, 0.8]]) {
    let ok = 0; const rt = 100;
    for (let t = 0; t < rt; t++) { const cs = Array.from({ length: n }, () => [rand(), rand(), 0.05 + rand() * 0.25]);
      if (FH.analyseKeep(field((x, y) => cs.some(([cx, cy, r]) => (x - cx) ** 2 + (y - cy) ** 2 < r * r)), M).ok) ok++; }
    console.log(`keep colours, ${n} random circle(s): ${ok}/${rt}`); assert(ok / rt >= need, `keep colours: at least ${need * 100}% of ${n}-circle drawings`);
  }
}
// 8. Woven background with a one-colour picture (the guide's page 8 Pac-Man): strip edges stop at the picture,
//    outline stretches join them, red lines through the picture where a left-sheet edge meets a right-sheet edge.
{ const M = 128, field = (f) => { const A = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) A[y * M + x] = f((x + .5) / M, (y + .5) / M) ? 1 : 0; return A; };
  const shapes = { blank: () => 0, circle: (x, y) => (x - .5) ** 2 + (y - .5) ** 2 < .04, big: (x, y) => (x - .5) ** 2 + (y - .5) ** 2 < .09,
    ring: (x, y) => { const r = (x - .5) ** 2 + (y - .5) ** 2; return r < .1 && r > .03; },
    pacman: (x, y) => { const dx = x - .45, dy = y - .5; return (dx * dx + dy * dy < .06 && Math.abs(Math.atan2(dy, dx) + Math.PI / 4) > 0.6) || (x - .75) ** 2 + (y - .25) ** 2 < .003; },
    square: (x, y) => Math.abs(x - .5) < .2 && Math.abs(y - .5) < .2 };
  for (const n of [3, 4]) for (const [k, f] of Object.entries(shapes)) {
    const F = field(f), r = FH.analyseWoven(F, M, { n });
    console.log(`woven ${n} strips ${k.padEnd(7)} ${r.ok ? "ok " : "BAD"} red lines ${r.stats.reds}, strips ${r.stats.stripsL}+${r.stats.stripsR}`);
    assert(r.ok, `woven ${n}: ${k}`);
    assert(r.stats.stripsL === n && r.stats.stripsR === n, `woven ${n}: ${k} has ${n} strips per sheet`);
    assert(cutsMatchColours(r, M) === 0, `woven ${n}: ${k}: crossing the cuts gives exactly the colours shown`);
    let wrong = 0; for (let t = 0; t < 300; t++) { const x = .1 + .8 * rand(), y = .1 + .8 * rand(), q = Math.floor(y * M) * M + Math.floor(x * M); if (f(x, y) && FH.polyDist([[x, y], [x, y]], r.arcs.flatMap(a => a.pts)) > 3 / M && r.field[q] < .5) wrong++; }
    assert(!wrong, `woven ${n}: ${k}: the picture keeps its colour`);
  }
  { const r = FH.analyseWoven(field(() => 0), M, { n: 4 }); assert(r.pieces.every(l => l.t !== "r") && r.pieces.length === 6, "a blank woven heart is the classic 4 x 4 heart: 3 + 3 straight cuts"); }
  for (const [n, need] of [[1, 0.9], [2, 0.75], [3, 0.65]]) {
    let ok = 0; const rt = 60;
    for (let t = 0; t < rt; t++) { const cs = Array.from({ length: n }, () => [rand(), rand(), 0.05 + rand() * 0.25]);
      if (FH.analyseWoven(field((x, y) => cs.some(([cx, cy, r]) => (x - cx) ** 2 + (y - cy) ** 2 < r * r)), M, { n: 4 }).ok) ok++; }
    console.log(`woven, ${n} random circle(s): ${ok}/${rt}`); assert(ok / rt >= need, `woven: at least ${need * 100}% of ${n}-circle drawings`);
  }
}
// 9. The general solver: the drawing is kept exactly as drawn (any colours, may touch the edge) and the
//    background (woven checkerboard or plain) shows only where nothing is drawn.
{ const M = 120, sq = (u, v, a, b, c, d) => u > a && u < c && v > b && v < d;
  const mk = (f) => { const F = new Float32Array(M * M), A = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const c = f((x + .5) / M, (y + .5) / M); if (c !== null) { A[y * M + x] = 1; F[y * M + x] = c; } } return [F, A]; };
  const shapes = { blank: () => null, circle: (u, v) => (u - .5) ** 2 + (v - .5) ** 2 < .04 ? 1 : null,
    framePac: (u, v) => { if (!sq(u, v, .25, .25, .75, .75)) return null; const dx = u - .5, dy = v - .5; return dx * dx + dy * dy < .03 && Math.abs(Math.atan2(dy, dx) + Math.PI / 4) > .6 ? 0 : 1; },
    edgeBox: (u, v) => sq(u, v, 0, 0, .25, .25) ? 1 : null, cellBox: (u, v) => sq(u, v, .25, .25, .5, .5) ? 1 : null,
    stripeToEdge: (u, v) => Math.abs(u - .5) < .1 ? 1 : null };
  for (const mode of ["woven", "plain"]) for (const [k, f] of Object.entries(shapes)) {
    const [F, A] = mk(f), r = mode === "woven" ? FH.analyseWoven2(F, M, { n: 4, mask: A }) : FH.analysePlain(F, M, { mask: A });
    console.log(`${mode} ${k.padEnd(12)} ${r.ok ? "ok " : "BAD"} red lines ${r.stats.reds}, strips ${r.stats.stripsL}+${r.stats.stripsR}`);
    assert(r.ok, `${mode}: ${k}`);
    assert(cutsMatchColours(r, M) === 0, `${mode}: ${k}: crossing the cuts gives exactly the colours shown`);
    let wrong = 0; for (let t = 0; t < 400; t++) { const x = rand(), y = rand(), q = Math.floor(y * M) * M + Math.floor(x * M), c = f(x, y);
      if (c !== null && FH.polyDist([[x, y], [x, y]], r.arcs.flatMap(a => a.pts)) > 3 / M && (r.field[q] > .5 ? 1 : 0) !== c) wrong++; }
    assert(!wrong, `${mode}: ${k}: every drawn pixel keeps the colour it was drawn in`);
  }
  for (const mode of ["woven", "plain"]) for (const [n, need] of [[1, 0.85], [2, 0.6]]) {
    let ok = 0; const rt = 40;
    for (let t = 0; t < rt; t++) { const cs = Array.from({ length: n }, () => [rand(), rand(), 0.05 + rand() * 0.25]);
      const [F, A] = mk((x, y) => cs.some(([cx, cy, r]) => (x - cx) ** 2 + (y - cy) ** 2 < r * r) ? 1 : null);
      if ((mode === "woven" ? FH.analyseWoven2(F, M, { n: 4, mask: A }) : FH.analysePlain(F, M, { mask: A })).ok) ok++; }
    console.log(`${mode} (general solver), ${n} random circle(s): ${ok}/${rt}`); assert(ok / rt >= need, `${mode}: at least ${need * 100}% of ${n}-circle drawings`);
  }
}
// 10. Boxes that line up into straight strips: braidable as a weave (some strips over two in a row) when
//     every strip goes over and under somewhere; a grid where whole strips stay on one side falls apart.
{ const M = 120, S2 = S;
  const grid = (cs, cells) => { const D = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const u = (x + .5) / M, v = (y + .5) / M; D[y * M + x] = cells.some(([a, b]) => Math.floor(u / cs) === a && Math.floor(v / cs) === b) ? 1 : 0; } return D; };
  const stair = FH.gridWeave(grid(.25, [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2], [3, 3], [0, 3]]), M);
  assert(stair && S2.check(S2.design(stair)).ok, "a staircase of boxes braids as a weave");
  const sep = FH.gridWeave(grid(.2, [[0, 0], [2, 0], [4, 0], [2, 2], [4, 2], [4, 4], [2, 4]]), M), c = sep && S2.check(S2.design(sep));
  assert(c && !c.ok && c.rules.some(r => r.id === "weave" && /same side/.test(r.detail)), "separate boxes on a 5 x 5 grid: four strips never change side, so the weave doesn't hold");
  assert(!FH.gridWeave(grid(1, []).map((_, k) => ((k % M) - 60) ** 2 + (Math.floor(k / M) - 60) ** 2 < 900 ? 1 : 0), M), "a circle is not a grid of boxes");
  const ec = FH.edgeCounts(grid(.2, [[0, 0], [2, 0], [4, 0], [2, 2], [4, 2], [4, 4], [2, 4]]), M);
  console.log(`grid weave: staircase ok, separate boxes don't lock; their edge colour changes top/bottom/left/right ${ec.join("/")}`);
}
// 11. Four corner squares (the guide's Pac-Man, page 10): a closed shape may be split in four.
{ const M = 120, F = new Float32Array(M * M);
  for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const u = (x + .5) / M, v = (y + .5) / M, dx = u - .42, dy = v - .55; F[y * M + x] = (dx * dx + dy * dy < .03 && Math.abs(Math.atan2(dy, dx) + Math.PI / 4) > .6) || (u - .72) ** 2 + (v - .3) ** 2 < .002 ? 1 : 0; }
  const r = FH.analysePlain(F, M, { mask: F, corners: 4 });
  assert(r.ok && !r.warn.some(w => /Four corner/.test(w)), "Pac-Man with a square in every corner");
  assert(cutsMatchColours(r, M) === 0, "four corners: crossing the cuts gives exactly the colours shown");
  let ok = 0; for (let t = 0; t < 30; t++) { const cs = Array.from({ length: 1 + t % 3 }, () => { const q = .05 + rand() * .15; return [q + .1 + rand() * (.8 - 2 * q), q + .1 + rand() * (.8 - 2 * q), q]; });
    const G = new Float32Array(M * M); for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) G[y * M + x] = cs.some(([a, b, q]) => ((x + .5) / M - a) ** 2 + ((y + .5) / M - b) ** 2 < q * q) ? 1 : 0;
    const rr = FH.analysePlain(G, M, { mask: G, corners: 4 }); if (rr.ok && !rr.warn.some(w => /Four corner/.test(w))) ok++; }
  console.log(`four corners: Pac-Man ok, random circles inside the square keep all four corners ${ok}/30`); assert(ok >= 27, "four corners kept for at least 90% of drawings inside the square");
}
console.log(fails ? `${fails} check(s) failed` : "all checks passed");
process.exit(fails ? 1 : 0);
