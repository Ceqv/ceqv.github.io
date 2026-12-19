// Julehjerte freehand designer: a painted picture -> traced outlines -> cuts in each sheet -> Mogensen's rules.
// Pure functions, no DOM. Plain geometry: marching squares, direction classification, distance checks.
//
// Same unit square as heart.js: x right, y down; top = left sheet's lobe, bottom = its fold,
// right = right sheet's lobe, left = its fold, tip = (0,1). Field value 1 = right sheet outermost.
(function (root) {
  "use strict";

  // Light blur so traced outlines come out smooth instead of following pixel steps.
  function blur(F, M, r = 1) {
    const out = new Float32Array(M * M), tmp = new Float32Array(M * M);
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) {
      let s = 0, n = 0; for (let d = -r; d <= r; d++) { const xx = x + d; if (xx >= 0 && xx < M) { s += F[y * M + xx]; n++; } } tmp[y * M + x] = s / n;
    }
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) {
      let s = 0, n = 0; for (let d = -r; d <= r; d++) { const yy = y + d; if (yy >= 0 && yy < M) { s += tmp[yy * M + x]; n++; } } out[y * M + x] = s / n;
    }
    return out;
  }

  // Marching squares on samples at pixel centres; returns chains of points in unit coordinates.
  // Chains that reach the sample border are open and get extended to the square's edge.
  function trace(F, M) {
    const V = (x, y) => F[y * M + x], P = (x) => (x + 0.5) / M;
    const pt = new Map(), adj = new Map();
    // edge ids: horizontal edge between (x,y)-(x+1,y): "h"; vertical (x,y)-(x,y+1): "v"
    const node = (id, p) => { if (!pt.has(id)) { pt.set(id, p); adj.set(id, []); } return id; };
    const cross = (kind, x, y) => {
      if (kind === "h") { const a = V(x, y), b = V(x + 1, y), t = (0.5 - a) / (b - a); return node(`h${x},${y}`, [P(x + t), P(y)]); }
      const a = V(x, y), b = V(x, y + 1), t = (0.5 - a) / (b - a); return node(`v${x},${y}`, [P(x), P(y + t)]);
    };
    const link = (a, b) => { adj.get(a).push(b); adj.get(b).push(a); };
    for (let y = 0; y + 1 < M; y++) for (let x = 0; x + 1 < M; x++) {
      const a = V(x, y) > 0.5, b = V(x + 1, y) > 0.5, c = V(x + 1, y + 1) > 0.5, d = V(x, y + 1) > 0.5;
      const code = (a ? 8 : 0) | (b ? 4 : 0) | (c ? 2 : 0) | (d ? 1 : 0);
      if (code === 0 || code === 15) continue;
      const T = () => cross("h", x, y), R = () => cross("v", x + 1, y), B = () => cross("h", x, y + 1), L = () => cross("v", x, y);
      const centre = (V(x, y) + V(x + 1, y) + V(x + 1, y + 1) + V(x, y + 1)) / 4 > 0.5;
      switch (code) {
        case 1: case 14: link(L(), B()); break;
        case 2: case 13: link(B(), R()); break;
        case 3: case 12: link(L(), R()); break;
        case 4: case 11: link(T(), R()); break;
        case 6: case 9: link(T(), B()); break;
        case 7: case 8: link(L(), T()); break;
        case 5: if (centre) { link(L(), T()); link(B(), R()); } else { link(L(), B()); link(T(), R()); } break;
        case 10: if (centre) { link(L(), B()); link(T(), R()); } else { link(L(), T()); link(B(), R()); } break;
      }
    }
    const seen = new Set(), chains = [];
    const walk = (start) => {
      const ids = [start]; seen.add(start); let prev = null, cur = start;
      for (;;) { const nx = adj.get(cur).find(n => n !== prev && !seen.has(n)); if (!nx) break; ids.push(nx); seen.add(nx); prev = cur; cur = nx; }
      return ids;
    };
    for (const [id, nb] of adj) if (nb.length === 1 && !seen.has(id)) chains.push({ ids: walk(id), closed: false });
    for (const [id] of adj) if (!seen.has(id)) chains.push({ ids: walk(id), closed: true });
    return chains.map(c => {
      const pts = c.ids.map(i => pt.get(i).slice());
      if (!c.closed) for (const p of [pts[0], pts[pts.length - 1]]) {      // extend to the real edge
        const lo = 0.5 / M + 1e-6, hi = 1 - 0.5 / M - 1e-6;
        if (p[0] <= lo) p[0] = 0; else if (p[0] >= hi) p[0] = 1; else if (p[1] <= lo) p[1] = 0; else if (p[1] >= hi) p[1] = 1;
      }
      return { pts: simplify(pts, 0.35 / M, c.closed), closed: c.closed };
    }).filter(c => c.pts.length >= 2);
  }

  // Ramer–Douglas–Peucker
  function simplify(pts, eps, closed) {
    if (pts.length < 4) return pts;
    const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
    const st = [[0, pts.length - 1]];
    while (st.length) {
      const [i, j] = st.pop(); const [ax, ay] = pts[i], [bx, by] = pts[j], L = Math.hypot(bx - ax, by - ay) || 1e-9;
      let best = -1, bd = 0;
      for (let k = i + 1; k < j; k++) { const d = Math.abs((bx - ax) * (ay - pts[k][1]) - (ax - pts[k][0]) * (by - ay)) / L; if (d > bd) { bd = d; best = k; } }
      if (bd > eps) { keep[best] = 1; st.push([i, best], [best, j]); }
    }
    const out = pts.filter((_, k) => keep[k]);
    if (closed && out.length > 2) { const a = out[0], b = out[out.length - 1]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-9) out.pop(); }
    return out;
  }

  const edgeOf = (p) => p[1] <= 1e-6 ? "top" : p[1] >= 1 - 1e-6 ? "bottom" : p[0] <= 1e-6 ? "left" : p[0] >= 1 - 1e-6 ? "right" : null;
  const segLen = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const plen = (pts) => pts.reduce((s, p, k) => k ? s + segLen(pts[k - 1], p) : 0, 0);

  // Split one outline into stretches cut in the left sheet ("b", running along its strips: mostly
  // up-down in the square) or the right sheet ("g", mostly left-right). Short wobbles are merged
  // into their neighbours so the cuts don't flip back and forth.
  function splitChain(ch, minLen) {
    const P = ch.pts, n = ch.closed ? P.length : P.length - 1;
    if (!ch.closed) {
      const e0 = edgeOf(P[0]), e1 = edgeOf(P[P.length - 1]);
      const whole = (t) => [{ t, pts: P.slice(), forced: true }];
      if (e0 && e1 && [e0, e1].sort().join() === "bottom,top") return whole("b");
      if (e0 && e1 && [e0, e1].sort().join() === "left,right") return whole("g");
    }
    // classify every segment by direction, with hysteresis around 45°
    const seg = [];
    let last = null;
    for (let k = 0; k < n; k++) {
      const a = P[k], b = P[(k + 1) % P.length], dx = Math.abs(b[0] - a[0]), dy = Math.abs(b[1] - a[1]);
      let t = dy > dx ? "b" : "g";
      if (last && Math.abs(Math.atan2(dy, dx) - Math.PI / 4) < 0.2) t = last;     // near 45°: keep going
      seg.push({ t, len: segLen(a, b) }); last = t;
    }
    // runs of equal type, then merge runs shorter than minLen into the longer neighbour
    let runs = [];
    for (let k = 0; k < seg.length; k++) {
      const r = runs[runs.length - 1];
      if (r && r.t === seg[k].t) { r.to = k; r.len += seg[k].len; } else runs.push({ t: seg[k].t, from: k, to: k, len: seg[k].len });
    }
    if (ch.closed && runs.length > 1 && runs[0].t === runs[runs.length - 1].t) { const r = runs.pop(); runs[0].from = r.from - seg.length; runs[0].len += r.len; }
    for (let guard = 0; guard < 500 && runs.length > (ch.closed ? 4 : 1); guard++) {
      let ki = -1, kl = minLen;
      runs.forEach((r, k) => { if (r.len < kl) { kl = r.len; ki = k; } });
      if (ki < 0) break;
      const m = runs.length, nbs = ch.closed ? [(ki - 1 + m) % m, (ki + 1) % m] : [ki - 1, ki + 1].filter(k => k >= 0 && k < m);
      if (!nbs.length) break;
      runs[ki].t = runs[nbs.reduce((a, b) => runs[a].len >= runs[b].len ? a : b)].t;
      const merged = [];                     // re-merge equal neighbours
      for (const r of runs) { const q = merged[merged.length - 1]; if (q && q.t === r.t) { q.to = r.to; q.len += r.len; } else merged.push({ ...r }); }
      if (ch.closed && merged.length > 1 && merged[0].t === merged[merged.length - 1].t) { const r = merged.pop(); merged[0].from = r.from - (r.from > merged[0].from ? seg.length : 0); merged[0].len += r.len; }
      runs = merged;
    }
    const at = (k) => P[((k % P.length) + P.length) % P.length];
    return runs.map(r => { const pts = []; for (let k = r.from; k <= r.to + 1; k++) pts.push(at(k)); return { t: r.t, pts }; });
  }

  // distance between two polylines (sampled)
  function polyDist(A, B) {
    let best = Infinity;
    const ptSeg = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy || 1e-12; let t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L; t = Math.max(0, Math.min(1, t)); return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy); };
    for (const p of A) for (let k = 1; k < B.length; k++) best = Math.min(best, ptSeg(p, B[k - 1], B[k]));
    for (const p of B) for (let k = 1; k < A.length; k++) best = Math.min(best, ptSeg(p, A[k - 1], A[k]));
    return best;
  }

  // Full analysis of a painted field F (Float32Array/Uint8Array M*M, 1 = right sheet outermost).
  function analyse(F, M, opt = {}) {
    const sizeMm = (opt.sizeCm || 10) * 10, minLen = opt.minLen || 0.025;
    const chains = trace(blur(F, M, opt.blur ?? 1), M);
    const pieces = [];
    chains.forEach((ch, ci) => splitChain(ch, minLen).forEach(p => pieces.push({ ...p, chain: ci, closed: ch.closed, len: plen(p.pts) })));
    const rules = [], warn = [];
    // Rules 1-2: a cut that reaches an edge must belong to that edge's sheet.
    const r12 = [];
    for (const p of pieces) for (const q of [p.pts[0], p.pts[p.pts.length - 1]]) {
      const e = edgeOf(q); if (!e) continue;
      if ((e === "top" || e === "bottom") !== (p.t === "b")) r12.push(p);
    }
    rules.push({ id: "1–2", ok: !r12.length, bad: r12, title: "Cuts that reach an edge belong to that edge's sheet",
      detail: r12.length ? `${r12.length} outline(s) reach the edge at an angle that can't be cut in the right sheet.` : "Holds." });
    // Rule 3: two cuts in the same sheet never touch (and shouldn't nearly touch: a sliver would tear).
    const r3 = []; let closest = Infinity;
    for (let a = 0; a < pieces.length; a++) for (let b = a + 1; b < pieces.length; b++) {
      const A = pieces[a], B = pieces[b]; if (A.t !== B.t) continue;
      if (A.chain === B.chain && !A.closed) continue;          // consecutive stretches of an open outline never share a type
      const d = polyDist(A.pts, B.pts); closest = Math.min(closest, d);
      if (d < 0.006) r3.push(A, B);
    }
    const loops = chains.map((ch, ci) => ({ ch, ps: pieces.filter(p => p.chain === ci) })).filter(o => o.ch.closed && new Set(o.ps.map(p => p.t)).size < 2);
    rules.push({ id: "3", ok: !r3.length && !loops.length, bad: r3.concat(...loops.map(o => o.ps)), title: "No two cuts in the same sheet touch",
      detail: loops.length ? `${loops.length} shape(s) are too small or thin to be cut in both sheets; they would fall out. Make them bigger.` : r3.length ? `${r3.length / 2} place(s) where two cuts in one sheet run into each other.` : "Holds." });
    rules.push({ id: "4", ok: true, bad: [], title: "Red lines start and end where a blue and a green line end", detail: "No red lines needed." });
    // Rules 5-6: outlines that reach an edge must run straight across to the opposite edge.
    const r56 = chains.map((ch, ci) => ({ ch, ci })).filter(({ ch }) => {
      if (ch.closed) return false;
      const e = [edgeOf(ch.pts[0]), edgeOf(ch.pts[ch.pts.length - 1])].sort().join();
      return e !== "bottom,top" && e !== "left,right";
    }).flatMap(({ ci }) => pieces.filter(p => p.chain === ci));
    const across = chains.filter(ch => !ch.closed).length - new Set(r56.map(p => p.chain)).size;
    rules.push({ id: "5–6", ok: !r56.length, bad: r56, title: "Cuts that reach an edge run all the way across to the opposite edge",
      detail: r56.length ? `${new Set(r56.map(p => p.chain)).size} outline(s) touch the edge without running across the heart. Keep the drawing off the edge, or run it right across.` : across ? `Holds: ${across} cut(s) run edge to edge.` : "Holds: no cut reaches the edge." });
    rules.push({ id: "extra", ok: !loops.length, bad: [], title: "Every piece of paper stays attached to its lobe",
      detail: loops.length ? "A shape cut out in one sheet only would fall out." : "Holds: cuts in one sheet never meet, so they can't cut a piece loose." });
    if (closest * sizeMm < 2.5 && !r3.length) warn.push(`Two cuts in the same sheet come within ${(closest * sizeMm).toFixed(1)} mm of each other: the paper between them may tear.`);
    const shortest = pieces.length ? Math.min(...pieces.map(p => p.len)) : 0;
    if (pieces.length && shortest * sizeMm < 5) warn.push(`The shortest cut is ${(shortest * sizeMm).toFixed(1)} mm: fiddly to braid.`);
    return { ok: rules.every(r => r.ok), rules, warn, pieces, chains,
      stats: { cutsL: pieces.filter(p => p.t === "b").length, cutsR: pieces.filter(p => p.t === "g").length,
        lenL: plen0(pieces, "b"), lenR: plen0(pieces, "g"), shortest, closest } };
  }
  const plen0 = (ps, t) => ps.filter(p => p.t === t).reduce((s, p) => s + p.len, 0);

  // Paint the outer ring of the field one colour (the "keep it off the edge" fix).
  function ringFix(F, M, w = 2) {
    let ones = 0, n = 0;
    const ring = (x, y) => x < w || y < w || x >= M - w || y >= M - w;
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (ring(x, y)) { ones += F[y * M + x] > 0.5; n++; }
    const v = ones * 2 > n ? 1 : 0, G = F.slice();
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (ring(x, y)) G[y * M + x] = v;
    return G;
  }

  const API = { blur, trace, simplify, splitChain, analyse, ringFix, edgeOf, polyDist };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.JulehjerteFree = API;
})(typeof window !== "undefined" ? window : globalThis);
