// Re-solves the 300 MILP grid scenarios with the browser heuristic (solver.js) and writes data/solver_check.json.
// Run: node analysis/check_solver.js
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const S = require(path.join(root, "solver.js"));
const data = JSON.parse(fs.readFileSync(path.join(root, "data/dishes.json"), "utf8"));
const grid = JSON.parse(fs.readFileSync(path.join(root, "data/milp_grid.json"), "utf8"));
let exact = 0, max = 0, sum = 0;
for (const g of grid) {
  const r = S.solve(data, { K: g.K, B: g.B, w: g.w, pmin: g.pmin, maxDrinks: g.drinks });
  const gap = r && g.sol ? Math.max(0, (g.sol.festivity - r.festivity) / g.sol.festivity) : 0;
  if (gap < 1e-6) exact++; max = Math.max(max, gap); sum += gap;
}
const out = { scenarios: grid.length, identical: exact, mean_gap_pct: +(100 * sum / grid.length).toFixed(3), worst_gap_pct: +(100 * max).toFixed(2) };
fs.writeFileSync(path.join(root, "data/solver_check.json"), JSON.stringify(out));
console.log(out);
