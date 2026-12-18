// Julehjerte designer core: colour grid -> cut lines -> Torben Mogensen's design rules.
// Pure functions, no DOM. Used by index.html and by analysis/verify.mjs (node).
//
// Coordinates: the woven square seen unrotated, N x N cells, cell [r][x] (r = row from the top).
//   top edge    = left sheet's lobe   (upper-left edge of the heart)
//   bottom edge = left sheet's fold   (lower-right edge of the heart)
//   right edge  = right sheet's lobe  (upper-right edge of the heart)
//   left edge   = right sheet's fold  (lower-left edge of the heart)
//   bottom-left corner = the tip of the heart.
// Cell value 1 = the right sheet (red) is outermost there, 0 = the left sheet (white) is.
// Left-sheet strips run top -> bottom, right-sheet strips run right -> left.
(function (root) {
  "use strict";

  // ---- edges --------------------------------------------------------------
  // Vertex (i, j): i = x in 0..N, j = y in 0..N (y down).
  // Vertical edge  "v,i,j": (i,j)-(i,j+1), 1 <= i <= N-1, separates cell [j][i-1] | [j][i].
  // Horizontal edge "h,i,j": (i,j)-(i+1,j), 1 <= j <= N-1, separates cell [j-1][i] / [j][i].
  const vkey = (i, j) => i * 10007 + j;

  // Mogensen's construction applied to a pixel design: every colour change is a cut in exactly
  // one sheet. Edges parallel to the left sheet's strips (vertical) go to the left sheet (blue),
  // edges parallel to the right sheet's strips (horizontal) go to the right sheet (green).
  // `extra` may add red edges (cut in both sheets, no colour change): [{dir,i,j}].
  function cutsFromGrid(G, extra = []) {
    const N = G.length, edges = [];
    for (let j = 0; j < N; j++) for (let i = 1; i < N; i++)
      if (G[j][i - 1] !== G[j][i]) edges.push({ dir: "v", i, j, t: "b" });
    for (let j = 1; j < N; j++) for (let i = 0; i < N; i++)
      if (G[j - 1][i] !== G[j][i]) edges.push({ dir: "h", i, j, t: "g" });
    for (const e of extra) edges.push({ ...e, t: "r" });
    return edges;
  }
  const ends = (e) => e.dir === "v" ? [[e.i, e.j], [e.i, e.j + 1]] : [[e.i, e.j], [e.i + 1, e.j]];

  // Merge unit edges of one type into maximal straight lines.
  function lines(edges, N) {
    const out = [];
    for (const t of ["b", "g", "r"]) for (const dir of ["v", "h"]) {
      const set = new Set(edges.filter(e => e.t === t && e.dir === dir).map(e => vkey(e.i, e.j)));
      for (const e of edges) {
        if (e.t !== t || e.dir !== dir) continue;
        const prev = dir === "v" ? vkey(e.i, e.j - 1) : vkey(e.i - 1, e.j);
        if (set.has(prev)) continue;                   // not the start of a run
        let len = 0;
        while (set.has(dir === "v" ? vkey(e.i, e.j + len) : vkey(e.i + len, e.j))) len++;
        out.push(dir === "v" ? { t, dir, a: [e.i, e.j], b: [e.i, e.j + len], len }
                             : { t, dir, a: [e.i, e.j], b: [e.i + len, e.j], len });
      }
    }
    return out;
  }

  // ---- the rules --------------------------------------------------------------
  // Returns { ok, rules:[{id, ok, title, detail, bad:[vertices or lines]}], lines, edges, stats }
  function check(G, extra = []) {
    const N = G.length, edges = cutsFromGrid(G, extra), L = lines(edges, N);
    const onTop = ([, j]) => j === 0, onBottom = ([, j]) => j === N;
    const onLeft = ([i]) => i === 0, onRight = ([i]) => i === N;
    const touches = (l, f) => f(l.a) || f(l.b);

    // per-vertex degrees by type and direction
    const deg = new Map();
    const bump = (p, t, d) => { const k = vkey(p[0], p[1]); const o = deg.get(k) || { p, b: [], g: [], r: [] }; o[t].push(d); deg.set(k, o); };
    for (const e of edges) { const [p, q] = ends(e); bump(p, e.t, e.dir); bump(q, e.t, e.dir); }

    const rules = [];
    // Rule 1: lines touching the lower-left / upper-right edges (left / right here) are green.
    const r1 = L.filter(l => l.t !== "g" && (touches(l, onLeft) || touches(l, onRight)));
    rules.push({ id: 1, ok: !r1.length, bad: r1, title: "Lines meeting the lower-left or upper-right edge are cut in the right sheet",
      detail: r1.length ? `${r1.length} line(s) reach those edges but are not cut in the right sheet.` : "Holds." });
    // Rule 2: lines touching the upper-left / lower-right edges (top / bottom here) are blue.
    const r2 = L.filter(l => l.t !== "b" && (touches(l, onTop) || touches(l, onBottom)));
    rules.push({ id: 2, ok: !r2.length, bad: r2, title: "Lines meeting the upper-left or lower-right edge are cut in the left sheet",
      detail: r2.length ? `${r2.length} line(s) reach those edges but are not cut in the left sheet.` : "Holds." });
    // Rule 3: no two blue lines touch, no two green lines touch (crossing blue x green is fine).
    const r3 = [];
    for (const o of deg.values()) for (const t of ["b", "g"]) {
      const d = o[t];
      if (d.length >= 3 || (d.length === 2 && d[0] !== d[1])) r3.push(o.p);
    }
    rules.push({ id: 3, ok: !r3.length, bad: r3, title: "No two cuts in the same sheet touch or cross",
      detail: r3.length ? `${r3.length} point(s) where two cuts in one sheet meet; a piece would be cut loose.` : "Holds." });
    // Rule 4: each end of a red line meets the end of a blue line and the end of a green line.
    const r4 = [];
    for (const l of L.filter(l => l.t === "r")) for (const p of [l.a, l.b]) {
      const o = deg.get(vkey(p[0], p[1]));
      const endHere = (t) => o[t].length === 1;
      if (!(endHere("b") && endHere("g"))) r4.push(p);
    }
    rules.push({ id: 4, ok: !r4.length, bad: r4, title: "Red lines (cut in both sheets) start and end where a blue and a green line end",
      detail: r4.length ? `${r4.length} red line end(s) are not at a blue-and-green corner.` : (L.some(l => l.t === "r") ? "Holds." : "No red lines needed.") });
    // Rules 5 and 6: the k-th line from the top on one edge must be joined to the k-th on the
    // opposite edge by a path of same-sheet + red cuts.
    function pairing(t, edgeA, edgeB, sortKey) {
      const uf = new Map(), find = (k) => { while (uf.get(k) !== k) { uf.set(k, uf.get(uf.get(k))); k = uf.get(k); } return k; };
      const add = (k) => { if (!uf.has(k)) uf.set(k, k); };
      for (const e of edges) if (e.t === t || e.t === "r") {
        const [p, q] = ends(e), a = vkey(...p), b = vkey(...q); add(a); add(b); uf.set(find(a), find(b));
      }
      const ptsOn = (f) => { const s = []; for (const e of edges) if (e.t === t) for (const p of ends(e)) if (f(p)) s.push(p); return s.sort((u, v) => sortKey(u) - sortKey(v)); };
      const A = ptsOn(edgeA), B = ptsOn(edgeB), bad = [];
      if (A.length !== B.length) return { bad: A.concat(B), msg: `${A.length} cut(s) start on one edge but ${B.length} reach the opposite edge, so a strip is left hanging.` };
      for (let k = 0; k < A.length; k++) if (find(vkey(...A[k])) !== find(vkey(...B[k]))) bad.push(A[k], B[k]);
      return { bad, msg: bad.length ? `${bad.length / 2} pair(s) of edge cuts are not joined into one cut across the sheet.` : (A.length ? `Holds: ${A.length} cut(s) run edge to edge, giving ${A.length + 1} strips.` : "Holds: no cut reaches these edges.") };
    }
    const p5 = pairing("g", onLeft, onRight, (p) => p[1]);
    rules.push({ id: 5, ok: !p5.bad.length, bad: p5.bad, title: "Right-sheet cuts that reach an edge run all the way across", detail: p5.msg });
    const p6 = pairing("b", onTop, onBottom, (p) => p[0]);
    rules.push({ id: 6, ok: !p6.bad.length, bad: p6.bad, title: "Left-sheet cuts that reach an edge run all the way across", detail: p6.msg });

    // Extra physical check: every piece of each sheet is still attached to its lobe.
    const loose = { L: looseCells(G, edges, "L"), R: looseCells(G, edges, "R") };
    const nl = loose.L.length + loose.R.length;
    rules.push({ id: 7, ok: !nl, bad: [], cells: loose, title: "Every piece of paper stays attached to its lobe",
      detail: nl ? `${nl} square(s) would fall out when you cut.` : "Holds: both sheets are in one piece." });

    const stats = {
      cutsL: L.filter(l => l.t === "b" || l.t === "r").length, cutsR: L.filter(l => l.t === "g" || l.t === "r").length,
      lenL: L.filter(l => l.t !== "g").reduce((s, l) => s + l.len, 0), lenR: L.filter(l => l.t !== "b").reduce((s, l) => s + l.len, 0),
      shortest: L.length ? Math.min(...L.map(l => l.len)) : 0,
      strips: { L: p6.bad.length ? null : pairCount(edges, "b", onTop) + 1, R: p5.bad.length ? null : pairCount(edges, "g", onLeft) + 1 },
      red: G.flat().reduce((s, v) => s + v, 0) / (N * N),
    };
    return { ok: rules.every(r => r.ok), rules, lines: L, edges, stats };
  }
  function pairCount(edges, t, f) { let n = 0; for (const e of edges) if (e.t === t) for (const p of ends(e)) if (f(p)) n++; return n; }

  // Flood fill one sheet's squares across uncut edges, starting from the row/column on its lobe.
  function looseCells(G, edges, sheet) {
    const N = G.length, cut = new Set();
    for (const e of edges) if (e.t === "r" || e.t === (sheet === "L" ? "b" : "g")) cut.add(`${e.dir},${e.i},${e.j}`);
    const seen = Array.from({ length: N }, () => new Uint8Array(N)), st = [];
    for (let k = 0; k < N; k++) { const [r, x] = sheet === "L" ? [0, k] : [k, N - 1]; seen[r][x] = 1; st.push([r, x]); }
    while (st.length) {
      const [r, x] = st.pop();
      const nb = [[r, x + 1, `v,${x + 1},${r}`], [r, x - 1, `v,${x},${r}`], [r + 1, x, `h,${x},${r + 1}`], [r - 1, x, `h,${x},${r}`]];
      for (const [rr, xx, k] of nb) if (rr >= 0 && rr < N && xx >= 0 && xx < N && !seen[rr][xx] && !cut.has(k)) { seen[rr][xx] = 1; st.push([rr, xx]); }
    }
    const out = []; for (let r = 0; r < N; r++) for (let x = 0; x < N; x++) if (!seen[r][x]) out.push([r, x]); return out;
  }

  // ---- helpers for the designer ----------------------------------------------------
  const blank = (N, v = 0) => Array.from({ length: N }, () => new Array(N).fill(v));
  const clone = (G) => G.map(r => r.slice());
  // Mirror across the heart's vertical axis (the square's diagonal from tip to top corner).
  const mirrorCell = (N, r, x) => [N - 1 - x, N - 1 - r];
  // Make any design valid: paint the outer ring one colour so no colour change touches an edge.
  // Then no cut reaches an edge (rules 1, 2, 5, 6 hold trivially), cuts in one sheet are all
  // parallel (rule 3), there are no red lines (rule 4) and parallel slits cannot cut out a piece.
  function fixRing(G) {
    const N = G.length; let ones = 0, ring = 0;
    for (let r = 0; r < N; r++) for (let x = 0; x < N; x++) if (r === 0 || x === 0 || r === N - 1 || x === N - 1) { ring++; ones += G[r][x]; }
    const v = ones * 2 > ring ? 1 : 0, H = clone(G);
    for (let r = 0; r < N; r++) for (let x = 0; x < N; x++) if (r === 0 || x === 0 || r === N - 1 || x === N - 1) H[r][x] = v;
    return H;
  }

  // ---- presets (16 x 16), drawn in "heart" coordinates ---------------------------------
  // X = column from the left, Y = row from the bottom; the tip is (0,0), the top of the heart
  // is (15,15), and the heart's vertical axis is X = Y. Cut lines along X or Y show as the
  // heart's 45-degree diagonals, so the designs use those directions and stay easy to braid.
  const N0 = 16;
  function fromXY(f) { const G = blank(N0); for (let r = 0; r < N0; r++) for (let x = 0; x < N0; x++) G[r][x] = f(x, N0 - 1 - r) ? 1 : 0; return G; }
  const inR = (X, Y, x0, x1, y0, y1) => X >= x0 && X <= x1 && Y >= y0 && Y <= y1;
  const PRESETS = {
    heart: { name: "Heart in a heart", grid: fromXY((X, Y) => {
      if (inR(X, Y, 3, 10, 3, 10)) return true;
      const c = (cx, cy) => (X + 0.5 - cx) ** 2 + (Y + 0.5 - cy) ** 2 <= 16.4;
      return (Y >= 11 && X >= 3 && X <= 10 && c(7, 11)) || (X >= 11 && Y >= 3 && Y <= 10 && c(11, 7));
    }) },
    tree: { name: "Christmas tree", grid: fromXY((X, Y) => {
      const chevron = (a, len) => inR(X, Y, a - len, a, a - 1, a) || inR(X, Y, a - 1, a, a - len, a);
      return chevron(14, 3) || chevron(11, 5) || chevron(8, 7) || inR(X, Y, 1, 2, 1, 2) || (X === 14 && Y === 14);
    }) },
    star: { name: "Christmas star", grid: fromXY((X, Y) => {
      if (inR(X, Y, 7, 8, 7, 8)) return false;              // white centre
      return inR(X, Y, 5, 10, 5, 10) || inR(X, Y, 1, 14, 7, 8) || inR(X, Y, 7, 8, 1, 14);
    }) },
    snowflake: { name: "Snowflake", grid: fromXY((X, Y) => {
      if (inR(X, Y, 7, 8, 7, 8)) return false;
      const arms = inR(X, Y, 1, 14, 7, 8) || inR(X, Y, 7, 8, 1, 14);
      const bars = [3, 12].some(k => inR(X, Y, k, k, 4, 11) || inR(X, Y, 4, 11, k, k));
      const ring = inR(X, Y, 5, 10, 5, 10) && !inR(X, Y, 6, 9, 6, 9);
      return arms || bars || ring;
    }) },
    gift: { name: "Christmas present", grid: fromXY((X, Y) => {
      if (inR(X, Y, 2, 11, 2, 11)) return !(inR(X, Y, 6, 7, 2, 11) || inR(X, Y, 2, 11, 6, 7));
      return inR(X, Y, 12, 13, 9, 11) || inR(X, Y, 9, 11, 12, 13);
    }) },
    classic: { name: "Classic 4 × 4 weave", grid: fromXY((X, Y) => ((X >> 2) + (Y >> 2)) % 2 === 1) },
    blank: { name: "Blank", grid: blank(N0) },
  };

  const API = { cutsFromGrid, lines, check, looseCells, blank, clone, mirrorCell, fixRing, PRESETS, N0 };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.Julehjerte = API;
})(typeof window !== "undefined" ? window : globalThis);
