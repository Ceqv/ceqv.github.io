// Julehjerte strip designer: cuts that run edge to edge, with any width, slant or curve.
// Pure functions, no DOM. Used by index.html and analysis/verify.mjs.
//
// Unit square, x right, y down (same orientation as heart.js): top = left sheet's lobe,
// bottom = left sheet's fold, right = right sheet's lobe, left = right sheet's fold, tip = (0,1).
// A left-sheet cut (blue) is a curve x = f(y) from the top edge to the bottom edge.
// A right-sheet cut (green) is a curve y = g(x) from the left edge to the right edge.
// Each cut: { a, b, shape, amp, n, dir }: a = position where it leaves the lobe edge
// (top for blue, right for green), b = position at the fold edge (bottom / left),
// shape = straight | wave | zigzag | scallops | bulge, amp = size as a share of the square,
// n = number of waves / semicircles, dir = +1 or -1 (which way the curves face).
(function (root) {
  "use strict";
  const SHAPES = ["straight", "wave", "zigzag", "scallops", "bulge"];

  // Offset of a cut from its straight chord at parameter t in [0,1] (t = 0 at the lobe edge).
  function offset(c, t) {
    const n = Math.max(1, c.n | 0), A = c.amp * (c.dir || 1);
    switch (c.shape) {
      case "wave": return A * Math.sin(2 * Math.PI * n * t);
      case "zigzag": { const u = (t * n * 2) % 2; return A * (u < 0.5 ? 2 * u : u < 1.5 ? 2 - 2 * u : 2 * u - 4); }
      case "scallops": {           // n semicircles in a row; amp = 1 gives true semicircles
        const k = Math.min(n - 1, Math.floor(t * n)), u = t * n - k;   // u in [0,1] inside one arc
        return (c.dir || 1) * c.amp * (1 / (2 * n)) * Math.sqrt(Math.max(0, 1 - (2 * u - 1) ** 2));
      }
      case "bulge": {              // one semicircle in the middle, diameter 0.4 of the cut
        const u = (t - 0.3) / 0.4; if (u <= 0 || u >= 1) return 0;
        return (c.dir || 1) * c.amp * 0.2 * Math.sqrt(1 - (2 * u - 1) ** 2);
      }
      default: return 0;
    }
  }
  // Blue: x = fB(y), t runs from the top (y = 0). Green: y = fG(x), t runs from the right (x = 1).
  const fB = (c, y) => c.a + (c.b - c.a) * y + offset(c, y);
  const fG = (c, x) => c.a + (c.b - c.a) * (1 - x) + offset(c, 1 - x);

  // Mirror across the heart's vertical axis: point (x, y) -> (1 - y, 1 - x).
  // A blue cut x = f(y) becomes the green cut y = 1 - f(1 - x): its right end (x = 1) is 1 - f(0).
  const mirrorCut = (c) => ({ ...c, a: 1 - c.a, b: 1 - c.b, dir: -(c.dir || 1) });

  function design(d) {          // normalise: sort, derive green cuts when symmetric
    const B = d.blue.map(c => ({ ...c })).sort((p, q) => (p.a + p.b) - (q.a + q.b));
    const G = (d.symmetric ? B.map(mirrorCut).reverse() : d.green.map(c => ({ ...c }))).sort((p, q) => (p.a + p.b) - (q.a + q.b));
    const nb = B.length + 1, ng = G.length + 1;
    const flips = Array.from({ length: nb }, (_, i) => Array.from({ length: ng }, (_, j) => (d.flips && d.flips[i] && d.flips[i][j]) ? 1 : 0));
    return { blue: B, green: G, flips, symmetric: !!d.symmetric };
  }

  // Which strips a point lies in: i = left-sheet strip (0 = by the left edge), j = right-sheet strip (0 = top).
  function stripAt(D, x, y) {
    let i = 0, j = 0;
    for (const c of D.blue) if (fB(c, y) < x) i++;
    for (const c of D.green) if (fG(c, x) < y) j++;
    return [i, j];
  }
  // 1 = right sheet outermost at that crossing. Plain braiding alternates (checkerboard);
  // a flipped crossing lets a strip go over (or under) two strips in a row.
  const over = (D, i, j) => ((i + j + 1) & 1) ^ D.flips[i][j];
  const colourAt = (D, x, y) => { const [i, j] = stripAt(D, x, y); return over(D, i, j); };

  // ---- checks ----------------------------------------------------------------------
  function check(D, opt = {}) {
    const S = 400, sizeMm = (opt.sizeCm || 10) * 10, minMm = opt.minMm || 4;
    const rules = [];
    const sample = (c, f) => Array.from({ length: S + 1 }, (_, k) => f(c, k / S));
    const sB = D.blue.map(c => sample(c, fB)), sG = D.green.map(c => sample(c, fG));
    // Rules 1 + 2: a cut may only touch the two edges it runs between.
    const out = [];
    sB.forEach((v, k) => { if (Math.min(...v) <= 0.005 || Math.max(...v) >= 0.995) out.push(["b", k]); });
    sG.forEach((v, k) => { if (Math.min(...v) <= 0.005 || Math.max(...v) >= 0.995) out.push(["g", k]); });
    rules.push({ id: "1–2", ok: !out.length, bad: out, title: "Each cut touches only its own sheet's edges",
      detail: out.length ? `${out.length} cut(s) run into a side edge; pull them back inside the heart.` : "Holds: left-sheet cuts run lobe to fold, right-sheet cuts likewise." });
    // Rule 3: cuts in one sheet never touch or cross; also gives the narrowest strip.
    const touch = []; let minW = Infinity, minAt = null;
    const gaps = (arr, t) => {
      const lines = [Array(S + 1).fill(0), ...arr, Array(S + 1).fill(1)];
      for (let k = 0; k + 1 < lines.length; k++) for (let s = 0; s <= S; s++) {
        const w = lines[k + 1][s] - lines[k][s];
        if (w < minW) { minW = w; minAt = [t, k, s / S]; }
        if (k > 0 && k + 1 < lines.length - 1 && w <= 0.004) { touch.push([t, k - 1, k]); break; }
      }
    };
    gaps(sB, "b"); gaps(sG, "g");
    rules.push({ id: "3", ok: !touch.length, bad: touch, title: "No two cuts in the same sheet touch or cross",
      detail: touch.length ? `${touch.length} pair(s) of neighbouring cuts meet; a strip would be cut in two.` : "Holds." });
    rules.push({ id: "4–6", ok: true, bad: [], title: "Every cut runs all the way from lobe to fold, no red lines",
      detail: `Holds by construction: ${D.blue.length + 1} strips in the left sheet, ${D.green.length + 1} in the right.` });
    // Weaving: each crossing has an over/under. The heart holds when no group of strips can lift
    // off as a block: the "over -> under" graph between strips must be strongly connected.
    const nb = D.blue.length + 1, ng = D.green.length + 1, n = nb + ng;
    const adj = Array.from({ length: n }, () => []), radj = Array.from({ length: n }, () => []);
    for (let i = 0; i < nb; i++) for (let j = 0; j < ng; j++) {
      const [u, v] = over(D, i, j) ? [nb + j, i] : [i, nb + j]; adj[u].push(v); radj[v].push(u);
    }
    const reach = (g) => { const seen = new Set([0]), st = [0]; while (st.length) for (const v of g[st.pop()]) if (!seen.has(v)) { seen.add(v); st.push(v); } return seen; };
    const fwd = reach(adj), bwd = reach(radj);
    const stuck = []; for (let k = 0; k < n; k++) if (!fwd.has(k) || !bwd.has(k)) stuck.push(k < nb ? ["L", k] : ["R", k - nb]);
    const flipsUsed = D.flips.flat().some(Boolean);
    const lone = [];
    for (let i = 0; i < nb; i++) { const s = new Set(D.flips[i].map((_, j) => over(D, i, j))); if (s.size < 2) lone.push(["L", i]); }
    for (let j = 0; j < ng; j++) { const s = new Set(D.flips.map((_, i) => over(D, i, j))); if (s.size < 2) lone.push(["R", j]); }
    rules.push({ id: "weave", ok: !stuck.length, bad: stuck, title: "The weave locks: no strip or block of strips can slide out",
      detail: stuck.length ? (lone.length ? `${lone.length} strip(s) lie on the same side at every crossing.` : `A block of ${stuck.length} strips lies on top of the rest and would lift off.`) :
        flipsUsed ? "Holds: every strip goes over and under, and the strips lock together." : "Holds: plain over-under braiding." });
    // Practical warnings (not rules): narrow strips, and Mogensen's taper advice.
    const warn = [];
    const minWmm = minW * sizeMm;
    if (minWmm < minMm) warn.push(`The narrowest strip is ${minWmm.toFixed(1)} mm wide somewhere: hard to braid. Try a bigger heart or fewer cuts.`);
    const tipB = D.blue.length ? fB(D.blue[0], 1) : 1, topB = D.blue.length ? fB(D.blue[0], 0) : 1;
    const tipG = D.green.length ? 1 - fG(D.green[D.green.length - 1], 0) : 1, topG = D.green.length ? 1 - fG(D.green[D.green.length - 1], 1) : 1;
    if (tipB > topB * 1.25 + 0.01 || tipG > topG * 1.25 + 0.01) warn.push("A strip along the bottom edges gets wider towards the tip, which makes the last strip hard to pull through (Mogensen's taper advice).");
    return { ok: rules.every(r => r.ok), rules, warn, minWidthMm: minWmm, minAt, strips: { L: nb, R: ng } };
  }

  // Polyline for drawing a cut in square coordinates.
  function path(c, t, steps = 160) {
    const pts = [];
    for (let k = 0; k <= steps; k++) { const s = k / steps; pts.push(t === "b" ? [fB(c, s), s] : [s, fG(c, s)]); }
    return pts;
  }

  // ---- presets ---------------------------------------------------------------------
  const even = (k, n) => (k + 1) / (n + 1);
  const cuts = (pos, extra = {}) => pos.map(p => ({ a: p, b: p, shape: "straight", amp: 0, n: 2, dir: 1, ...extra }));
  const STRIP_PRESETS = {
    classic: { name: "Classic 4 strips", d: { symmetric: true, blue: cuts([0.25, 0.5, 0.75]) } },
    narrow: { name: "Narrow middle", d: { symmetric: true, blue: cuts([0.3, 0.43, 0.57, 0.7]) } },
    wave: { name: "Wavy", d: { symmetric: true, blue: cuts([0.25, 0.5, 0.75], { shape: "wave", amp: 0.05, n: 1 }) } },
    scallops: { name: "Semicircles", d: { symmetric: true, blue: cuts([0.25, 0.5, 0.75], { shape: "scallops", amp: 1, n: 4 }) } },
    fan: { name: "Slanted fan", d: { symmetric: true, blue: [0, 1, 2, 3].map(k => ({ a: 0.2 + 0.2 * k, b: 0.12 + 0.24 * k, shape: "straight", amp: 0, n: 1, dir: 1 })) } },
    twill: { name: "Over two, under two", d: { symmetric: true, blue: cuts([1, 2, 3, 4, 5].map(k => k / 6)),
      flips: Array.from({ length: 6 }, (_, i) => Array.from({ length: 6 }, (_, j) => ((((i + j) >> 1) & 1) ^ ((i + j + 1) & 1)))) } },
  };

  const API = { SHAPES, offset, fB, fG, mirrorCut, design, stripAt, over, colourAt, check, path, STRIP_PRESETS, even };
  if (typeof module !== "undefined" && module.exports) module.exports = API; else root.JulehjerteStrips = API;
})(typeof window !== "undefined" ? window : globalThis);
