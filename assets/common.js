// Shared helpers for every dashboard. Load after plotly.min.js.
(function () {
  const root = document.documentElement;
  const q = new URLSearchParams(location.search).get("theme");
  const saved = q || localStorage.getItem("theme");
  if (!document.querySelector('link[rel="icon"]')) { const l = document.createElement("link"); l.rel = "icon"; l.type = "image/svg+xml"; l.href = "/favicon.svg"; document.head.appendChild(l); }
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
    const c = colors(), narrow = innerWidth < 560;
    const axis = { gridcolor: c.grid, zerolinecolor: c.border, linecolor: c.border, tickcolor: "rgba(0,0,0,0)",
      automargin: true, tickfont: { size: narrow ? 10 : 11, color: c.text2 }, title: { font: { size: 11, color: c.text2 }, standoff: 8 } };
    const base = {
      paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
      font: { family: css("--font"), color: c.text, size: narrow ? 11 : 12 },
      margin: narrow ? { l: 40, r: 8, t: 28, b: 36 } : { l: 56, r: 20, t: 28, b: 44 },
      xaxis: { ...axis, showgrid: false, showline: true },
      yaxis: { ...axis },
      hoverlabel: { bgcolor: c.surface, bordercolor: c.border, font: { color: c.text, family: css("--font"), size: 12 } },
      legend: { orientation: "h", x: 0, xanchor: "left", y: 1.02, yanchor: "bottom", font: { color: c.text2, size: narrow ? 10.5 : 11.5 },
        itemsizing: "constant", bgcolor: "rgba(0,0,0,0)" },
      hovermode: "closest", bargap: 0.22,
      transition: { duration: 280, easing: "cubic-in-out" },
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
  // Keyed by `key` (or the function's source) so calling onRender inside an input handler
  // replaces the previous registration instead of piling up redraws.
  const renderers = new Map();
  function onRender(fn, key) { renderers.set(key || fn.toString(), fn); fn(); }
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

  // Animate a number from its current value to `to` (use for KPI tiles). format(x) -> string.
  const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function countUp(el, to, format = (x) => fmt.num(x), ms = 600) {
    if (typeof el === "string") el = document.getElementById(el);
    if (!el) return;
    const from = Number(el.dataset.v ?? 0);
    el.dataset.v = to;
    if (reduced() || !isFinite(from) || !isFinite(to)) { el.textContent = format(to); return; }
    const t0 = performance.now();
    el.dataset.counting = "1";
    const step = (t) => {
      const k = Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - k, 3);
      el.textContent = format(from + (to - from) * e);
      if (k < 1) requestAnimationFrame(step);
      else { delete el.dataset.counting; el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop"); }
    };
    requestAnimationFrame(step);
  }

  const CAT_KEY = { "Finance": "finance", "Danish Christmas": "christmas", "Free choice": "free" };
  const cat = () => css("--cat");

  // Gentle snowfall for Christmas pages (toggle persists; off for reduced motion)
  function snow(on) {
    let c = document.getElementById("snow");
    if (!on) { if (c) c.remove(); return; }
    if (c || reduced()) return;
    c = document.createElement("canvas"); c.id = "snow"; document.body.appendChild(c);
    const ctx = c.getContext("2d"); let W, H; const flakes = [];
    const size = () => { W = c.width = innerWidth * devicePixelRatio; H = c.height = innerHeight * devicePixelRatio; c.style.width = innerWidth + "px"; c.style.height = innerHeight + "px"; };
    size(); addEventListener("resize", size);
    for (let i = 0; i < 55; i++) flakes.push({ x: Math.random() * W, y: Math.random() * H, r: (Math.random() * 1.8 + .6) * devicePixelRatio, s: Math.random() * .5 + .25, d: Math.random() * 6 });
    const tick = () => {
      if (!document.getElementById("snow")) return;
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = isDark() ? "rgba(255,255,255,.5)" : "rgba(150,160,180,.45)";
      for (const f of flakes) {
        f.y += f.s * devicePixelRatio; f.x += Math.sin((f.y / 40) + f.d) * .35 * devicePixelRatio;
        if (f.y > H) { f.y = -5; f.x = Math.random() * W; }
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fill();
      }
      requestAnimationFrame(tick);
    };
    tick();
  }


  // Likes and views. Counters live on abacus.jasoncameron.dev (free, CORS, no signup); a GitHub Action
  // snapshots them hourly into ratings.json on the `ratings-data` branch so the homepage reads one file.
  // Only the live site talks to the counter; localhost and previews keep likes in this browser only.
  const ratings = (() => {
    const NS = "ceqv-github-io", API = "https://abacus.jasoncameron.dev";
    const SNAPSHOT = "https://raw.githubusercontent.com/Ceqv/ceqv.github.io/ratings-data/ratings.json";
    const live = /(^|\.)ceqv\.github\.io$/i.test(location.hostname);
    const store = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
    const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
    const liked = (slug) => !!store("liked", {})[slug];
    // Counts this browser has seen that may be newer than the hourly snapshot
    const seen = (slug) => store("likeSeen", {})[slug] || 0;
    async function hit(key) {
      if (!live) return null;
      try { const r = await fetch(`${API}/hit/${NS}/${key}`); return r.ok ? (await r.json()).value : null; } catch { return null; }
    }
    async function get(key) {
      if (!live) return null;
      try { const r = await fetch(`${API}/get/${NS}/${key}`); return r.status === 404 ? 0 : r.ok ? (await r.json()).value : null; } catch { return null; }
    }
    async function like(slug) {
      if (liked(slug)) return null;
      const l = store("liked", {}); l[slug] = Date.now(); save("liked", l);
      const v = await hit("like-" + slug);
      if (v != null) { const s = store("likeSeen", {}); s[slug] = v; save("likeSeen", s); }
      return v;
    }
    // One view per project per browser session
    function view(slug) {
      try { if (sessionStorage.getItem("viewed-" + slug)) return;
      sessionStorage.setItem("viewed-" + slug, "1"); } catch {} hit("view-" + slug);
    }
    async function snapshot() {
      try { const r = await fetch(SNAPSHOT, { cache: "no-cache" }); if (r.ok) return (await r.json()).projects || {}; } catch {}
      return {};
    }
    // Likes shown to this visitor: the larger of snapshot, last live value seen, and their own like
    const likes = (slug, snap) => Math.max((snap && snap.likes) || 0, seen(slug), liked(slug) ? 1 : 0);
    return { live, liked, like, view, get, snapshot, likes };
  })();

  window.DS = { css, colors, series, layout, config, onRender, rerender, toggleTheme, isDark, fmt, rng, randn, loadJSON, table, bind, deepMerge, countUp, cat, snow, ratings };

  document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.addEventListener("click", toggleTheme);

    // Resize plots whenever their container changes (details toggles, font swap, grid collapse)
    if ("ResizeObserver" in window && window.Plotly) {
      const ro = new ResizeObserver((es) => es.forEach((e) => { if (e.target._fullLayout) Plotly.Plots.resize(e.target); }));
      const watch = () => document.querySelectorAll(".js-plotly-plot:not([data-ro])").forEach((el) => { el.dataset.ro = 1; ro.observe(el); });
      watch(); new MutationObserver(watch).observe(document.body, { childList: true, subtree: true });
    }

    // Invite the first touch on the toy
    const toy = document.querySelector(".toy");
    if (toy && !reduced()) {
      const target = toy.querySelector("button.primary, .controls input[type=range], .controls button");
      let touched = false;
      const stop = () => { touched = true; target && target.classList.remove("nudge"); };
      ["pointerdown", "input", "keydown"].forEach((t) => toy.addEventListener(t, stop, { once: true, capture: true }));
      setTimeout(() => { if (!touched && target) target.classList.add("nudge"); }, 2500);
    }

    // Pop KPI values when they change
    const mo = new MutationObserver((muts) => {
      for (const m of muts) {
        const el = m.target.nodeType === 3 ? m.target.parentElement : m.target;
        if (el && el.classList && el.classList.contains("value") && !el.dataset.counting) { el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop"); }
      }
    });
    document.querySelectorAll(".kpi .value").forEach((el) => mo.observe(el, { childList: true, characterData: true, subtree: true }));

    // Scroll reveal for cards below the fold
    if (!reduced() && "IntersectionObserver" in window) {
      const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
      document.querySelectorAll(".page > .card, .page > .grid, .page > section.card, .page > .pager").forEach((el) => {
        if (el.getBoundingClientRect().top > innerHeight) { el.classList.add("reveal"); io.observe(el); }
      });
    }

    // Project pages: category color, prev/next pager, Christmas snow
    const m = location.pathname.match(/\/projects\/([^/]+)\/?/);
    if (!m) return;
    const slug = m[1];
    fetch("../../projects.json").then((r) => r.json()).then((list) => {
      const i = list.findIndex((p) => p.slug === slug);
      if (i < 0) return;
      const p = list[i];
      document.body.dataset.cat = CAT_KEY[p.category] || "";
      const crumb = document.querySelector(".topbar .crumb");
      if (crumb) { const parts = crumb.textContent.split(" / ").map((x) => x.trim()).filter((x) => x && x !== "/"); const short = parts.length ? parts[parts.length - 1].replace(/^\/\s*/, "") : ""; crumb.textContent = "/ " + p.category + " / " + (short && short.length <= 40 ? short : p.title); }
      const prev = list[(i - 1 + list.length) % list.length], next = list[(i + 1) % list.length];
      const main = document.querySelector("main.page"), foot = main && main.querySelector("footer.foot");
      if (main && !main.querySelector(".pager")) {
        const nav = document.createElement("nav"); nav.className = "pager"; nav.setAttribute("aria-label", "More projects");
        nav.innerHTML = `<a class="prev" href="../${prev.slug}/"><div class="dir">← previous</div><div class="t">${prev.title}</div></a><a class="next" href="../${next.slug}/"><div class="dir">next →</div><div class="t">${next.title}</div></a>`;
        foot ? main.insertBefore(nav, foot) : main.appendChild(nav);
      }
      // Like button (topbar + end of page) and a view count for popularity sorting on the homepage
      ratings.view(slug);
      const tbar = document.querySelector(".topbar"), ttog = document.getElementById("theme-toggle");
      const top = document.createElement("button"); top.className = "like-btn";
      const box = document.createElement("div"); box.className = "like-box";
      box.innerHTML = `<span>Enjoyed this one? A like helps it rise on the homepage.</span><button class="like-btn"></button>`;
      const btns = [top, box.querySelector("button")];
      let n = ratings.likes(slug, null);
      const paint = () => btns.forEach((b, j) => {
        const on = ratings.liked(slug);
        b.setAttribute("aria-pressed", on);
        b.title = on ? "You liked this project" : "Like this project";
        b.innerHTML = `<span class="heart">${on ? "♥" : "♡"}</span>${j ? (on ? " Liked" : " Like") : ""}${n ? ` <span class="n">${fmt.num(n)}</span>` : ""}`;
      });
      const click = async () => {
        if (ratings.liked(slug)) return;
        n += 1; const p2 = ratings.like(slug); paint();
        btns.forEach((b) => { b.classList.remove("pop"); void b.offsetWidth; b.classList.add("pop"); });
        const v = await p2; if (v != null) { n = Math.max(n, v); paint(); }
      };
      btns.forEach((b) => b.addEventListener("click", click));
      paint();
      if (tbar) tbar.insertBefore(top, ttog);
      const pager = main && main.querySelector(".pager");
      if (main) pager ? main.insertBefore(box, pager) : foot ? main.insertBefore(box, foot) : main.appendChild(box);
      ratings.get("like-" + slug).then((v) => { if (v != null && v > n) { n = v; paint(); } });

      if (document.body.dataset.cat === "christmas") {
        const bar = document.querySelector(".topbar"), tb = document.getElementById("theme-toggle");
        const sb = document.createElement("button"); sb.title = "Toggle snow"; sb.setAttribute("aria-label", "Toggle snow"); sb.textContent = "❄";
        const want = () => localStorage.getItem("snow") !== "off";
        sb.onclick = () => { localStorage.setItem("snow", want() ? "off" : "on"); snow(want()); sb.style.opacity = want() ? 1 : .45; };
        sb.style.opacity = want() ? 1 : .45;
        if (bar) bar.insertBefore(sb, tb);
        snow(want());
      }
      rerender();
    }).catch(() => {});
  });
})();
