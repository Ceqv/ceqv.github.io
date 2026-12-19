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
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    for (let i = 1; i < A.length; i++) for (let k = 1; k < B.length; k++) {     // proper crossings
      const p1 = A[i - 1], p2 = A[i], q1 = B[k - 1], q2 = B[k];
      if (Math.max(p1[0], p2[0]) < Math.min(q1[0], q2[0]) || Math.max(q1[0], q2[0]) < Math.min(p1[0], p2[0]) ||
          Math.max(p1[1], p2[1]) < Math.min(q1[1], q2[1]) || Math.max(q1[1], q2[1]) < Math.min(p1[1], p2[1])) continue;
      const d1 = cr(q1, q2, p1), d2 = cr(q1, q2, p2), d3 = cr(p1, p2, q1), d4 = cr(p1, p2, q2);
      if (((d1 > 0) !== (d2 > 0)) && ((d3 > 0) !== (d4 > 0)) && d1 && d2 && d3 && d4) return 0;
    }
    for (const p of A) for (let k = 1; k < B.length; k++) best = Math.min(best, ptSeg(p, B[k - 1], B[k]));
    for (const p of B) for (let k = 1; k < A.length; k++) best = Math.min(best, ptSeg(p, A[k - 1], A[k]));
    return best;
  }

  // Full analysis of a painted field F (Float32Array M*M, 1 = right sheet outermost).
  //
  // Mogensen's designs never leave a cut floating in the middle of a sheet: every cut is part of a
  // path that runs from the lobe edge to the fold edge, so each sheet is a set of strips that can be
  // braided (pages 11-13 of his guide: the circle and heart morphs, the concentric squares, the letter A).
  // We do the same as his letter A: the outline is split into stretches for each sheet, and every
  // stretch that ends inside the square is extended by a straight line to its sheet's edges, along that
  // sheet's strips (left-sheet stretches up and down, right-sheet stretches left and right). Those added
  // lines change colour too, so the background becomes a few large woven squares, as in his hearts.
  function analyse(F, M, opt = {}) {
    const sizeMm = (opt.sizeCm || 10) * 10, minLen = opt.minLen || 0.05;
    const chains = trace(blur(F, M, opt.blur ?? 1), M);
    const arcs = [];
    chains.forEach((ch, ci) => splitChain(ch, minLen).forEach(p => arcs.push({ ...p, chain: ci, closed: ch.closed, kind: "outline", len: plen(p.pts) })));
    const lines = arcs.slice(), conns = [];
    // Each stretch needs one end joined to one of its sheet's edges and the other end to the opposite
    // edge. Try both ways round and keep the one whose straight lines cross the least of the drawing.
    const cutsThrough = (seg, own) => {
      let n = 0;
      for (const b of arcs) {
        if (b === own) { const sh = seg[0], far = [sh[0] + (seg[1][0] - sh[0]) * 0.02, sh[1] + (seg[1][1] - sh[1]) * 0.02];
          if (polyDist([far, seg[1]], b.pts) < 1e-3) n += 100; continue; }
        const touchesEnd = [b.pts[0], b.pts[b.pts.length - 1]].some(q => Math.abs(q[0] - seg[0][0]) < 1e-9 && Math.abs(q[1] - seg[0][1]) < 1e-9);
        if (!touchesEnd && polyDist(seg, b.pts) < 1e-3) n += b.t === own.t ? 30 : 1;
      }
      return n;
    };
    for (const a of arcs) {
      if (a.forced) continue;
      const P = a.pts[0], Q = a.pts[a.pts.length - 1], ax = a.t === "b" ? 1 : 0;
      const to = (p, v) => ax ? [p[0], v] : [v, p[1]];
      const options = [[P, Q], [Q, P]].map(([u, v]) => {          // u goes to 0, v goes to 1
        const segs = []; if (!edgeOf(u)) segs.push([u.slice(), to(u, 0)]); if (!edgeOf(v)) segs.push([v.slice(), to(v, 1)]);
        return { segs, cost: segs.reduce((s, g) => s + cutsThrough(g, a), 0) + (u[ax] > v[ax] ? 0.5 : 0) };
      }).sort((x, y) => x.cost - y.cost);
      for (const g of options[0].segs) { const c = { t: a.t, pts: g, kind: "conn", from: a, len: plen(g) }; lines.push(c); conns.push(c); }
    }
    // A straight line that would run into the side of another stretch of the same sheet is instead
    // bent to that stretch's nearest end, and the other stretch's own line from that end is dropped:
    // the two stretches then share one cut from edge to edge (like the lines around Mogensen's A).
    for (let pass = 0; pass < 3; pass++) for (const c of conns.slice()) {
      if (!conns.includes(c)) continue;
      const E = c.pts[0], dir = c.t === "b" ? Math.sign(c.pts[1][1] - E[1]) : Math.sign(c.pts[1][0] - E[0]);
      let hit = null, hd = Infinity;
      for (const B of arcs) if (B !== c.from && B.t === c.t && polyDist(c.pts, B.pts) < 1e-3) {
        const P = B.pts[0], Q = B.pts[B.pts.length - 1], ax = c.t === "b" ? 1 : 0;
        const T = dir < 0 ? (P[ax] > Q[ax] ? P : Q) : (P[ax] < Q[ax] ? P : Q);      // B's end facing E
        const d = Math.abs(T[ax] - E[ax]); if (d < hd) { hd = d; hit = { B, T }; }
      }
      if (!hit) continue;
      const other = conns.find(o => o.from === hit.B && Math.abs(o.pts[0][0] - hit.T[0]) < 1e-9 && Math.abs(o.pts[0][1] - hit.T[1]) < 1e-9);
      c.pts = [E.slice(), hit.T.slice()]; c.len = plen(c.pts); c.joined = true;
      if (other) { conns.splice(conns.indexOf(other), 1); lines.splice(lines.indexOf(other), 1); }
    }
    const rules = [], warn = [];
    const ends = (l) => [l.pts[0], l.pts[l.pts.length - 1]];
    const same = (p, q) => Math.abs(p[0] - q[0]) < 1e-9 && Math.abs(p[1] - q[1]) < 1e-9;
    // Rules 1-2: a cut that reaches an edge belongs to that edge's sheet.
    const r12 = lines.filter(l => ends(l).some(q => { const e = edgeOf(q); return e && ((e === "top" || e === "bottom") !== (l.t === "b")); }));
    rules.push({ id: "1–2", ok: !r12.length, bad: r12, title: "Cuts that reach an edge belong to that edge's sheet",
      detail: r12.length ? `${r12.length} outline stretch(es) reach an edge that belongs to the other sheet. Keep the drawing off the edge, or run it straight across.` : "Holds." });
    // Rule 3: no two lines of the same sheet touch or cross, except where a line simply continues.
    const r3 = []; let closest = Infinity;
    const shorten = (l, S) => {           // drop the bit of a line next to a shared point
      const pts = same(l.pts[0], S) ? l.pts : l.pts.slice().reverse(); const out = [];
      let acc = 0; for (let k = 1; k < pts.length; k++) { acc += segLen(pts[k - 1], pts[k]); if (acc > 0.012) out.push(pts[k]); }
      return out.length ? (out.length === 1 ? [out[0], out[0]] : out) : null;
    };
    for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
      const A = lines[i], B = lines[j]; if (A.t !== B.t) continue;
      const S = ends(A).find(p => ends(B).some(q => same(p, q)));
      let d;
      if (S) { const a2 = shorten(A, S), b2 = shorten(B, S); d = a2 && b2 ? Math.min(polyDist(a2, B.pts), polyDist(A.pts, b2)) : Infinity; }
      else d = polyDist(A.pts, B.pts);
      if (d < 0.006) r3.push(A, B); else if (!S) closest = Math.min(closest, d);
    }
    const tiny = chains.map((ch, ci) => ({ ch, ps: arcs.filter(p => p.chain === ci) })).filter(o => o.ch.closed && new Set(o.ps.map(p => p.t)).size < 2);
    rules.push({ id: "3", ok: !r3.length && !tiny.length, bad: r3.concat(...tiny.map(o => o.ps)), title: "No two cuts in the same sheet touch or cross",
      detail: tiny.length ? `${tiny.length} shape(s) are too small or thin to split between the sheets. Make them bigger.` : r3.length ? `${r3.length / 2} place(s) where two cuts in one sheet meet: often a line from one shape runs into the side of another. Move the shapes apart sideways.` : "Holds." });
    rules.push({ id: "4", ok: true, bad: [], title: "Red lines start and end where a blue and a green line end", detail: "No red lines needed." });
    // Rules 5-6 and strips: join lines that meet end to end; every joined cut must run from one of its
    // sheet's edges to the opposite edge, and the k-th from one end must meet the k-th on the other side.
    function strips(t) {
      const L = lines.filter(l => l.t === t), key = (p) => `${p[0].toFixed(7)},${p[1].toFixed(7)}`;
      const uf = new Map(), find = (k) => { while (uf.get(k) !== k) k = uf.get(k); return k; };
      for (const l of L) for (const p of ends(l)) if (!uf.has(key(p))) uf.set(key(p), key(p));
      for (const l of L) uf.set(find(key(l.pts[0])), find(key(l.pts[l.pts.length - 1])));
      const [e1, e2, ax] = t === "b" ? ["top", "bottom", 0] : ["left", "right", 1];
      const pts = (e) => { const s = new Map(); for (const l of L) for (const p of ends(l)) if (edgeOf(p) === e) s.set(key(p), p); return [...s.values()].sort((u, v) => u[ax] - v[ax]); };
      const A = pts(e1), B = pts(e2), bad = [];
      const comp = new Map(); for (const l of L) { const c = find(key(l.pts[0])); if (!comp.has(c)) comp.set(c, []); comp.get(c).push(l); }
      for (const [c, ls] of comp) { const edgePts = new Set(); for (const l of ls) for (const p of ends(l)) if (edgeOf(p)) edgePts.add(key(p)); if (edgePts.size !== 2) bad.push(...ls); }
      if (A.length === B.length) for (let k = 0; k < A.length; k++) if (find(key(A[k])) !== find(key(B[k]))) bad.push(...L.filter(l => find(key(l.pts[0])) === find(key(A[k]))));
      return { n: comp.size, ok: !bad.length && A.length === B.length, bad, A: A.length, B: B.length };
    }
    const sb = strips("b"), sg = strips("g");
    rules.push({ id: "5–6", ok: sb.ok && sg.ok, bad: sb.bad.concat(sg.bad), title: "Every cut runs from one edge of its sheet to the opposite edge",
      detail: sb.ok && sg.ok ? `Holds: the left sheet gets ${sb.n + 1} strips and the right sheet ${sg.n + 1}.` : "Some cuts don't join up into lines from edge to edge, so those strips can't be braided." });
    rules.push({ id: "extra", ok: !tiny.length && sb.ok && sg.ok, bad: [], title: "No cut floats in the middle of a sheet",
      detail: sb.ok && sg.ok ? "Holds: every cut is part of a strip edge, so the hearts braid like a classic one." : "Fix the rules above first." });
    // How much the added lines change the picture, and practical warnings.
    let through = 0;
    for (const c of conns) for (const a of arcs) if (a !== c.from && !ends(a).some(p => same(p, c.pts[0])) && polyDist(c.pts, a.pts) < 1e-3) { through++; break; }
    if (through) warn.push(`${through} of the added straight lines run through another part of your drawing, so the colours flip there. Moving shapes apart, or keeping one shape per row, avoids it.`);
    const narrow = closest * sizeMm;
    if (isFinite(narrow) && narrow < 4 && !r3.length) warn.push(`Two cuts in the same sheet come within ${narrow.toFixed(1)} mm of each other: a strip that narrow is hard to braid.`);
    const shortest = arcs.length ? Math.min(...arcs.map(p => p.len)) : 0;
    if (arcs.length && shortest * sizeMm < 5) warn.push(`The shortest cut is ${(shortest * sizeMm).toFixed(1)} mm: fiddly.`);
    return { ok: rules.every(r => r.ok), rules, warn, pieces: lines, arcs, conns, chains,
      stats: { cutsL: sb.n, cutsR: sg.n, stripsL: sb.n + 1, stripsR: sg.n + 1, lenL: plen0(lines, "b"), lenR: plen0(lines, "g"), shortest, closest, through } };
  }
  const plen0 = (ps, t) => ps.filter(p => p.t === t).reduce((s, p) => s + plen(p.pts), 0);

  // Which sheet is outermost at (x, y): the drawn picture, flipped once for every added line crossed on
  // the way to the tip (left along the row, then down the left edge).
  function flipsAt(conns, x, y) {
    let f = 0;
    const hits = (a, b, p, q) => {          // does segment a-b properly cross segment p-q?
      const cr = (o, u, v) => (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0]);
      const d1 = cr(p, q, a), d2 = cr(p, q, b), d3 = cr(a, b, p), d4 = cr(a, b, q);
      return ((d1 > 0) !== (d2 > 0)) && ((d3 > 0) !== (d4 > 0));
    };
    const P = [x, y], L = [0, y], T = [0, 1 + 1e-9];
    for (const c of conns) {
      const [a, b] = c.pts;
      if (hits(a, b, P, L)) f ^= 1;
      // crossing the left edge on the way down to the tip: only lines that end on the left edge
      const e = a[0] === 0 ? a : b[0] === 0 ? b : null;
      if (e && e[1] > y) f ^= 1;
    }
    return f;
  }

  // Paint the outer ring of the field one colour (the "keep it off the edge" fix).
  function ringFix(F, M, w = 2) {
    let ones = 0, n = 0;
    const ring = (x, y) => x < w || y < w || x >= M - w || y >= M - w;
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (ring(x, y)) { ones += F[y * M + x] > 0.5; n++; }
    const v = ones * 2 > n ? 1 : 0, G = F.slice();
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (ring(x, y)) G[y * M + x] = v;
    return G;
  }

  const API = { blur, trace, simplify, splitChain, analyse, ringFix, edgeOf, polyDist, flipsAt };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.JulehjerteFree = API;
})(typeof window !== "undefined" ? window : globalThis);
