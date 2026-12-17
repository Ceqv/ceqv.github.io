// Small heuristic integer solver for the julefrokost plate (greedy construction + local search).
// Same model as analysis/build.py (MILP). Portions are integers 0..3 with diminishing festivity.
(function (root) {
  function itemScores(dishes, w) {
    return dishes.map((d) => w[0] * d.tradition + w[1] * Math.min(10, d.protein_g / 2.5) + w[2] * Math.max(0, 10 * (1 - d.price_dkk / 45)));
  }
  function solve(data, P) {
    const D = data.dishes, n = D.length, M = data.mult, MAXP = data.max_portions, sc = itemScores(D, P.w);
    const ix = (id) => D.findIndex((d) => d.id === id), iS = ix("sild"), iK = ix("karrysild"), iR = ix("risalamande"), iC = ix("kirsebaer");
    const EPS = 1e-9;
    const tot = (c) => { let k = 0, p = 0, pr = 0, a = 0, f = 0; for (let i = 0; i < n; i++) { const m = c[i]; if (!m) continue; k += m * D[i].kcal; p += m * D[i].price_dkk; pr += m * D[i].protein_g; a += m * D[i].alcohol; for (let j = 0; j < m; j++) f += sc[i] * M[j]; } return { k, p, pr, a, f }; };
    const okBase = (t) => t.k <= P.K + EPS && t.p <= P.B + EPS && t.a <= P.maxDrinks + EPS;
    const ok = (c, t) => okBase(t) && t.pr >= P.pmin - EPS && c[iS] + c[iK] >= 1 && c[iR] >= 1 && c[iC] <= c[iR];
    const gain = (c, i) => (c[i] < MAXP ? sc[i] * M[c[i]] : -1);
    let best = null;
    const consider = (c) => { const t = tot(c); if (ok(c, t) && (!best || t.f > best.t.f + EPS)) best = { c: c.slice(), t }; };

    for (const herring of [iS, iK]) for (const mode of [0, 1, 2]) {
      const c = new Array(n).fill(0); c[herring] = 1; c[iR] = 1;
      let t = tot(c); if (!okBase(t)) continue;
      const cost = (i) => (mode === 0 ? D[i].kcal / P.K : mode === 1 ? D[i].price_dkk / P.B : D[i].kcal / P.K + D[i].price_dkk / P.B) + 1e-6;
      // protein feasibility first: add best protein per cost until reached
      while (t.pr < P.pmin - EPS) {
        let bi = -1, br = 0;
        for (let i = 0; i < n; i++) { if (c[i] >= MAXP || D[i].protein_g <= 0) continue; c[i]++; const tt = tot(c), cap = c[iC] <= c[iR]; c[i]--; if (!cap || !okBase(tt)) continue; const r = D[i].protein_g / cost(i); if (r > br) { br = r; bi = i; } }
        if (bi < 0) break; c[bi]++; t = tot(c);
      }
      if (t.pr < P.pmin - EPS) continue;
      // greedy fill
      for (;;) {
        let bi = -1, br = 0;
        for (let i = 0; i < n; i++) { const g = gain(c, i); if (g <= 0) continue; c[i]++; const tt = tot(c), cap = c[iC] <= c[iR]; c[i]--; if (!cap || !okBase(tt)) continue; const r = g / cost(i); if (r > br) { br = r; bi = i; } }
        if (bi < 0) break; c[bi]++;
      }
      // local search: swaps and compound moves
      let cur = tot(c).f, improved = true;
      const tryC = (chg) => { const cc = c.slice(); for (const [i, d] of chg) { cc[i] += d; if (cc[i] < 0 || cc[i] > MAXP) return null; } const t2 = tot(cc); return ok(cc, t2) ? { cc, f: t2.f } : null; };
      while (improved) {
        improved = false; let bm = null;
        const upd = (r) => { if (r && r.f > cur + 1e-7 && (!bm || r.f > bm.f)) bm = r; };
        for (let a = 0; a < n; a++) if (c[a] < MAXP) upd(tryC([[a, 1]]));
        for (let i = 0; i < n; i++) if (c[i] > 0) {
          for (let j = 0; j < n; j++) if (j !== i && c[j] < MAXP) {
            upd(tryC([[i, -1], [j, 1]]));
            for (let l = j; l < n; l++) if (l !== i) upd(tryC([[i, -1], [j, 1], [l, 1]]));
          }
          for (let j = i; j < n; j++) if (c[j] > 0 && (j !== i || c[i] > 1)) for (let l = 0; l < n; l++) if (c[l] < MAXP) upd(tryC([[i, -1], [j, -1], [l, 1]]));
        }
        if (bm) { for (let i = 0; i < n; i++) c[i] = bm.cc[i]; cur = bm.f; improved = true; }
      }
      consider(c);
    }
    if (!best) return null;
    return { counts: best.c, kcal: best.t.k, cost: best.t.p, protein: best.t.pr, festivity: best.t.f, scores: sc };
  }
  const api = { solve, itemScores };
  if (typeof module !== "undefined") module.exports = api; else root.JSolver = api;
})(typeof window !== "undefined" ? window : globalThis);
