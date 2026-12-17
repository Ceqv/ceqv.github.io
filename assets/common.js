// Shared helpers for every dashboard. Load after plotly.min.js.
(function () {
  const root = document.documentElement;
  const q = new URLSearchParams(location.search).get("theme");
  const saved = q || localStorage.getItem("theme");
  if (saved) root.setAttribute("data-theme", saved);

  const css = (name) => getComputedStyle(root).getPropertyValue(name).trim();
  const isDark = () => {
    const t = root.getAttribute("data-theme");
    if (t) return t === "dark";
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  };

  // Categorical colors in FIXED order. Use DS.series(i) with a stable index per entity, never by rank.
  const series = (i) => css(`--series-${(i % 8) + 1}`);
  const colors = () => ({
    text: css("--text-primary"), text2: css("--text-secondary"), grid: css("--grid"), surface: css("--surface-1"),
    border: css("--border"), accent: css("--accent"),
    seq: [css("--seq-100"), css("--seq-300"), css("--seq-450"), css("--seq-600"), css("--seq-700")],
    div: [css("--div-neg"), css("--div-mid"), css("--div-pos")],
    good: css("--good"), warning: css("--warning"), serious: css("--serious"), critical: css("--critical"),
  });

  // Base Plotly layout: recessive grid, no dual axes, hover enabled.
  function layout(extra = {}) {
    const c = colors();
    const base = {
      paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
      font: { family: css("--font"), color: c.text, size: 12 },
      margin: { l: 56, r: 20, t: 16, b: 44 },
      xaxis: { gridcolor: c.grid, zerolinecolor: c.border, linecolor: c.border, tickcolor: c.border, automargin: true },
      yaxis: { gridcolor: c.grid, zerolinecolor: c.border, linecolor: c.border, tickcolor: c.border, automargin: true },
      hoverlabel: { bgcolor: c.surface, bordercolor: c.border, font: { color: c.text, family: css("--font") } },
      legend: { orientation: "h", y: 1.12, x: 0, font: { color: c.text2 } },
      hovermode: "closest",
      bargap: 0.2,
    };
    return deepMerge(base, extra);
  }
  const config = { displayModeBar: false, responsive: true };

  function deepMerge(a, b) {
    const out = Array.isArray(a) ? a.slice() : { ...a };
    for (const k in b) {
      if (b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) && a[k] && typeof a[k] === "object") out[k] = deepMerge(a[k], b[k]);
      else out[k] = b[k];
    }
    return out;
  }

  // Register a render function; it's re-run on theme toggle so colors re-resolve.
  const renderers = [];
  function onRender(fn) { renderers.push(fn); fn(); }
  function rerender() { renderers.forEach((fn) => fn()); }

  function toggleTheme() {
    root.setAttribute("data-theme", isDark() ? "light" : "dark");
    localStorage.setItem("theme", root.getAttribute("data-theme"));
    rerender();
  }
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", rerender);

  // Formatting
  const fmt = {
    pct: (x, d = 1) => (x * 100).toFixed(d) + "%",
    num: (x, d = 0) => Number(x).toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d }),
    kr: (x) => Math.round(x).toLocaleString("da-DK") + " kr.",
    usd: (x) => "$" + Math.round(x).toLocaleString("en-US"),
  };

  // Seeded RNG for reproducible simulations
  function rng(seed = 42) {
    let s = seed >>> 0;
    return () => { s += 0x6d2b79f5; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function randn(r) { let u = 0, v = 0; while (u === 0) u = r(); while (v === 0) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }

  async function loadJSON(path) { const r = await fetch(path); if (!r.ok) throw new Error(path + " " + r.status); return r.json(); }

  // Build a <table> for the accessible "table view"
  function table(el, headers, rows) {
    el.innerHTML = `<div class="table-scroll"><table><thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows
      .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  }

  // Bind a range/select/input to a live value label and a callback
  function bind(id, cb, format = (v) => v) {
    const el = document.getElementById(id);
    const out = document.getElementById(id + "-val");
    const handler = () => { if (out) out.textContent = format(el.value); cb(el.value); };
    el.addEventListener("input", handler);
    if (out) out.textContent = format(el.value);
    return el;
  }

  window.DS = { css, colors, series, layout, config, onRender, rerender, toggleTheme, isDark, fmt, rng, randn, loadJSON, table, bind, deepMerge };

  document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.addEventListener("click", toggleTheme);
  });
})();
