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
  const ends = (l) => [l.pts[0], l.pts[l.pts.length - 1]];
  const same = (p, q) => Math.abs(p[0] - q[0]) < 1e-9 && Math.abs(p[1] - q[1]) < 1e-9;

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
    const { rules, warn, sb, sg, closest, r3 } = checkLines(lines, arcs, chains);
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

  // Mogensen's rules 1-6 (plus loose pieces) on a finished set of lines: t = "b" (left sheet),
  // "g" (right sheet) or "r" (red: cut in both sheets, no colour change).
  function checkLines(lines, arcs, chains) {
    const rules = [], warn = [];
    // Rules 1-2: a cut that reaches an edge belongs to that edge's sheet.
    const r12 = lines.filter(l => ends(l).some(q => { const e = edgeOf(q); return e && (l.t === "r" || (e === "top" || e === "bottom") !== (l.t === "b")); }));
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
      const A = lines[i], B = lines[j]; if (A.t !== B.t && A.t !== "r" && B.t !== "r") continue;
      const S = ends(A).find(p => ends(B).some(q => same(p, q)));
      let d;
      if (S) { const a2 = shorten(A, S), b2 = shorten(B, S); d = a2 && b2 ? Math.min(polyDist(a2, B.pts), polyDist(A.pts, b2)) : Infinity; }
      else d = polyDist(A.pts, B.pts);
      if (d < 0.006) r3.push(A, B); else if (!S) closest = Math.min(closest, d);
    }
    const tiny = chains.map((ch, ci) => ({ ch, ps: arcs.filter(p => p.chain === ci) })).filter(o => o.ch.closed && new Set(o.ps.map(p => p.t)).size < 2);
    rules.push({ id: "3", ok: !r3.length && !tiny.length, bad: r3.concat(...tiny.map(o => o.ps)), title: "No two cuts in the same sheet touch or cross",
      detail: tiny.length ? `${tiny.length} shape(s) are too small or thin to split between the sheets. Make them bigger.` : r3.length ? `${r3.length / 2} place(s) where two cuts in one sheet meet: often a line from one shape runs into the side of another. Move the shapes apart sideways.` : "Holds." });
    const reds = lines.filter(l => l.t === "r"), r4 = reds.filter(l => !ends(l).every(p => ["b", "g"].every(t => lines.some(m => m.t === t && ends(m).some(q => same(p, q))))));
    rules.push({ id: "4", ok: !r4.length, bad: r4, title: "Red lines start and end where a blue and a green line end",
      detail: !reds.length ? "No red lines needed." : r4.length ? `${r4.length} red line(s) end somewhere else.` : `Holds for all ${reds.length} red lines.` });
    // Rules 5-6 and strips: join lines that meet end to end; every joined cut must run from one of its
    // sheet's edges to the opposite edge, and the k-th from one end must meet the k-th on the other side.
    function strips(t) {
      const L = lines.filter(l => l.t === t || l.t === "r"), key = (p) => `${p[0].toFixed(7)},${p[1].toFixed(7)}`;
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
    return { rules, warn, sb, sg, closest, r3 };
  }
  const plen0 = (ps, t) => ps.filter(p => p.t === t || p.t === "r").reduce((s, p) => s + plen(p.pts), 0);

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
    return f ^ (conns.flip0 ? 1 : 0);
  }

  // Pixel-grid helpers for routing red lines: distance stamps, breadth-first search, pulling paths tight.
  // reg gives each pixel a region id; a route stays inside one region.
  function kit(M, reg) {
    const px = 1 / M;
    const ptSeg = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy || 1e-12; let t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L; t = Math.max(0, Math.min(1, t)); return [Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy), t]; };
    const stamp = (mask, pts, r, closed) => {       // mark cells within r of a polyline
      const m = closed ? pts.length : pts.length - 1;
      for (let k = 0; k < m; k++) {
        const a = pts[k], b = pts[(k + 1) % pts.length];
        const x0 = Math.max(0, Math.floor((Math.min(a[0], b[0]) - r) * M)), x1 = Math.min(M - 1, Math.ceil((Math.max(a[0], b[0]) + r) * M));
        const y0 = Math.max(0, Math.floor((Math.min(a[1], b[1]) - r) * M)), y1 = Math.min(M - 1, Math.ceil((Math.max(a[1], b[1]) + r) * M));
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (ptSeg([(x + .5) * px, (y + .5) * px], a, b)[0] < r) mask[y * M + x] = 1;
      }
    };
    const cell = (k) => [((k % M) + .5) * px, (Math.floor(k / M) + .5) * px];
    // breadth-first search over free pixels of one region, then pull the path tight
    function route(blk, R, sources, isTarget) {
      const prev = new Int32Array(M * M).fill(-2), q = [];
      for (const k of sources) if (!blk[k] && reg[k] === R && prev[k] === -2) { prev[k] = -1; q.push(k); }
      for (let h = 0; h < q.length; h++) {
        const k = q[h];
        if (isTarget(k)) { const path = []; for (let c = k; c >= 0; c = prev[c]) path.push(c); return path.reverse(); }
        const x = k % M, y = (k - x) / M;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          const xx = x + dx, yy = y + dy; if ((!dx && !dy) || xx < 0 || yy < 0 || xx >= M || yy >= M) continue;
          const j = yy * M + xx; if (prev[j] !== -2 || blk[j] || reg[j] !== R) continue;
          if (dx && dy && (blk[y * M + xx] || blk[yy * M + x])) continue;
          prev[j] = k; q.push(j);
        }
      }
      return null;
    }
    const clear = (blk, R, a, b) => { const L = segLen(a, b), m = Math.ceil(L / (0.4 * px)); for (let t = 0; t <= m; t++) { const x = Math.floor((a[0] + (b[0] - a[0]) * t / m) * M), y = Math.floor((a[1] + (b[1] - a[1]) * t / m) * M), k = y * M + x; if (blk[k] || reg[k] !== R) return false; } return true; };
    const pull = (blk, R, pts) => { const out = [pts[0]]; let i = 0; while (i < pts.length - 1) { let j = pts.length - 1; while (j > i + 1 && !clear(blk, R, pts[i], pts[j])) j--; out.push(pts[j]); i = j; } return out; };
    return { ptSeg, stamp, cell, route, clear, pull };
  }

  // ---------- "Keep my colours": Mogensen's Pacman method (guide pages 8-10) ----------
  // Every shape is threaded on red lines (cut in both sheets, so no colour change) between two small
  // squares in opposite corners. A shape's outline is split where the red lines meet it: one side is cut
  // in the left sheet (blue), the other in the right sheet (green). A shape with holes gets two more
  // meeting points, one on each side, and its holes are threaded inside it the same way. The left sheet
  // then has one cut from its lobe edge to its fold (corner square, red, blue, red, blue, ..., corner
  // square) and so does the right sheet: a 2 x 2 heart whose picture keeps its colours everywhere except
  // in the two corner squares.
  function analyseKeep(F0, M, opt = {}) {
    const sizeMm = (opt.sizeCm || 10) * 10;
    const F = ringFix(F0, M, opt.ring ?? 3);
    const chains = trace(blur(F, M, opt.blur ?? 1), M).filter(c => c.closed && c.pts.length >= 3);
    const n = chains.length, px = 1 / M, D = 1.5 * px;
    // geometry of each outline: arc length, area, nesting
    const G = chains.map(ch => {
      const P = ch.pts, cum = [0]; for (let k = 1; k <= P.length; k++) cum.push(cum[k - 1] + segLen(P[k - 1], P[k % P.length]));
      let A = 0; for (let k = 0; k < P.length; k++) { const a = P[k], b = P[(k + 1) % P.length]; A += a[0] * b[1] - b[0] * a[1]; }
      const c = P.reduce((s, p) => [s[0] + p[0] / P.length, s[1] + p[1] / P.length], [0, 0]);
      return { P, cum, L: cum[P.length], area: Math.abs(A) / 2, c, kids: [], parent: -1, depth: 0 };
    });
    const inside = (p, P) => { let o = false; for (let k = 0, j = P.length - 1; k < P.length; j = k++) { const a = P[k], b = P[j]; if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) o = !o; } return o; };
    for (let i = 0; i < n; i++) {
      const q = [(G[i].P[0][0] + G[i].P[1][0]) / 2, (G[i].P[0][1] + G[i].P[1][1]) / 2];
      let best = -1; for (let j = 0; j < n; j++) if (j !== i && G[j].area > G[i].area && inside(q, G[j].P) && (best < 0 || G[j].area < G[best].area)) best = j;
      G[i].parent = best;
    }
    const top = []; for (let i = 0; i < n; i++) (G[i].parent < 0 ? top : G[G[i].parent].kids).push(i);
    const depthOf = (i) => G[i].parent < 0 ? 1 : 1 + depthOf(G[i].parent);
    for (let i = 0; i < n; i++) G[i].depth = depthOf(i);
    // region of every pixel: the innermost outline around its centre (-1 = background)
    const reg = new Int16Array(M * M).fill(-1);
    [...G.keys()].sort((a, b) => G[a].depth - G[b].depth).forEach(i => {
      const P = G[i].P;
      for (let y = 0; y < M; y++) {
        const yc = (y + .5) * px, xs = [];
        for (let k = 0, j = P.length - 1; k < P.length; j = k++) { const a = P[k], b = P[j]; if ((a[1] > yc) !== (b[1] > yc)) xs.push((b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]) + a[0]); }
        xs.sort((u, v) => u - v);
        for (let t = 0; t + 1 < xs.length; t += 2) for (let x = Math.max(0, Math.ceil(xs[t] * M - .5)); x < M && (x + .5) * px <= xs[t + 1]; x++) reg[y * M + x] = i;
      }
    });
    const { ptSeg, stamp, cell, route, pull } = kit(M, reg);
    const base = new Uint8Array(M * M);
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (x < 2 || y < 2 || x >= M - 2 || y >= M - 2) base[y * M + x] = 1;
    for (const g of G) stamp(base, g.P, D, true);
    const nearCache = new Map();
    const near = (i) => { if (!nearCache.has(i)) { const m = new Uint8Array(M * M); stamp(m, G[i].P, 3.2 * px, true); nearCache.set(i, m); } return nearCache.get(i); };
    const project = (i, p) => {              // nearest point of outline i to p, with its arc-length position
      const g = G[i]; let best = [Infinity];
      for (let k = 0; k < g.P.length; k++) { const a = g.P[k], b = g.P[(k + 1) % g.P.length], [d, t] = ptSeg(p, a, b); if (d < best[0]) best = [d, k, t]; }
      const [, k, t] = best, a = g.P[k], b = g.P[(k + 1) % g.P.length];
      return { p: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], s: g.cum[k] + t * (g.cum[k + 1] - g.cum[k]) };
    };
    const cyc = (i, a, b) => { const L = G[i].L; return ((b - a) % L + L) % L; };       // forward distance along outline i
    // part of outline i from position s0 forward to s1, with exact end points
    const sub = (i, j0, j1) => {
      const g = G[i], out = [j0.p], e = cyc(i, j0.s, j1.s);
      for (let lap = 0; lap < 2; lap++) for (let k = 0; k < g.P.length; k++) { const d = cyc(i, j0.s, g.cum[k] + lap * g.L); if (lap === 0 && d > 1e-12 && d < e - 1e-12) out.push([d, g.P[k]]); }
      const mid = out.slice(1).sort((u, v) => u[0] - v[0]).map(u => u[1]);
      return [j0.p, ...mid, j1.p];
    };
    // A terminal is where a red line starts or ends: a fixed point, or anywhere on part of an outline.
    const fixedT = (p) => ({ p, cells: (() => { const out = []; for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (Math.hypot((x + .5) * px - p[0], (y + .5) * px - p[1]) < 4 * px) out.push(y * M + x); return out; })() });
    const arcT = (i, R, from, len) => {       // outline i, positions from..from+len (forward), seen from region R
      const nr = near(i), cells = [];
      for (let k = 0; k < M * M; k++) if (nr[k] && reg[k] === R) { const pr = project(i, cell(k)); if (cyc(i, from, pr.s) < len) cells.push(k); }
      return { i, cells, set: new Set(cells) };
    };
    const endOf = (T, k) => T.p ? { p: T.p } : project(T.i, cell(k));
    // Thread kids of region R from terminal A to terminal Z with red lines; returns red lines and junctions.
    function thread(blk, R, A, Z, kids, depth) {
      const reds = [], junc = new Map();
      const dir = (() => { const a = A.p || G[A.i].c, z = Z.p || G[Z.i].c; return [z[0] - a[0], z[1] - a[1]]; })();
      const orders = [kids.slice().sort((u, v) => (G[u].c[0] * dir[0] + G[u].c[1] * dir[1]) - (G[v].c[0] * dir[0] + G[v].c[1] * dir[1]))];
      if (kids.length > 1) orders.push(null);       // null: greedy nearest-first
      for (const order of orders) {
        const b = blk.slice(), out = [], J = new Map(); let cur = A, ok = true, left = kids.slice(), start = null, end = null;
        const lay = (T, path, endP) => { const st = endOf(T, path[0]); const pts = [st.p, ...pull(b, R, path.map(cell)), endP]; out.push({ t: "r", pts, kind: "red" }); stamp(b, pts.slice(1, -1), D, false); return st; };
        for (let step = 0; step < kids.length && ok; step++) {
          let c, path;
          if (order) { c = order[step]; const nr = near(c); path = route(b, R, cur.cells, k => nr[k]); }
          else { path = route(b, R, cur.cells, k => left.some(i => near(i)[k])); c = path && left.find(i => near(i)[path[path.length - 1]]); }
          if (!path) { ok = false; break; }
          left = left.filter(i => i !== c);
          const inn = project(c, cell(path[path.length - 1]));
          const st = lay(cur, path, inn.p); if (cur.kid) J.get(cur.i).out = st; else start = st;
          J.set(c, { in: inn });
          const L = G[c].L, m = Math.max(0.2 * L, 6 * px);
          cur = arcT(c, R, inn.s + m, L - 2 * m); cur.kid = true;
        }
        if (ok) {
          const path = route(b, R, cur.cells, k => Z.set ? Z.set.has(k) : Z.cells.includes(k));
          if (!path) ok = false;
          else { const zp = endOf(Z, path[path.length - 1]); const st = lay(cur, path, zp.p); if (cur.kid) J.get(cur.i).out = st; else start = st; end = zp; }
        }
        if (!ok) continue;
        // holes: thread each kid's own kids inside it, from one side of its outline to the other
        for (const c of kids) {
          const j = J.get(c);
          if (!G[c].kids.length) continue;
          const L = G[c].L, a = cyc(c, j.in.s, j.out.s), m = 0.12;
          const sideA = arcT(c, c, j.in.s + m * a, (1 - 2 * m) * a), sideB = arcT(c, c, j.out.s + m * (L - a), (1 - 2 * m) * (L - a));
          const sub2 = thread(b, c, sideA, sideB, G[c].kids, depth + 1);
          if (!sub2) { ok = false; break; }
          out.push(...sub2.reds); for (const [k, v] of sub2.junc) J.set(k, v);
          j.o2 = sub2.start; j.o4 = sub2.end;
        }
        if (!ok) continue;
        return { reds: out, junc: J, start, end };
      }
      return null;
    }
    const d = opt.cap || 0.07, tries = [];
    for (const pair of [[[0, 0], [1, 1]], [[1, 0], [0, 1]]]) {
      const caps = pair.map(([cx, cy]) => { const p = [cx ? 1 - d : d, cy ? 1 - d : d]; return { p, b: { t: "b", pts: [p, [p[0], cy]], kind: "cap" }, g: { t: "g", pts: [p, [cx, p[1]]], kind: "cap" } }; });
      const blk = base.slice(); for (const c of caps) { stamp(blk, c.b.pts, D, false); stamp(blk, c.g.pts, D, false); }
      for (const c of caps) for (let k = 0; k < M * M; k++) if (Math.hypot(cell(k)[0] - c.p[0], cell(k)[1] - c.p[1]) < 2.2 * px) blk[k] = 0;   // let the red line leave the corner point
      const Z = fixedT(caps[1].p); Z.set = new Set(Z.cells);
      const th = thread(blk, -1, fixedT(caps[0].p), Z, top, 0);
      if (!th) { tries.push(null); continue; }
      // split every outline at its meeting points and give the sides to the two sheets
      const arcs = [];
      for (let i = 0; i < n; i++) {
        const j = th.junc.get(i); if (!j) continue;
        const pts = j.o2 ? [j.in, j.o2, j.out, j.o4] : [j.in, j.out];
        const parts = pts.map((u, k) => sub(i, u, pts[(k + 1) % pts.length]));
        const score = (t0) => parts.reduce((s, q, k) => { let v = 0; for (let m = 1; m < q.length; m++) v += Math.abs(q[m][1] - q[m - 1][1]) - Math.abs(q[m][0] - q[m - 1][0]); return s + (((k % 2 === 0) === (t0 === "b")) ? v : -v); }, 0);
        const t0 = score("b") >= score("g") ? "b" : "g", t1 = t0 === "b" ? "g" : "b";
        parts.forEach((q, k) => arcs.push({ t: k % 2 === 0 ? t0 : t1, pts: q, chain: i, closed: true, kind: "outline", len: plen(q) }));
      }
      const capLines = caps.flatMap(c => [c.b, c.g]);
      const lines = [...capLines, ...th.reds, ...arcs];
      for (const l of lines) l.len = plen(l.pts);
      const chk = checkLines(lines, arcs, chains);
      const drawnInCaps = caps.reduce((s, c) => { let v = 0; for (let k = 0; k < M * M; k++) { const [x, y] = cell(k); if (Math.abs(x - (c.p[0] < .5 ? 0 : 1)) < d && Math.abs(y - (c.p[1] < .5 ? 0 : 1)) < d && reg[k] >= 0) v++; } return s + v; }, 0);
      tries.push({ lines, arcs, caps: capLines, chk, cost: (chk.rules.every(r => r.ok) ? 0 : 1e6) + drawnInCaps * 10 + th.reds.reduce((s, r) => s + plen(r.pts), 0) });
    }
    const best = tries.filter(Boolean).sort((a, b) => a.cost - b.cost)[0];
    if (!best) {
      const rules = [{ id: "keep", ok: false, bad: [], title: "Every shape can be reached by a red line", detail: "Couldn't run red lines from corner to corner through every shape without crossing a cut. Move the shapes apart, or switch to the woven background." }];
      return { ok: false, rules, warn: [], pieces: [], arcs: [], conns: [], chains, field: F, stats: { cutsL: 0, cutsR: 0, stripsL: 0, stripsR: 0, lenL: 0, lenR: 0, shortest: 0, closest: Infinity, through: 0, reds: 0 } };
    }
    const { rules, warn, sb, sg, closest } = best.chk;
    const narrow = closest * sizeMm;
    if (isFinite(narrow) && narrow < 4 && rules.every(r => r.ok)) warn.push(`Two cuts in the same sheet come within ${narrow.toFixed(1)} mm of each other: a strip that narrow is hard to braid.`);
    const shortest = best.arcs.length ? Math.min(...best.arcs.map(p => p.len)) : 0;
    if (best.arcs.length && shortest * sizeMm < 5) warn.push(`The shortest cut is ${(shortest * sizeMm).toFixed(1)} mm: fiddly.`);
    const reds = best.lines.filter(l => l.t === "r").length;
    best.caps.flip0 = flipsAt(best.caps, 0.5, 0.5) === 1;      // a corner square at the tip: measure colours from the middle instead
    return { ok: rules.every(r => r.ok), rules, warn, pieces: best.lines, arcs: best.arcs, conns: best.caps, chains, field: F,
      stats: { cutsL: sb.n, cutsR: sg.n, stripsL: sb.n + 1, stripsR: sg.n + 1, lenL: plen0(best.lines, "b"), lenR: plen0(best.lines, "g"), shortest, closest, through: 0, reds } };
  }

  // ---------- "Woven background": a classic n x n heart with a one-colour picture on top ----------
  // Like the Pac-Man on page 8 of the guide: the strips' straight edges are cut everywhere outside the
  // picture; inside it nothing changes colour, so the edges stop at its outline. Along the outline, a
  // cut is needed only where the woven square next to it has the other colour. Those outline cuts join
  // two strip edges. When they join a left-sheet edge (blue) to a right-sheet edge (green), the outline
  // cut takes one of the two colours and a red line (cut in both sheets, no colour change) runs from its
  // other end, through the picture, to another such point. The page searches the choices and keeps
  // one where every cut in each sheet runs from edge to opposite edge (rules 5-6).
  const inPoly = (p, P) => { let o = false; for (let k = 0, j = P.length - 1; k < P.length; j = k++) { const a = P[k], b = P[j]; if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) o = !o; } return o; };
  function analyseWoven(F0, M, opt = {}) {
    const n = opt.n || 4;
    const uni = Array.from({ length: n - 1 }, (_, i) => (i + 1) / n);
    const r0 = wovenAt(F0, M, opt, uni, uni);
    if ((r0.ok && !r0.stats.hidden) || !r0.shapes || opt.even) return r0;
    // The guide (page 9): make the middle strips wider to give the figure room. Put one strip edge through
    // the middle of each shape in each direction and keep the other edges clear of it.
    const xs = layoutAxis(r0.shapes, 0, n), ys = layoutAxis(r0.shapes, 1, n);
    if (!xs || !ys) return r0;
    const r1 = wovenAt(F0, M, opt, xs, ys);
    if (r1.ok && !(r0.ok && r1.stats.hidden >= r0.stats.hidden)) { r1.warn.unshift("Some strips are wider than others to make room for your picture, as the guide suggests."); return r1; }
    return r0;
  }
  function layoutAxis(shapes, ax, n) {
    const pins = [], bad = [];
    for (const sh of shapes.slice().sort((a, b) => b.area - a.area)) {
      const c = sh.c[ax], lo = sh.box[ax] - 0.03, hi = sh.box[ax + 2] + 0.03;
      if (!pins.some(p => p > lo && p < hi)) pins.push(c);
      bad.push([lo, hi]);
    }
    if (pins.length > n - 1) return null;
    pins.sort((a, b) => a - b);
    const anchors = [0, ...pins, 1], extra = n - 1 - pins.length, gaps = [];
    for (let k = 0; k + 1 < anchors.length; k++) gaps.push(anchors[k + 1] - anchors[k]);
    const total = gaps.reduce((a, b) => a + b, 0), share = gaps.map(g => g / total * extra), cnt = share.map(Math.floor);
    const left = extra - cnt.reduce((a, b) => a + b, 0);
    share.map((s, k) => [s - cnt[k], k]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(([, k]) => cnt[k]++);
    const out = pins.slice();
    gaps.forEach((g, k) => { for (let j = 1; j <= cnt[k]; j++) {
      let x = anchors[k] + g * j / (cnt[k] + 1);
      for (const [lo, hi] of bad) if (x > lo && x < hi) x = (x - lo < hi - x && lo > anchors[k] + 0.04) ? lo : hi;
      out.push(x);
    } });
    out.sort((a, b) => a - b);
    for (let k = 0; k < out.length; k++) if (out[k] < 0.05 || out[k] > 0.95 || (k && out[k] - out[k - 1] < 0.065) || (!k && out[k] < 0.065) || (k === out.length - 1 && out[k] > 0.935)) return null;
    return out;
  }
  function wovenAt(F0, M, opt, XS, YS) {
    const n = XS.length + 1, sizeMm = (opt.sizeCm || 10) * 10, px = 1 / M, D = 1.5 * px;
    const cellIdx = (q, P) => P.reduce((c, x) => c + (q >= x), 0);
    const F = ringFix(F0, M, opt.ring ?? 3), b0 = F[0] > 0.5 ? 1 : 0, v = 1 - b0;
    const chains = trace(blur(F, M, opt.blur ?? 1), M).filter(c => c.closed && c.pts.length >= 3);
    const G = chains.map(ch => { const P = ch.pts, cum = [0]; for (let k = 1; k <= P.length; k++) cum.push(cum[k - 1] + segLen(P[k - 1], P[k % P.length])); return { P, cum, L: cum[P.length] }; });
    const inS = (p) => chains.reduce((o, ch) => o ^ inPoly(p, ch.pts), false);
    // pixels inside the picture, and its connected pieces
    const S = new Uint8Array(M * M);
    for (let y = 0; y < M; y++) {
      const yc = (y + .5) * px, xs = [];
      for (const { P } of G) for (let k = 0, j = P.length - 1; k < P.length; j = k++) { const a = P[k], b = P[j]; if ((a[1] > yc) !== (b[1] > yc)) xs.push((b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]) + a[0]); }
      xs.sort((u, w) => u - w);
      for (let t = 0; t + 1 < xs.length; t += 2) for (let x = Math.max(0, Math.ceil(xs[t] * M - .5)); x < M && (x + .5) * px <= xs[t + 1]; x++) S[y * M + x] = 1;
    }
    const comp = new Int32Array(M * M).fill(-1); let nc = 0;
    for (let k = 0; k < M * M; k++) if (S[k] && comp[k] < 0) { const st = [k]; comp[k] = nc; while (st.length) { const c = st.pop(), x = c % M, y = (c - x) / M; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const xx = x + dx, yy = y + dy, j = yy * M + xx; if (xx >= 0 && yy >= 0 && xx < M && yy < M && S[j] && comp[j] < 0) { comp[j] = nc; st.push(j); } } } nc++; }
    const shapes = () => { const out = []; for (let c = 0; c < nc; c++) out.push({ area: 0, sx: 0, sy: 0, box: [1, 1, 0, 0] }); for (let k = 0; k < M * M; k++) if (comp[k] >= 0) { const o = out[comp[k]], x = (k % M + .5) * px, y = (Math.floor(k / M) + .5) * px; o.area++; o.sx += x; o.sy += y; o.box = [Math.min(o.box[0], x), Math.min(o.box[1], y), Math.max(o.box[2], x), Math.max(o.box[3], y)]; } return out.map(o => ({ area: o.area, c: [o.sx / o.area, o.sy / o.area], box: o.box })); };
    const compAt = (p) => { const x = Math.min(M - 1, Math.max(0, Math.floor(p[0] * M))), y = Math.min(M - 1, Math.max(0, Math.floor(p[1] * M))); return comp[y * M + x]; };
    const atS = (g, s) => { s = ((s % g.L) + g.L) % g.L; let k = 0; while (k < g.P.length - 1 && g.cum[k + 1] < s) k++; const a = g.P[k], b = g.P[(k + 1) % g.P.length], t = (s - g.cum[k]) / ((g.cum[k + 1] - g.cum[k]) || 1e-12); return { p: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], d: [b[0] - a[0], b[1] - a[1]] }; };
    const cyc = (g, a, b) => ((b - a) % g.L + g.L) % g.L;
    const sub = (g, r0, r1) => { const e = cyc(g, r0.s, r1.s), mid = []; for (let k = 0; k < g.P.length; k++) { const d = cyc(g, r0.s, g.cum[k]); if (d > 1e-12 && d < e - 1e-12) mid.push([d, g.P[k]]); } return [r0.p, ...mid.sort((a, b) => a[0] - b[0]).map(u => u[1]), r1.p]; };
    // where the outlines cross the strip edges
    const lines0 = [], recs = [];
    for (let i = 1; i < n; i++) for (const t of ["b", "g"]) {
      const pos = (t === "b" ? XS : YS)[i - 1], c = pos + 1e-7, ax = t === "b" ? 0 : 1;
      const on = [];
      G.forEach((g, ci) => { for (let k = 0; k < g.P.length; k++) { const a = g.P[k], b = g.P[(k + 1) % g.P.length]; if ((a[ax] - c) * (b[ax] - c) < 0) { const u = (c - a[ax]) / (b[ax] - a[ax]), p = [a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])]; p[ax] = pos; const r = { ci, s: g.cum[k] + u * (g.cum[k + 1] - g.cum[k]), p, t }; on.push(r); recs.push(r); } } });
      on.sort((u, w) => u.p[1 - ax] - w.p[1 - ax]);
      const st = ax ? [0, pos] : [pos, 0], en = ax ? [1, pos] : [pos, 1];
      const pts = [st, ...on.map(r => r.p), en];
      if (pts.length % 2) return fail("A shape touches a strip edge exactly at a corner of its outline. Move it a little.");
      for (let k = 0; k < pts.length; k += 2) lines0.push({ t, pts: [pts[k], pts[k + 1]], kind: "grid" });
    }
    function fail(msg) {
      const rules = [{ id: "woven", ok: false, bad: [], title: "The picture fits the woven strips", detail: msg }];
      return { ok: false, rules, warn: [], pieces: [], arcs: [], conns: [], chains, field: F, shapes: shapes(), stats: { cutsL: 0, cutsR: 0, stripsL: 0, stripsR: 0, lenL: 0, lenR: 0, shortest: 0, closest: Infinity, through: 0, reds: 0 } };
    }
    // pieces of every outline between crossings, with the woven square on their outer side
    const pieces = [];
    G.forEach((g, ci) => {
      const rs = recs.filter(r => r.ci === ci).sort((a, b) => a.s - b.s);
      const look = (s) => { const { p, d } = atS(g, s), L = Math.hypot(d[0], d[1]) || 1, nn = [-d[1] / L * 2 * px, d[0] / L * 2 * px], q1 = [p[0] + nn[0], p[1] + nn[1]], q2 = [p[0] - nn[0], p[1] - nn[1]]; const o = inS(q1) ? q2 : q1, i = o === q1 ? q2 : q1; return { par: (cellIdx(o[0], XS) + cellIdx(o[1], YS)) & 1, comp: compAt(i) }; };
      if (!rs.length) { pieces.push({ ci, float: true, ...look(0) }); return; }
      rs.forEach((r0, k) => { const r1 = rs[(k + 1) % rs.length], sm = r0.s + cyc(g, r0.s, r1.s) / 2; pieces.push({ ci, r0, r1, pts: sub(g, r0, r1), ...look(sm) }); });
    });
    const results = [];
    for (const phase of [0, 1]) {
      const change = pieces.filter(q => (q.par ^ phase) !== v);
      if (change.some(q => q.float)) { results.push({ msg: "A shape sits inside one woven square without touching a strip edge, so its cut would float in the middle of a sheet. Move it onto an edge between two squares, change the number of strips, or use Keep my colours." }); continue; }
      const hidden = pieces.filter(q => q.float && (q.par ^ phase) === v).length;
      const arcs = change.map(q => ({ ...q, len: plen(q.pts) }));
      // Each outline cut belongs to one sheet. Where its end meets a strip edge of the other sheet, a red
      // line starts there (rule 4). Try the natural choices first (no red line where the edges agree).
      const K0 = arcs.length;
      const order = [...Array(Math.min(1 << K0, 1 << 14)).keys()].map(m => [m, arcs.reduce((c, a, k) => c + (a.r0.t === a.r1.t && ((m >> k) & 1) ? 1 : 0), 0)]).sort((x, y) => x[1] - y[1]).map(x => x[0]);
      const ids = new Map(), id = (p) => { if (!ids.has(p)) ids.set(p, ids.size); return ids.get(p); };
      const pathsOK = (typed, reds) => {
        for (const t of ["b", "g"]) {
          const L = lines0.filter(l => l.t === t).map(l => l.pts).concat(typed.filter(a => a.t === t).map(a => [a.r0.p, a.r1.p]), reds);
          const par = new Map(), deg = new Map(), find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
          for (const [a, b] of L) for (const p of [a, b]) { const k = id(p); if (!par.has(k)) par.set(k, k); deg.set(k, (deg.get(k) || 0) + 1); if (deg.get(k) > 2) return false; }
          for (const [a, b] of L) par.set(find(id(a)), find(id(b)));
          const ax = t === "b" ? 1 : 0, lo = [], hi = [], seen = new Map();
          for (const [a, b] of L) for (const p of [a, b]) if (p[ax] === 0 || p[ax] === 1) { (p[ax] === 0 ? lo : hi).push(p); const r = find(id(p)); seen.set(r, (seen.get(r) || 0) + 1); }
          for (const [a] of L) if ((seen.get(find(id(a))) || 0) !== 2) return false;
          if (lo.length !== hi.length) return false;
          lo.sort((p, q) => p[1 - ax] - q[1 - ax]); hi.sort((p, q) => p[1 - ax] - q[1 - ax]);
          for (let k = 0; k < lo.length; k++) if (find(id(lo[k])) !== find(id(hi[k]))) return false;
        }
        return true;
      };
      const matchings = (list) => { if (!list.length) return [[]]; const [a, ...rest] = list, out = []; rest.forEach((b, k) => { for (const m of matchings(rest.filter((_, j) => j !== k))) out.push([[a, b], ...m]); }); return out; };
      const good = []; let evals = 0;
      for (const mask of order) {
        if (evals > 20000 || good.length >= 8) break;
        const typed = arcs.map((a, k) => ({ ...a, t: a.r0.t === a.r1.t ? ((mask >> k) & 1 ? (a.r0.t === "b" ? "g" : "b") : a.r0.t) : ((mask >> k) & 1 ? a.r1.t : a.r0.t) }));
        const pts = []; typed.forEach(a => { for (const r of [a.r0, a.r1]) if (r.t !== a.t) pts.push({ p: r.p, comp: a.comp }); });
        const byComp = new Map(); pts.forEach((q, k) => { if (!byComp.has(q.comp)) byComp.set(q.comp, []); byComp.get(q.comp).push(k); });
        if ([...byComp.values()].some(l => l.length % 2)) continue;
        let combos = [[]];
        for (const l of byComp.values()) { if (l.length > 10) { combos = []; break; } const ms = matchings(l); combos = combos.flatMap(c => ms.map(m => c.concat(m))); if (combos.length > 2000) combos = combos.slice(0, 2000); }
        for (const pairs of combos) {
          if (++evals > 20000) break;
          const reds = pairs.map(([i, j]) => [pts[i].p, pts[j].p]);
          if (pathsOK(typed, reds)) good.push({ typed, reds, len: reds.reduce((s, [a, b]) => s + segLen(a, b), 0) });
        }
      }
      if (!good.length) { results.push({ msg: "The cuts can't be joined into strips from edge to edge here. Try moving the shape so it covers a crossing of two strip edges, or change the number of strips." }); continue; }
      good.sort((a, b) => a.len - b.len);
      const zero = new Int16Array(M * M), K = kit(M, zero);
      for (const cand of good) {
        const cut = [...lines0, ...cand.typed].map(l => ({ t: l.t, pts: l.pts, kind: l.kind || "outline", len: plen(l.pts), chain: l.ci }));
        const blk = new Uint8Array(M * M);
        for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (x < 2 || y < 2 || x >= M - 2 || y >= M - 2) blk[y * M + x] = 1;
        for (const l of cut) K.stamp(blk, l.pts, D, false);
        const near = (p) => { const out = []; for (let y = Math.max(0, Math.floor((p[1] - 5 * px) * M)); y <= Math.min(M - 1, Math.ceil((p[1] + 5 * px) * M)); y++) for (let x = Math.max(0, Math.floor((p[0] - 5 * px) * M)); x <= Math.min(M - 1, Math.ceil((p[0] + 5 * px) * M)); x++) if (Math.hypot((x + .5) * px - p[0], (y + .5) * px - p[1]) < 4 * px) out.push(y * M + x); return out; };
        const reds = []; let ok = true;
        for (const [a, b] of cand.reds.slice().sort((u, w) => segLen(u[0], u[1]) - segLen(w[0], w[1]))) {
          const tgt = new Set(near(b)), path = K.route(blk, 0, near(a), k => tgt.has(k));
          if (!path) { ok = false; break; }
          const pts = [a, ...K.pull(blk, 0, path.map(K.cell)), b];
          reds.push({ t: "r", pts, kind: "red", len: plen(pts) }); K.stamp(blk, pts.slice(1, -1), D, false);
        }
        if (!ok) continue;
        const lines = [...cut, ...reds], outline = lines.filter(l => l.kind === "outline");
        const chk = checkLines(lines, outline, []);
        if (!chk.rules.every(r => r.ok)) continue;
        const unseen = pieces.filter(q => !q.float && (q.par ^ phase) === v).reduce((t, q) => t + plen(q.pts), 0);   // outline that blends into a square of its own colour
        results.push({ ok: true, lines, outline, chk, phase, hidden, cost: hidden * 100 + unseen * 20 + reds.length * 0.3 + cand.len });
        break;
      }
      if (!results.some(r => r.ok && r.phase === phase)) results.push({ msg: "There's no room for the red lines the picture needs. Give the shape more space, or change the number of strips." });
    }
    const best = results.filter(r => r.ok).sort((a, b) => a.cost - b.cost)[0];
    if (!best) return fail(results[0].msg);
    const { rules, warn, sb, sg, closest } = best.chk;
    const field = new Float32Array(M * M);
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const k = y * M + x; field[k] = S[k] ? v : ((cellIdx((x + .5) * px, XS) + cellIdx((y + .5) * px, YS) + best.phase) & 1); }
    if (best.hidden) warn.push(`${best.hidden} shape(s) sit inside a woven square of their own colour, so they don't show. Move them onto an edge between two squares.`);
    if (isFinite(closest) && closest * sizeMm < 4) warn.push(`Two cuts in the same sheet come within ${(closest * sizeMm).toFixed(1)} mm of each other: a strip that narrow is hard to braid.`);
    const shortest = best.outline.length ? Math.min(...best.outline.map(p => p.len)) : 0;
    if (best.outline.length && shortest * sizeMm < 5) warn.push(`The shortest cut is ${(shortest * sizeMm).toFixed(1)} mm: fiddly.`);
    const reds = best.lines.filter(l => l.t === "r").length;
    return { ok: true, rules, warn, pieces: best.lines, arcs: best.outline, conns: [], chains, field, n, xs: XS, ys: YS,
      stats: { cutsL: sb.n, cutsR: sg.n, stripsL: sb.n + 1, stripsR: sg.n + 1, lenL: plen0(best.lines, "b"), lenR: plen0(best.lines, "g"), shortest, closest, through: 0, reds, hidden: best.hidden }, shapes: shapes() };
  }

  // ---------- General solver: any two-colour picture -> cuts ----------
  // Input: the colours you want to see (D, one value per pixel: 1 = right sheet outermost). Every colour
  // change is a cut. Where four squares meet in a checkerboard (a crossing), one sheet's line runs
  // straight through and the other sheet's line crosses it. Each stretch of colour change between
  // crossings and edges is cut in one sheet; where it must change sheet halfway, a red line (cut in both,
  // no colour change) starts there and runs to another such point through one of the areas next to it.
  // The solver picks which stretches change sheet (parity constraints from the crossings and the edges),
  // pairs up the red line ends, keeps choices where every cut in each sheet runs edge to opposite edge
  // (rules 5-6, union-find), routes the red lines by breadth-first search, and checks rules 1-6.
  function traceGraph(V, M) {
    const P = (x) => (x + 0.5) / M, pt = new Map(), adj = new Map(), saddles = new Map();
    const node = (id, p) => { if (!pt.has(id)) { pt.set(id, p); adj.set(id, []); } return id; };
    const val = (x, y) => V[y * M + x];
    const cross = (kind, x, y) => {
      if (kind === "h") { const a = val(x, y), b = val(x + 1, y), t = (0.5 - a) / (b - a); return node(`h${x},${y}`, [P(x + t), P(y)]); }
      const a = val(x, y), b = val(x, y + 1), t = (0.5 - a) / (b - a); return node(`v${x},${y}`, [P(x), P(y + t)]);
    };
    const link = (a, b) => { adj.get(a).push(b); adj.get(b).push(a); };
    for (let y = 0; y + 1 < M; y++) for (let x = 0; x + 1 < M; x++) {
      const a = val(x, y) > 0.5, b = val(x + 1, y) > 0.5, c = val(x + 1, y + 1) > 0.5, d = val(x, y + 1) > 0.5;
      const code = (a ? 8 : 0) | (b ? 4 : 0) | (c ? 2 : 0) | (d ? 1 : 0);
      if (code === 0 || code === 15) continue;
      const T = () => cross("h", x, y), R = () => cross("v", x + 1, y), B = () => cross("h", x, y + 1), L = () => cross("v", x, y);
      switch (code) {
        case 1: case 14: link(L(), B()); break;
        case 2: case 13: link(B(), R()); break;
        case 3: case 12: link(L(), R()); break;
        case 4: case 11: link(T(), R()); break;
        case 6: case 9: link(T(), B()); break;
        case 7: case 8: link(L(), T()); break;
        case 5: case 10: { const s = node(`s${x},${y}`, [(x + 1) / M, (y + 1) / M]); const o = [T(), R(), B(), L()]; o.forEach(q => link(s, q)); saddles.set(s, o); break; }
      }
    }
    // walk the graph into pieces between crossings (saddles) and the border
    const used = new Set(), ek = (a, b) => a < b ? a + "|" + b : b + "|" + a, pieces = [];
    const stop = (id) => saddles.has(id) || adj.get(id).length !== 2;
    const walk = (start, first) => {
      const ids = [start, first]; used.add(ek(start, first)); let prev = start, cur = first;
      while (!stop(cur)) { const nx = adj.get(cur).find(n => n !== prev && !used.has(ek(cur, n))); if (!nx) break; used.add(ek(cur, nx)); ids.push(nx); prev = cur; cur = nx; }
      return ids;
    };
    for (const [id, nb] of adj) if (stop(id)) for (const n of nb) if (!used.has(ek(id, n))) pieces.push({ ids: walk(id, n), loop: false });
    for (const [id, nb] of adj) for (const n of nb) if (!used.has(ek(id, n))) { const ids = walk(id, n); pieces.push({ ids: ids[ids.length - 1] === id ? ids.slice(0, -1) : ids, loop: true }); }
    const lo = 0.5 / M + 1e-6, hi = 1 - 0.5 / M - 1e-6;
    return pieces.map(pc => {
      const pts = pc.ids.map(i => pt.get(i).slice());
      const ends = pc.loop ? null : [pc.ids[0], pc.ids[pc.ids.length - 1]].map((id, j) => {
        if (saddles.has(id)) { const o = saddles.get(id), nb = pc.ids[j ? pc.ids.length - 2 : 1]; return { kind: "s", id, k: o.indexOf(nb) }; }
        const p = pts[j ? pts.length - 1 : 0];
        if (p[0] <= lo) p[0] = 0; else if (p[0] >= hi) p[0] = 1; else if (p[1] <= lo) p[1] = 0; else if (p[1] >= hi) p[1] = 1;
        const e = edgeOf(p); return { kind: "e", et: e === "top" || e === "bottom" ? 0 : 1, edge: e };
      });
      return { pts: simplify(pts, 0.35 / M, pc.loop), loop: pc.loop, ends };
    }).filter(p => p.pts.length >= 2 && (!p.loop || p.pts.length >= 3));
  }

  function solveDesign(D, M, opt = {}) {
    const sizeMm = (opt.sizeCm || 10) * 10, px = 1 / M, DD = 1.5 * px;
    const pieces = traceGraph(D, M);
    // areas of one colour (4-connected): red lines run inside one of them
    const face = new Int32Array(M * M).fill(-1); let nf = 0;
    for (let k = 0; k < M * M; k++) if (face[k] < 0) { const c = D[k] > 0.5, st = [k]; face[k] = nf; while (st.length) { const q = st.pop(), x = q % M, y = (q - x) / M; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const xx = x + dx, yy = y + dy, j = yy * M + xx; if (xx >= 0 && yy >= 0 && xx < M && yy < M && face[j] < 0 && (D[j] > 0.5) === c) { face[j] = nf; st.push(j); } } } nf++; }
    const faceAt = (p) => face[Math.min(M - 1, Math.max(0, Math.floor(p[1] * M))) * M + Math.min(M - 1, Math.max(0, Math.floor(p[0] * M)))];
    const gridAt = (p) => (opt.xs || []).some(x => Math.abs(p[0] - x) < 0.7 * px) || (opt.ys || []).some(y => Math.abs(p[1] - y) < 0.7 * px);
    const geo = pieces.map(pc => {
      const P = pc.pts, n = pc.loop ? P.length : P.length - 1, cum = [0];
      for (let k = 0; k < n; k++) cum.push(cum[k] + segLen(P[k], P[(k + 1) % P.length]));
      const L = cum[n];
      const at = (s) => { let k = 0; while (k < n - 1 && cum[k + 1] < s) k++; const a = P[k], b = P[(k + 1) % P.length], t = (s - cum[k]) / ((cum[k + 1] - cum[k]) || 1e-12); return { p: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], d: [b[0] - a[0], b[1] - a[1]] }; };
      // the two areas on either side, and which stretches are not strip edges (red lines may start there)
      const sides = new Set(), free = [];
      for (let k = 0; k < n; k++) {
        const a = P[k], b = P[(k + 1) % P.length], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], l = segLen(a, b) || 1, nn = [-(b[1] - a[1]) / l * 1.3 * px, (b[0] - a[0]) / l * 1.3 * px];
        if (l > 0.8 * px) { sides.add(faceAt([m[0] + nn[0], m[1] + nn[1]])); sides.add(faceAt([m[0] - nn[0], m[1] - nn[1]])); }
        free.push(!(gridAt(a) && gridAt(b) && gridAt(m)));
      }
      const freeLen = cum.reduce((s, c, k) => k < n && free[k] ? s + (cum[k + 1] - c) : s, 0);
      // how many times this stretch naturally changes sheet: where it leaves a strip edge, runs along the
      // picture and joins a strip edge of the other sheet (1), or turns back along the same kind of edge (2)
      let nat = 0;
      if (!pc.loop && freeLen > 0) {
        const runs = []; for (let k = 0; k < n; k++) if (!free[k] && segLen(P[k], P[k + 1]) > 1e-9) { const d = [P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]]; runs.push(d); }
        if (runs.length >= 2) { const a = runs[0], b = runs[runs.length - 1], va = Math.abs(a[1]) > Math.abs(a[0]), vb = Math.abs(b[1]) > Math.abs(b[0]);
          nat = va !== vb ? 1 : (a[0] * b[0] + a[1] * b[1] < 0 ? 2 : 0); }
        // edge to edge with no strip edges to go by: a corner needs one change, a U back to the same edge two
        else if (pc.ends && pc.ends[0].kind === "e" && pc.ends[1].kind === "e") nat = pc.ends[0].et !== pc.ends[1].et ? 1 : pc.ends[0].edge === pc.ends[1].edge ? 2 : 0;
      }
      let inside = null;
      if (pc.loop) { const { p, d } = at(L / 2), l = Math.hypot(d[0], d[1]) || 1, q = [p[0] - d[1] / l * 1.3 * px, p[1] + d[0] / l * 1.3 * px]; const fin = inPoly(q, P) ? faceAt(q) : faceAt([p[0] + d[1] / l * 1.3 * px, p[1] - d[0] / l * 1.3 * px]); inside = fin; }
      return { ...pc, cum, L, n, at, sides: [...sides].filter(f => f >= 0), free, freeLen, inside, nat };
    });
    // loops that have other loops inside need four red line ends (in, out, and two to thread what's inside)
    geo.forEach((g, i) => { if (g.loop) g.kids = geo.some((h, j) => j !== i && h.loop && inPoly(h.pts[0], g.pts)) || geo.some((h, j) => j !== i && !h.loop && h.sides.includes(g.inside)); });
    const loops = geo.map((g, i) => g.loop ? i : -1).filter(i => i >= 0);
    const cands = geo.map((g, i) => !g.loop && g.freeLen > 6 * px ? i : -1).filter(i => i >= 0);
    // parity: each crossing has a bit (which of its two lines is the left sheet's); each stretch's end types follow
    const sIdx = new Map(); geo.forEach(g => g.ends && g.ends.forEach(e => { if (e.kind === "s" && !sIdx.has(e.id)) sIdx.set(e.id, sIdx.size + 1); }));
    const nodeOf = (e) => e.kind === "s" ? [sIdx.get(e.id), e.k & 1] : [0, e.et];
    function parity(sw) {
      const par = new Int32Array(sIdx.size + 1).map((_, i) => i), rel = new Uint8Array(sIdx.size + 1);
      const find = (x) => { let r = 0; while (par[x] !== x) { r ^= rel[x]; x = par[x]; } return [x, r]; };
      for (let i = 0; i < geo.length; i++) {
        const g = geo[i]; if (g.loop) continue;
        const [n0, c0] = nodeOf(g.ends[0]), [n1, c1] = nodeOf(g.ends[1]), want = ((sw.get(i) || 0) & 1) ^ c0 ^ c1;
        const [r0, p0] = find(n0), [r1, p1] = find(n1);
        if (r0 === r1) { if ((p0 ^ p1) !== want) return null; continue; }
        if (r0 === 0) { par[r1] = r0; rel[r1] = p0 ^ p1 ^ want; } else { par[r0] = r1; rel[r0] = p0 ^ p1 ^ want; }
      }
      const roots = []; for (let i = 1; i <= sIdx.size; i++) if (find(i)[0] === i) roots.push(i);
      const sols = [];
      for (let m = 0; m < (1 << Math.min(roots.length, 5)); m++) {
        const bit = new Uint8Array(sIdx.size + 1); roots.forEach((r, j) => { bit[r] = (m >> j) & 1; });
        const val = (x) => { const [r, p] = find(x); return (r === 0 ? 0 : bit[r]) ^ p; };
        sols.push((e) => { const [nn, c] = nodeOf(e); return (nn === 0 ? 0 : val(nn)) ^ c; });
      }
      return sols;
    }
    // topology check of rules 5-6 for one choice
    const pathsOK = (segs) => {
      for (const t of [0, 1]) {
        const L = segs.filter(s => s.t === t || s.t === 2);
        const par = new Map(), deg = new Map(), find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
        for (const s of L) for (const k of [s.a, s.b]) { if (!par.has(k)) par.set(k, k); deg.set(k, (deg.get(k) || 0) + 1); if (deg.get(k) > 2) return false; }
        for (const s of L) par.set(find(s.a), find(s.b));
        const ax = t === 0 ? 1 : 0, lo = [], hi = [], cnt = new Map();
        for (const s of L) for (const [k, p] of [[s.a, s.pa], [s.b, s.pb]]) if (p && (p[ax] === 0 || p[ax] === 1)) { (p[ax] === 0 ? lo : hi).push([k, p]); cnt.set(find(k), (cnt.get(find(k)) || 0) + 1); }
        for (const s of L) if ((cnt.get(find(s.a)) || 0) !== 2) return false;
        if (lo.length !== hi.length) return false;
        lo.sort((u, v) => u[1][1 - ax] - v[1][1 - ax]); hi.sort((u, v) => u[1][1 - ax] - v[1][1 - ax]);
        for (let k = 0; k < lo.length; k++) if (find(lo[k][0]) !== find(hi[k][0])) return false;
      }
      return true;
    };
    const partialOK = (segs) => {          // no branching, no closed loops, no path from an edge back to the same edge
      for (const t of [0, 1]) {
        const L = segs.filter(s => s.t === t || s.t === 2);
        const par = new Map(), deg = new Map(), find = (x) => { while (par.get(x) !== x) { par.set(x, par.get(par.get(x))); x = par.get(x); } return x; };
        for (const s of L) for (const k of [s.a, s.b]) { if (!par.has(k)) par.set(k, k); deg.set(k, (deg.get(k) || 0) + 1); if (deg.get(k) > 2) return false; }
        for (const s of L) { const ra = find(s.a), rb = find(s.b); if (ra === rb) return false; par.set(ra, rb); }
        const ax = t === 0 ? 1 : 0, side = new Map(), lo = [], hi = [];
        for (const s of L) for (const [k, p] of [[s.a, s.pa], [s.b, s.pb]]) if (p && (p[ax] === 0 || p[ax] === 1)) { (p[ax] === 0 ? lo : hi).push([k, p[1 - ax]]); const r = find(k), v = side.get(r); if (v === undefined) side.set(r, p[ax]); else if (v === p[ax] || v === 2) return false; else side.set(r, 2); }
        // a finished path must join the k-th end on one edge to the k-th on the opposite edge
        if (lo.length === hi.length) { lo.sort((u, v) => u[1] - v[1]); hi.sort((u, v) => u[1] - v[1]); const rank = new Map(); lo.forEach(([k], i) => rank.set(find(k), i)); for (let i = 0; i < hi.length; i++) { const r = rank.get(find(hi[i][0])); if (r !== undefined && r !== i) return false; } }
      }
      return true;
    };
    const endKey = (i, j) => { const e = geo[i].ends[j]; return e.kind === "s" ? e.id : `e${i}.${j}`; };
    const endPt = (i, j) => geo[i].ends[j].kind === "e" ? geo[i].pts[j ? geo[i].pts.length - 1 : 0] : null;
    const matchings = (pts) => {           // pair red line ends that share an area
      const out = [];
      const rec = (left, acc) => { if (out.length > 400) return; if (!left.length) { out.push(acc); return; } const [a, ...rest] = left; rest.forEach((b, k) => { const f = pts[a].faces.filter(x => pts[b].faces.includes(x)); if (f.length) rec(rest.filter((_, j) => j !== k), acc.concat([[a, b, f]])); }); };
      rec(pts.map((_, i) => i), []); return out;
    };
    const good = []; let evals = 0;
    const subsets = function* (arr, k, start = 0, acc = []) { if (acc.length === k) { yield acc; return; } for (let i = start; i < arr.length; i++) yield* subsets(arr, k, i + 1, acc.concat([arr[i]])); };
    // start from the natural number of sheet changes on every stretch, then try small changes to it
    const natural = new Map(cands.map(i => [i, geo[i].nat]));
    const moves = cands.flatMap(i => [-1, 1].filter(d => geo[i].nat + d >= 0 && geo[i].nat + d <= 2).map(d => [i, d]));
    // a closed shape may also be split in four (blue, green, blue, green), with a red line at each split:
    // the guide's Pac-Man with four corner squares (page 10)
    for (const i of loops) if (!geo[i].kids) moves.push([i, "q"]);
    outer: for (let K = 0; K <= (opt.maxK || 4); K++) {
      for (const sub of subsets(moves, K)) {
        if (evals > (opt.maxEvals || 30000) || good.length >= 6) break outer;
        if (new Set(sub.map(m => m[0])).size < sub.length) continue;
        const sw = new Map(natural), quad = new Set(); for (const [i, d] of sub) if (d === "q") quad.add(i); else sw.set(i, sw.get(i) + d);
        for (const [i, c] of [...sw]) if (!c) sw.delete(i);
        const sols = parity(sw); if (!sols) continue;
        for (const type of sols) {
          // red line ends: one or two on each stretch that changes sheet, two or four on each loop
          const pts = [];
          for (const [i, c] of sw) for (let sl = 0; sl < c; sl++) pts.push({ i, slot: sl, faces: geo[i].sides, p: geo[i].at(geo[i].L * (sl + 1) / (c + 1)).p });
          for (const i of loops) { const g = geo[i], outF = g.sides.filter(f => f !== g.inside), P = (sl, n) => g.at(g.L * sl / n).p; if (g.kids) { for (const sl of [0, 2]) pts.push({ i, slot: sl, faces: outF, p: P(sl, 4) }); for (const sl of [1, 3]) pts.push({ i, slot: sl, faces: [g.inside], p: P(sl, 4) }); } else if (quad.has(i)) { for (const sl of [0, 1, 2, 3]) pts.push({ i, slot: sl, faces: outF, p: P(sl, 4) }); } else for (const sl of [0, 1]) pts.push({ i, slot: sl, faces: outF, p: P(sl, 2) }); }
          if (pts.length % 2 || pts.length > 20) continue;
          for (const X of [0, 1]) {
            const segs = [], wk = (q) => `w${q.i}.${q.slot}`;
            geo.forEach((g, i) => {
              if (g.loop) return;
              const t0 = type(g.ends[0]), t1 = type(g.ends[1]), a = endKey(i, 0), b = endKey(i, 1), pa = endPt(i, 0), pb = endPt(i, 1), c = sw.get(i) || 0;
              if (c === 1) { segs.push({ t: t0, a, b: `w${i}.0`, pa }); segs.push({ t: t1, a: `w${i}.0`, b, pb }); }
              else if (c === 2) { segs.push({ t: t0, a, b: `w${i}.0`, pa }); segs.push({ t: 1 - t0, a: `w${i}.0`, b: `w${i}.1` }); segs.push({ t: t1, a: `w${i}.1`, b, pb }); }
              else segs.push({ t: t0, a, b, pa, pb });
            });
            for (const i of loops) { const g = geo[i]; if (g.kids || quad.has(i)) [0, 1, 2, 3].forEach(sl => segs.push({ t: (sl % 2) ^ X, a: `w${i}.${sl}`, b: `w${i}.${(sl + 1) % 4}` })); else { segs.push({ t: 0, a: `w${i}.0`, b: `w${i}.1` }); segs.push({ t: 1, a: `w${i}.0`, b: `w${i}.1` }); } }
            // pair the red line ends depth first, nearest partner first, dropping any partial pairing that
            // already closes a loop, branches, or joins two ends on the same edge of a sheet
            const found = (() => {
              const used = new Array(pts.length).fill(false), acc = [];
              const rec = () => {
                if (++evals > (opt.maxEvals || 30000)) return null;
                const a = used.indexOf(false);
                if (a < 0) { const all = segs.concat(acc.map(([x, y]) => ({ t: 2, a: wk(pts[x]), b: wk(pts[y]) }))); return pathsOK(all) ? acc.slice() : null; }
                used[a] = true;
                const opts = []; for (let b = a + 1; b < pts.length; b++) if (!used[b]) { const f = pts[a].faces.filter(x => pts[b].faces.includes(x)); if (f.length) opts.push([b, f, segLen(pts[a].p, pts[b].p)]); }
                opts.sort((u, v) => u[2] - v[2]);
                for (const [b, f] of opts) {
                  used[b] = true; acc.push([a, b, f]);
                  if (partialOK(segs.concat(acc.map(([x, y]) => ({ t: 2, a: wk(pts[x]), b: wk(pts[y]) }))))) { const r = rec(); if (r) return r; }
                  acc.pop(); used[b] = false;
                  if (evals > (opt.maxEvals || 30000)) break;
                }
                used[a] = false; return null;
              };
              return rec();
            })();
            if (found) good.push({ sw, type, X, pts, m: found, quad });
            if (!loops.some(i => geo[i].kids || quad.has(i))) break;
          }
          if (good.length >= 6) break;
        }
      }
    }
    if (opt.debug) opt.debug({ geo, good, evals, cands, loops });
    if (!good.length) return null;
    // geometry: place the red line ends and route the red lines
    const K = kit(M, face);
    const base = new Uint8Array(M * M);
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) if (x < 2 || y < 2 || x >= M - 2 || y >= M - 2) base[y * M + x] = 1;
    for (const g of geo) K.stamp(base, g.pts, DD, g.loop);
    const nearCache = new Map(), near = (i) => { if (!nearCache.has(i)) { const m = new Uint8Array(M * M); K.stamp(m, geo[i].pts, 3.2 * px, geo[i].loop); nearCache.set(i, m); } return nearCache.get(i); };
    const project = (i, p) => { const g = geo[i]; let best = [Infinity]; for (let k = 0; k < g.n; k++) { const a = g.pts[k], b = g.pts[(k + 1) % g.pts.length], [d, t] = K.ptSeg(p, a, b); if (d < best[0]) best = [d, k, t]; } const [, k, t] = best, a = g.pts[k], b = g.pts[(k + 1) % g.pts.length]; return { p: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], s: g.cum[k] + t * (g.cum[k + 1] - g.cum[k]), k }; };
    const cyc = (i, a, b) => { const L = geo[i].L; return ((b - a) % L + L) % L; };
    for (const cand of good) {
      const blk = base.slice(), placed = new Map(), reds = []; let ok = true;
      const key = (q) => `${q.i}.${q.slot}`;
      const allowed = (q, s) => {            // may this red line end sit at position s of its stretch?
        const g = geo[q.i], m = Math.max(5 * px, 0.08 * g.L);
        if (!g.loop) {
          if (s < m || s > g.L - m) return false; const k = project(q.i, g.at(s).p).k; if (!g.free[k]) return false;
          const o = placed.get(`${q.i}.${1 - q.slot}`);
          return !o || (q.slot === 0 ? s < o.s - m : s > o.s + m) || (cand.sw.get(q.i) || 0) < 2;
        }
        const P = (sl) => placed.get(`${q.i}.${sl}`);
        if (cand.quad.has(q.i)) {           // four splits, in order around the shape, well apart
          const pl = [0, 1, 2, 3].filter(sl => sl !== q.slot && P(sl)).map(sl => [sl, P(sl).s]).concat([[q.slot, s]]).sort((u, v) => u[0] - v[0]);
          let prev = 0; for (let k = 1; k < pl.length; k++) { const d = cyc(q.i, pl[0][1], pl[k][1]); if (d - prev < 0.1 * g.L) return false; prev = d; }
          return pl.length < 2 || g.L - prev > 0.1 * g.L;
        }
        if (g.kids) {
          if (q.slot === 0) return true;
          if (q.slot === 2) return P(0) ? cyc(q.i, P(0).s, s) > 0.25 * g.L && cyc(q.i, s, P(0).s) > 0.25 * g.L : true;
          const a = P(0), c = P(2); if (!a || !c) return false;
          const [from, to] = q.slot === 1 ? [a.s, c.s] : [c.s, a.s], span = cyc(q.i, from, to), d = cyc(q.i, from, s);
          return d > 0.15 * span && d < 0.85 * span;
        }
        const o = P(1 - q.slot); return !o || (cyc(q.i, o.s, s) > 0.2 * g.L && cyc(q.i, s, o.s) > 0.2 * g.L);
      };
      const cellsFor = (q, F) => { const nr = near(q.i), out = []; for (let k = 0; k < M * M; k++) if (nr[k] && face[k] === F && !blk[k]) { const pr = project(q.i, K.cell(k)); if (allowed(q, pr.s)) out.push(k); } return out; };
      const ready = (q) => { const g = geo[q.i]; if (!g.loop || !g.kids) return true; if (q.slot === 1 || q.slot === 3) return placed.has(`${q.i}.0`) && placed.has(`${q.i}.2`); return true; };
      let todo = cand.m.slice();
      while (todo.length && ok) {
        const idx = todo.findIndex(([a, b]) => ready(cand.pts[a]) && ready(cand.pts[b]) && !(cand.pts[a].i === cand.pts[b].i));
        const pick = idx >= 0 ? idx : todo.findIndex(([a, b]) => ready(cand.pts[a]) && ready(cand.pts[b]));
        if (pick < 0) { ok = false; break; }
        const [a, b, fs] = todo.splice(pick, 1)[0], qa = cand.pts[a], qb = cand.pts[b];
        let done = false;
        for (const F of fs) {
          const src = cellsFor(qa, F); if (!src.length) continue;
          const tgt = new Set(cellsFor(qb, F)); if (!tgt.size) continue;
          const path = K.route(blk, F, src, k => tgt.has(k)); if (!path) continue;
          const ea = project(qa.i, K.cell(path[0])), eb = project(qb.i, K.cell(path[path.length - 1]));
          if (qa.i === qb.i && !allowed(qb, eb.s)) continue;
          placed.set(key(qa), ea); placed.set(key(qb), eb);
          const pts = [ea.p, ...K.pull(blk, F, path.map(K.cell)), eb.p];
          reds.push({ t: "r", pts, kind: "red", len: plen(pts) }); K.stamp(blk, pts.slice(1, -1), DD, false); done = true; break;
        }
        if (!done) ok = false;
      }
      if (!ok) continue;
      // cut every stretch at its red line ends and give the parts to the sheets
      const T = ["b", "g"], lines = [], outline = [];
      const sub = (i, s0, s1) => { const g = geo[i], e = g.loop ? cyc(i, s0, s1) : s1 - s0, mid = []; for (let k = 0; k < g.pts.length; k++) { const d = g.loop ? cyc(i, s0, g.cum[k]) : g.cum[k] - s0; if (d > 1e-12 && d < e - 1e-12) mid.push([d, g.pts[k]]); } return [g.at(s0).p, ...mid.sort((u, v) => u[0] - v[0]).map(u => u[1]), g.at(g.loop ? s1 : s1).p]; };
      geo.forEach((g, i) => {
        if (g.loop) {
          const four = g.kids || cand.quad.has(i), slots = four ? [0, 1, 2, 3] : [0, 1], W = slots.map(s => placed.get(`${i}.${s}`));
          W.forEach((w, k) => { const w2 = W[(k + 1) % W.length], q = sub(i, w.s, w2.s); q[0] = w.p; q[q.length - 1] = w2.p; outline.push({ t: T[four ? (k % 2) ^ cand.X : k % 2], pts: q, kind: "outline", len: plen(q) }); });
          return;
        }
        const t0 = cand.type(g.ends[0]), t1 = cand.type(g.ends[1]);
        const c = cand.sw.get(i) || 0;
        if (c) {
          const W = c === 1 ? [placed.get(`${i}.0`)] : [placed.get(`${i}.0`), placed.get(`${i}.1`)], cuts = [{ s: 0, p: g.pts[0] }, ...W, { s: g.L, p: g.pts[g.pts.length - 1] }];
          const tt = c === 1 ? [t0, t1] : [t0, 1 - t0, t1];
          for (let k = 0; k + 1 < cuts.length; k++) { const q = sub(i, cuts[k].s, cuts[k + 1].s); q[0] = cuts[k].p; q[q.length - 1] = cuts[k + 1].p; outline.push({ t: T[tt[k]], pts: q, kind: "outline", len: plen(q) }); }
        }
        else outline.push({ t: T[t0], pts: g.pts, kind: "outline", len: g.L });
      });
      lines.push(...outline, ...reds);
      const chk = checkLines(lines, outline, []);
      if (!chk.rules.every(r => r.ok)) continue;
      const { rules, warn, sb, sg, closest } = chk;
      if (isFinite(closest) && closest * sizeMm < 4) warn.push(`Two cuts in the same sheet come within ${(closest * sizeMm).toFixed(1)} mm of each other: a strip that narrow is hard to braid.`);
      const shortest = outline.length ? Math.min(...outline.map(p => p.len)) : 0;
      if (outline.length && shortest * sizeMm < 5) warn.push(`The shortest cut is ${(shortest * sizeMm).toFixed(1)} mm: fiddly.`);
      return { ok: true, rules, warn, pieces: lines, arcs: outline, conns: [], chains: [], field: D,
        stats: { cutsL: sb.n, cutsR: sg.n, stripsL: sb.n + 1, stripsR: sg.n + 1, lenL: plen0(lines, "b"), lenR: plen0(lines, "g"), shortest, closest, through: 0, reds: reds.length } };
    }
    return null;
  }

  // The picture you see: your drawing (any colours) on top of a woven or plain background.
  function compose(F, A, M, bg) {
    const B = blur(F, M, 1), BA = blur(A, M, 1), D = new Float32Array(M * M);
    for (let k = 0; k < M * M; k++) { const x = k % M, y = (k - x) / M, b = bg((x + .5) / M, (y + .5) / M), m = BA[k]; D[k] = m > 0.02 ? m * (B[k] / Math.max(BA[k], 1e-6)) + (1 - m) * b : b; }
    return D;
  }
  const checker = (XS, YS, phase) => (x, y) => (XS.reduce((c, v) => c + (x >= v), 0) + YS.reduce((c, v) => c + (y >= v), 0) + phase) & 1;
  function shapesOf(A, M) {
    const comp = new Int32Array(M * M).fill(-1), out = [];
    for (let k = 0; k < M * M; k++) if (A[k] > 0.5 && comp[k] < 0) { const st = [k], o = { area: 0, sx: 0, sy: 0, box: [1, 1, 0, 0] }; comp[k] = out.length; while (st.length) { const q = st.pop(), x = q % M, y = (q - x) / M, u = (x + .5) / M, v = (y + .5) / M; o.area++; o.sx += u; o.sy += v; o.box = [Math.min(o.box[0], u), Math.min(o.box[1], v), Math.max(o.box[2], u), Math.max(o.box[3], v)]; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const xx = x + dx, yy = y + dy, j = yy * M + xx; if (xx >= 0 && yy >= 0 && xx < M && yy < M && A[j] > 0.5 && comp[j] < 0) { comp[j] = out.length; st.push(j); } } } out.push({ area: o.area, c: [o.sx / o.area, o.sy / o.area], box: o.box }); }
    return out;
  }
  const failRes = (msg, D) => ({ ok: false, rules: [{ id: "solve", ok: false, bad: [], title: "The cuts join up into strips", detail: msg }], warn: [], pieces: [], arcs: [], conns: [], chains: [], field: D, stats: { cutsL: 0, cutsR: 0, stripsL: 0, stripsR: 0, lenL: 0, lenR: 0, shortest: 0, closest: Infinity, through: 0, reds: 0 } });
  // Woven background: a classic n x n heart, your drawing on top exactly as drawn.
  function analyseWoven2(F, M, opt = {}) {
    const A = opt.mask || F.map(v => v > 0.5 ? 1 : 0), n = opt.n || 4;
    const uni = Array.from({ length: n - 1 }, (_, i) => (i + 1) / n), shapes = shapesOf(A, M);
    const layouts = [[uni, uni, false]];
    const lx = shapes.length ? layoutAxis(shapes, 0, n) : null, ly = shapes.length ? layoutAxis(shapes, 1, n) : null;
    if (lx && ly) layouts.push([lx.map(v => Math.round(v * M) / M), ly.map(v => Math.round(v * M) / M), true]);
    let firstD = null;
    for (const [XS, YS, wide] of layouts) {
      const tries = [0, 1].map(ph => { const D = compose(F, A, M, checker(XS, YS, ph)); return { D, ph, vis: visible(D, A, M) }; }).sort((a, b) => b.vis - a.vis);
      for (const { D } of tries) {
        firstD = firstD || D;
        const r = solveDesign(D, M, { ...opt, xs: XS, ys: YS });
        if (r) { if (wide) r.warn.unshift("Some strips are wider than others to make room for your picture, as the guide suggests."); r.xs = XS; r.ys = YS; return r; }
      }
    }
    // a drawing in one colour: fall back to the outline-based woven solver, which searches differently
    let c1 = 0, c0 = 0; for (let k = 0; k < M * M; k++) if (A[k] > 0.5) { if (F[k] > 0.5) c1++; else c0++; }
    if (c0 < 0.02 * (c0 + c1) && c1) { const r = analyseWoven(A.map(v => v > 0.5 ? 1 : 0), M, opt); if (r.ok) return r; }
    return failRes("Couldn't join the cuts into strips from edge to edge. Try moving shapes onto a crossing of two strip edges, giving them more room, or changing the number of strips.", firstD);
  }
  function visible(D, A, M) {      // how much of the drawing's outline shows against the background
    let v = 0; for (let y = 0; y < M; y++) for (let x = 0; x + 1 < M; x++) { const k = y * M + x; if ((A[k] > 0.5) !== (A[k + 1] > 0.5) && (D[k] > 0.5) !== (D[k + 1] > 0.5)) v++; } return v;
  }
  // Plain background: your drawing as drawn; if nothing reaches the edge, two small corner squares
  // are added and the shapes are threaded between them with red lines (the guide's Pac-Man, page 10).
  // A drawing made of boxes that line up into straight strips can also be braided as a weave in which
  // some strips go over (or under) two in a row: one straight cut per line, and each crossing's
  // over/under taken from the colour of its box. Returns the strip design, or null.
  function gridWeave(D, M) {
    const lines = (vert) => {
      const cnt = new Float32Array(M - 1);
      for (let a = 0; a + 1 < M; a++) for (let b = 0; b < M; b++) { const p = vert ? b * M + a : a * M + b, q = vert ? b * M + a + 1 : (a + 1) * M + b; if ((D[p] > 0.5) !== (D[q] > 0.5)) cnt[a]++; }
      const out = []; let k = 0;
      while (k < M - 1) { if (!cnt[k]) { k++; continue; } let s = 0, w = 0, j = k; while (j < M - 1 && cnt[j]) { s += cnt[j] * (j + 1); w += cnt[j]; j++; } if (j - k > 4) return null; out.push(s / w / M); k = j; }
      return out;
    };
    const xs = lines(true), ys = lines(false);
    if (!xs || !ys || !xs.length || xs.length > 9 || ys.length > 9) return null;
    const X = [0, ...xs, 1], Y = [0, ...ys, 1];
    for (let k = 1; k < X.length; k++) if (X[k] - X[k - 1] < 0.06) return null;
    for (let k = 1; k < Y.length; k++) if (Y[k] - Y[k - 1] < 0.06) return null;
    const col = [];
    for (let i = 0; i + 1 < X.length; i++) { col.push([]); for (let j = 0; j + 1 < Y.length; j++) {
      let one = 0, all = 0;
      for (let y = Math.ceil(Y[j] * M) + 1; y < Math.floor(Y[j + 1] * M) - 1; y++) for (let x = Math.ceil(X[i] * M) + 1; x < Math.floor(X[i + 1] * M) - 1; x++) { all++; if (D[y * M + x] > 0.5) one++; }
      if (!all || (one > 0.03 * all && one < 0.97 * all)) return null;
      col[i].push(one > all / 2 ? 1 : 0);
    } }
    const cut = (p) => ({ a: p, b: p, shape: "straight", amp: 0, n: 2, dir: 1 });
    return { symmetric: false, blue: xs.map(cut), green: ys.map(cut), flips: col.map((r, i) => r.map((c, j) => ((i + j + 1) & 1) ^ c)) };
  }
  function edgeCounts(D, M) {     // colour changes along the top, bottom, left and right edges
    const c = [0, 0, 0, 0], v = (x, y) => D[y * M + x] > 0.5;
    for (let k = 0; k + 1 < M; k++) { if (v(k, 0) !== v(k + 1, 0)) c[0]++; if (v(k, M - 1) !== v(k + 1, M - 1)) c[1]++; if (v(0, k) !== v(0, k + 1)) c[2]++; if (v(M - 1, k) !== v(M - 1, k + 1)) c[3]++; }
    return c;
  }
  function analysePlain(F, M, opt = {}) {
    const A = opt.mask || F.map(v => v > 0.5 ? 1 : 0);
    const D0 = compose(F, A, M, () => 0);
    const d = Math.round((opt.cap || 0.07) * M) / M;
    let r;
    // a small square in every corner, the drawing threaded to them with red lines (the guide's Pac-Man, page 10)
    if (opt.corners === 4) {
      const D4 = compose(F, A, M, (x, y) => (Math.min(x, 1 - x) < d && Math.min(y, 1 - y) < d) ? 1 : 0);
      r = solveDesign(D4, M, { ...opt, maxEvals: 12000 }); if (r) return r;
    }
    r = solveDesign(D0, M, opt); if (r) { if (opt.corners === 4) r.warn.unshift("Four corner squares need a drawing in the middle, without holes, to join them to, so this uses fewer."); return r; }
    // Every cut runs from an edge to the opposite edge, so the top and bottom need as many colour changes
    // as each other, and so do the left and right. Small squares in the corners (the guide's page 10) and
    // small notches along an edge fix the counts; try the fewest that balance them.
    const marks = [[0, 0], [1, 1], [1, 0], [0, 1]].map(([cx, cy]) => ({ cx, cy, w: d, h: d }));
    for (const t of [0.2, 0.35, 0.5, 0.65, 0.8]) marks.push({ cx: t, cy: 0, w: d / 2, h: d }, { cx: t, cy: 1, w: d / 2, h: d }, { cx: 0, cy: t, w: d, h: d / 2 }, { cx: 1, cy: t, w: d, h: d / 2 });
    const bgOf = (set) => (x, y) => set.some(m => Math.abs(x - m.cx) < m.w && Math.abs(y - m.cy) < m.h) ? 1 : 0;
    const tried = []; let evals = 0;
    const balanced = (D) => { const c = edgeCounts(D, M); return c[0] === c[1] && c[2] === c[3]; };
    const sets = [[]]; for (let i = 0; i < marks.length; i++) sets.push([marks[i]]);
    for (let i = 0; i < marks.length; i++) for (let j = i + 1; j < marks.length; j++) sets.push([marks[i], marks[j]]);
    for (let i = 0; i < marks.length; i++) for (let j = i + 1; j < marks.length; j++) for (let k = j + 1; k < marks.length; k++) sets.push([marks[i], marks[j], marks[k]]);
    for (const set of sets) {
      if (!set.length) continue;
      const D = compose(F, A, M, bgOf(set)); if (!balanced(D)) continue;
      if (++evals > 8) break;
      r = solveDesign(D, M, { ...opt, maxEvals: 6000 }); if (r) { if (opt.corners === 4) r.warn.unshift("Four corner squares need a drawing in the middle, without holes, to join them to, so this uses fewer."); if (set.some(m => m.w !== m.h)) r.warn.unshift("Small notches were added along the edge: every cut runs from one edge to the opposite one, so opposite edges need the same number of colour changes."); return r; }
    }
    const k = analyseKeep(F, M, opt); if (k.ok) return k;
    return failRes("Couldn't join the cuts into strips from edge to edge. Opposite edges of the heart's square need the same number of colour changes, and shapes need room for red lines between them.", D0);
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

  const API = { blur, trace, simplify, splitChain, analyse, analyseKeep, analyseWoven, analyseWoven2, analysePlain, edgeCounts, gridWeave, solveDesign, traceGraph, compose, checkLines, ringFix, edgeOf, polyDist, flipsAt };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.JulehjerteFree = API;
})(typeof window !== "undefined" ? window : globalThis);
