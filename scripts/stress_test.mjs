#!/usr/bin/env node
// Stress test for every page of the site, driven through headless Chrome + CDP.
//
//   node scripts/stress_test.mjs                 # homepage + all projects
//   node scripts/stress_test.mjs kyudo-simulator boardgame-recommender
//   BASE=http://localhost:8765 SHOTS=/tmp/stress node scripts/stress_test.mjs
//
// For each page it loads the page, exercises every control (ranges at min/max/mid,
// every select option, checkboxes, text inputs, every button), and after each action
// records uncaught exceptions, console errors, failed requests, suspicious text
// (NaN / undefined / Infinity / null) and empty Plotly charts. Then it emulates a
// 390px phone and checks horizontal overflow. Screenshots go to $SHOTS.
// Prints a summary table, writes $SHOTS/report.json, exits 1 on any exception.
// Needs: Node >= 22 (global WebSocket/fetch), google-chrome, a server on $BASE.

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const BASE = (process.env.BASE || "http://localhost:8765").replace(/\/$/, "");
const SHOTS = process.env.SHOTS || "/tmp/stress";
const PORT = +(process.env.CDP_PORT || 9333);
const VERBOSE = !!process.env.VERBOSE;
mkdirSync(SHOTS, { recursive: true });

const allSlugs = JSON.parse(readFileSync(join(ROOT, "projects.json"), "utf8")).map((p) => p.slug);
const argv = process.argv.slice(2);
const targets = argv.length ? argv : ["home", ...allSlugs];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------- Chrome + CDP ----------
const chrome = spawn("google-chrome", ["--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
  `--remote-debugging-port=${PORT}`, `--user-data-dir=/tmp/stress-chrome-profile-${PORT}`, "about:blank"], { stdio: "ignore" });
process.on("exit", () => { try { chrome.kill("SIGKILL"); } catch {} });

async function getTarget() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((t) => t.type === "page");
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error("Chrome did not start");
}

class CDP {
  constructor(url) { this.ws = new WebSocket(url); this.id = 0; this.pending = new Map(); this.handlers = []; }
  open() { return new Promise((res, rej) => { this.ws.onopen = res; this.ws.onerror = rej; this.ws.onmessage = (m) => this.msg(JSON.parse(m.data)); }); }
  msg(d) {
    if (d.id && this.pending.has(d.id)) { const { res, rej } = this.pending.get(d.id); this.pending.delete(d.id); d.error ? rej(new Error(d.error.message)) : res(d.result); }
    else if (d.method) this.handlers.forEach((h) => h(d.method, d.params));
  }
  send(method, params = {}) { const id = ++this.id; this.ws.send(JSON.stringify({ id, method, params })); return new Promise((res, rej) => this.pending.set(id, { res, rej })); }
  on(h) { this.handlers.push(h); }
  async eval(expr) {
    const r = await this.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error("eval failed: " + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  }
}

// ---------- in-page helpers (injected as a string) ----------
const HARNESS = `(() => {
  if (window.__st) return;
  const vis = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length) && getComputedStyle(el).visibility !== 'hidden';
  const desc = (el) => { const id = el.id ? '#' + el.id : ''; const t = (el.textContent || el.value || '').trim().replace(/\\s+/g,' ').slice(0, 40); return el.tagName.toLowerCase() + id + (el.type ? '[' + el.type + ']' : '') + (t && el.tagName==='BUTTON' ? ' "' + t + '"' : ''); };
  const controls = () => [...document.querySelectorAll('main input, main select, main button, main textarea')];
  window.__st = {
    list() { return controls().map((el, i) => ({ i, tag: el.tagName.toLowerCase(), type: (el.type||'').toLowerCase(), id: el.id, desc: desc(el), min: el.min, max: el.max, step: el.step,
      options: el.tagName === 'SELECT' ? [...el.options].map(o => o.value) : null, disabled: el.disabled, visible: vis(el) })); },
    act(i, kind, val) {
      const el = controls()[i]; if (!el) return 'missing';
      if (el.closest('details') && !el.closest('details').open) el.closest('details').open = true;
      const fire = (t) => el.dispatchEvent(new Event(t, { bubbles: true }));
      if (kind === 'value') { el.value = val; fire('input'); fire('change'); return el.value; }
      if (kind === 'check') { el.click(); return el.checked; }
      if (kind === 'type') { el.focus(); el.value = ''; fire('input'); for (const ch of val) { el.value += ch; el.dispatchEvent(new KeyboardEvent('keydown', {key: ch, bubbles: true})); fire('input'); el.dispatchEvent(new KeyboardEvent('keyup', {key: ch, bubbles: true})); } fire('change'); return el.value; }
      if (kind === 'enter') { el.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true})); return 'enter'; }
      if (kind === 'click') { if (el.disabled) return 'disabled'; el.click(); return 'clicked'; }
    },
    check() {
      const out = [];
      const bad = /\\bNaN\\b|\\bundefined\\b|-?Infinity|\\[object Object\\]/;
      const badNull = /\\bnull\\b/;
      document.querySelectorAll('.kpi, .value, .toy, .card, .insight, .lede, h1, h2, .sub, .note, .val, td').forEach((el) => {
        if (el.children.length > 40) return; // big containers: check leaves instead
        const t = el.innerText || '';
        const m = t.match(bad) || ((el.matches('.kpi, .value, .note, .val, td, h2, .sub')) && t.match(badNull));
        if (m) { const k = t.indexOf(m[0]); out.push({ kind: 'badtext', where: desc(el) + (el.className ? '.' + String(el.className).split(' ')[0] : ''), text: t.slice(Math.max(0, k - 50), k + 40).replace(/\\s+/g, ' ') }); }
      });
      document.querySelectorAll('.chart, .js-plotly-plot').forEach((el) => {
        if (!vis(el)) return;
        if (el.classList.contains('chart') && !el.classList.contains('js-plotly-plot') && !el.querySelector('svg, canvas, img') && el.children.length === 0) { out.push({ kind: 'emptychart', where: desc(el), text: 'no plot drawn' }); return; }
        if (!el.data) return;
        const pts = el.data.reduce((s, tr) => s + Math.max((tr.x||[]).length, (tr.y||[]).length, (tr.z||[]).length, (tr.values||[]).length, tr.type === 'indicator' ? 1 : 0), 0);
        if (el.data.length === 0 || pts === 0) out.push({ kind: 'emptychart', where: desc(el), text: el.data.length + ' traces, ' + pts + ' points' });
        const hasNaN = el.data.some(tr => ['x','y','z'].some(k => Array.isArray(tr[k]) && tr[k].flat ? tr[k].flat().some(v => typeof v === 'number' && !isFinite(v)) : false));
        if (hasNaN) out.push({ kind: 'nanchart', where: desc(el), text: 'trace data contains NaN/Infinity' });
      });
      // dedupe
      const seen = new Set(); return out.filter(o => { const k = o.kind + o.where + o.text; if (seen.has(k)) return false; seen.add(k); return true; });
    },
    overflow(Wexp) {
      const W = Wexp || innerWidth, sw = document.documentElement.scrollWidth, offenders = [];
      document.querySelectorAll('main *').forEach((el) => {
        if (!vis(el)) return; const r = el.getBoundingClientRect();
        if (r.right > W + 2 && r.width > 0) {
          // only report the outermost offender
          let p = el.parentElement, parentOff = false; while (p && p !== document.body) { const pr = p.getBoundingClientRect(); if (pr.right > W + 2) { parentOff = true; break; } p = p.parentElement; }
          // ignore things inside a horizontal scroller
          let sc = el.parentElement, scroller = false; while (sc && sc !== document.body) { const cs = getComputedStyle(sc); if (/(auto|scroll|hidden)/.test(cs.overflowX) && sc.getBoundingClientRect().right <= W + 2) { scroller = true; break; } sc = sc.parentElement; }
          if (!parentOff && !scroller) offenders.push(desc(el) + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ').join('.') : '') + ' right=' + Math.round(r.right));
        }
      });
      const clipped = [...document.querySelectorAll('.js-plotly-plot')].filter(vis).map(el => { const svg = el.querySelector('.main-svg'); const r = el.getBoundingClientRect(); return svg && (+svg.getAttribute('width') > r.width + 4) ? desc(el) + ' svg ' + svg.getAttribute('width') + ' > box ' + Math.round(r.width) : null; }).filter(Boolean);
      return { W, sw, overflow: sw > W + 1, offenders: offenders.slice(0, 8), clipped };
    },
    openDetails() { document.querySelectorAll('details').forEach(d => d.open = true); return document.querySelectorAll('details').length; },
    height() { return Math.min(16000, document.documentElement.scrollHeight); },
  };
})()`;

// ---------- run ----------
const cdp = new CDP(await getTarget());
await cdp.open();
await Promise.all(["Page.enable", "Runtime.enable", "Log.enable", "Network.enable"].map((m) => cdp.send(m)));

let current = null; // { exceptions:[], consoleErrors:[], failed:[], action }
cdp.on((method, p) => {
  if (!current) return;
  if (method === "Runtime.exceptionThrown") {
    const d = p.exceptionDetails; current.exceptions.push({ action: current.action, msg: (d.exception?.description || d.text || "").split("\n").slice(0, 2).join(" | "), line: d.lineNumber, url: (d.url || "").replace(BASE, "") });
  } else if (method === "Runtime.consoleAPICalled" && (p.type === "error" || p.type === "assert")) {
    current.consoleErrors.push({ action: current.action, msg: p.args.map((a) => a.value ?? a.description ?? "").join(" ").slice(0, 200) });
  } else if (method === "Log.entryAdded" && p.entry.level === "error") {
    current.consoleErrors.push({ action: current.action, msg: (p.entry.text + " " + (p.entry.url || "")).replace(BASE, "").slice(0, 200) });
  } else if (method === "Network.responseReceived" && p.response.status >= 400) {
    current.failed.push(p.response.status + " " + p.response.url.replace(BASE, ""));
  } else if (method === "Page.javascriptDialogOpening") {
    current.dialogs.push(p.message); cdp.send("Page.handleJavaScriptDialog", { accept: true }).catch(() => {});
  }
});

async function viewport(w, h, mobile = false) {
  await cdp.send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile });
  await cdp.send("Emulation.setTouchEmulationEnabled", { enabled: mobile }).catch(() => {});
}
async function shot(name, full = false) {
  const params = { format: "png" };
  if (full) { await cdp.eval("document.querySelectorAll('.reveal').forEach(e => e.classList.add('in'))"); await sleep(700); const h = await cdp.eval("window.__st ? __st.height() : document.documentElement.scrollHeight"); const w = await cdp.eval("innerWidth"); params.clip = { x: 0, y: 0, width: w, height: Math.min(h, 16000), scale: 1 }; params.captureBeyondViewport = true; }
  const r = await cdp.send("Page.captureScreenshot", params);
  const f = join(SHOTS, name + ".png"); writeFileSync(f, Buffer.from(r.data, "base64")); return f;
}
async function load(url, wait = 2500) {
  await cdp.send("Page.navigate", { url });
  for (let i = 0; i < 80; i++) { await sleep(100); if ((await cdp.eval("document.readyState").catch(() => "")) === "complete") break; }
  await sleep(wait);
  await cdp.eval(HARNESS);
}
const pageUrl = () => cdp.eval("location.href");

async function testHome(res) {
  const url = BASE + "/";
  await viewport(1280, 800); current.action = "load"; await load(url, 1500);
  await shot("home-first"); await shot("home-full", true);
  const info = await cdp.eval(`({ items: document.querySelectorAll('ol.list li').length, chips: [...document.querySelectorAll('.chip')].map(c=>c.textContent) })`);
  res.notes.push(`${info.items} list items, chips: ${info.chips.join("/")}`);
  for (const [term, label] of [["catan", "search catan"], ["Christmas", "search Christmas"], ["regression", "search regression"], ["zzzz", "search nonsense"], ["", "search clear"]]) {
    current.action = label;
    const n = await cdp.eval(`(() => { const s = document.getElementById('search'); s.value = ${JSON.stringify(term)}; s.dispatchEvent(new Event('input')); return document.querySelectorAll('ol.list li').length; })()`);
    res.notes.push(`${label}: ${n} results`);
  }
  for (let k = 0; k < info.chips.length; k++) {
    current.action = "chip " + info.chips[k];
    const n = await cdp.eval(`(() => { const c = document.querySelectorAll('.chip')[${k}]; if (c) c.click(); return document.querySelectorAll('ol.list li').length; })()`);
    res.notes.push(`chip ${info.chips[k]}: ${n}`);
  }
  // hover preview: does the thumbnail load?
  current.action = "hover preview";
  const pv = await cdp.eval(`new Promise(r => { const a = document.querySelector('ol.list a'); const b = a.getBoundingClientRect(); a.dispatchEvent(new MouseEvent('mouseenter')); const img = document.querySelector('#preview img'); const done = () => r({ src: img.getAttribute('src'), w: img.naturalWidth, shown: document.getElementById('preview').classList.contains('show') }); if (img.complete) setTimeout(done, 300); else { img.onload = done; img.onerror = done; setTimeout(done, 1500); } })`);
  res.notes.push(`hover preview: src=${pv.src} naturalWidth=${pv.w} shown=${pv.shown}`);
  if (pv.shown && !pv.w) res.issues.push({ kind: "brokenimg", where: "#preview img", text: `thumbnail ${pv.src} did not load (naturalWidth 0)` });
  current.action = "theme toggle";
  await cdp.eval(`document.getElementById('theme-toggle').click()`); await sleep(300); await shot("home-dark-first");
  await cdp.eval(`document.getElementById('theme-toggle').click()`);
  // links on the page all resolve?
  const links = await cdp.eval(`[...document.querySelectorAll('ol.list a')].map(a => a.href)`);
  for (const l of links) { const r = await fetch(l); if (!r.ok) res.issues.push({ kind: "deadlink", where: l, text: String(r.status) }); }
  // surprise navigates to a project
  current.action = "surprise";
  await cdp.eval(`document.getElementById('surprise').click()`); await sleep(1200);
  const to = await pageUrl(); res.notes.push("surprise -> " + to.replace(BASE, ""));
  if (!/\/projects\//.test(to)) res.issues.push({ kind: "surprise", where: "#surprise", text: "did not navigate to a project" });
  // mobile
  await viewport(390, 844, true); current.action = "mobile load"; await load(url, 1200);
  res.mobile = await cdp.eval("__st.overflow(390)"); await shot("home-m-first");
}

async function testProject(slug, res) {
  const url = `${BASE}/projects/${slug}/`;
  await viewport(1280, 800); current.action = "load"; await load(url);
  res.issues.push(...(await cdp.eval("__st.check()")).map((x) => ({ ...x, action: "load" })));
  await shot(`${slug}-first`); await shot(`${slug}-full`, true);
  const ctl = await cdp.eval("__st.list()");
  res.controls = ctl.length;
  const record = async (action, settle = 180) => {
    await sleep(settle);
    const href = await pageUrl();
    if (!href.startsWith(url)) { res.issues.push({ kind: "navigated", where: action, text: "left page -> " + href }); await load(url); return; }
    const found = await cdp.eval("__st.check()");
    for (const f of found) if (!res.issues.some((x) => x.kind === f.kind && x.where === f.where && x.text === f.text)) res.issues.push({ ...f, action });
  };
  const doAct = async (c, kind, val, settle) => {
    const action = `${c.desc} ${kind}${val !== undefined ? "=" + val : ""}`; current.action = action;
    if (VERBOSE) console.error("  " + action);
    try { await cdp.eval(`__st.act(${c.i}, ${JSON.stringify(kind)}, ${JSON.stringify(val ?? null)})`); } catch (e) { res.issues.push({ kind: "harness", where: action, text: e.message }); }
    await record(action, settle);
  };
  // 1. ranges & numbers
  for (const c of ctl.filter((c) => c.type === "range" || c.type === "number")) {
    const min = +c.min || 0, max = c.max !== "" ? +c.max : min + 100, step = +c.step || 1;
    const mid = Math.round(((min + max) / 2 - min) / step) * step + min;
    const orig = await cdp.eval(`document.querySelectorAll('main input, main select, main button, main textarea')[${c.i}].value`);
    for (const v of [min, max, +mid.toFixed(6), orig]) await doAct(c, "value", String(v));
  }
  // 2. selects
  for (const c of ctl.filter((c) => c.tag === "select")) {
    const orig = await cdp.eval(`document.querySelectorAll('main input, main select, main button, main textarea')[${c.i}].value`);
    for (const o of c.options.slice(0, 60)) await doAct(c, "value", o);
    await doAct(c, "value", orig);
  }
  // 3. checkboxes / radios
  for (const c of ctl.filter((c) => c.type === "checkbox" || c.type === "radio")) { await doAct(c, "check"); if (c.type === "checkbox") await doAct(c, "check"); }
  // 4. text / search
  const terms = slug === "boardgame-recommender" ? ["Catan", "Pandemic", "catan", "Terraforming", "zzzqqq", "a", ""] : ["test", "zzzqqq", "a", ""];
  for (const c of ctl.filter((c) => ["text", "search", ""].includes(c.type) && c.tag !== "select" && c.tag !== "button")) {
    for (const t of terms) { await doAct(c, "type", t, 350); if (t) await doAct(c, "enter", undefined, 300); }
  }
  // 5. buttons (re-list: buttons may be generated dynamically, e.g. search suggestions)
  const btns = (await cdp.eval("__st.list()")).filter((c) => c.tag === "button" && c.id !== "theme-toggle");
  const seenDesc = new Set();
  for (const c of btns) {
    if (seenDesc.has(c.desc) && seenDesc.size > 40) continue; seenDesc.add(c.desc);
    const now = await cdp.eval("__st.list()"); const live = now[c.i];
    if (!live || live.desc !== c.desc) continue; // DOM changed under us
    await doAct(live, "click", undefined, 450);
  }
  await sleep(2500); current.action = "after buttons (animations)"; await record("after buttons settle", 0);
  // a second pass of buttons to catch state-dependent errors (e.g. stop/reset after play)
  for (const c of (await cdp.eval("__st.list()")).filter((c) => c.tag === "button" && c.id !== "theme-toggle").slice(0, 25)) await doAct(c, "click", undefined, 250);
  await sleep(1500); await record("after 2nd button pass", 0);
  // theme toggle twice
  current.action = "theme toggle"; await cdp.eval(`document.getElementById('theme-toggle')?.click()`); await sleep(600);
  await shot(`${slug}-dark-first`); await record("dark mode", 0);
  await cdp.eval(`document.getElementById('theme-toggle')?.click()`); await sleep(400);
  // open every details + full screenshot after stress
  current.action = "open details"; await cdp.eval("__st.openDetails()"); await record("open all details", 400);
  await shot(`${slug}-after`, true);
  res.desktop = await cdp.eval("__st.overflow(1280)");
  // 6. mobile
  await viewport(390, 844, true); current.action = "mobile load"; await load(url, 2500);
  await sleep(300); res.mobile = await cdp.eval("__st.overflow(390)");
  const mfound = await cdp.eval("__st.check()"); for (const f of mfound) res.issues.push({ ...f, action: "mobile" });
  await shot(`${slug}-m-first`); await shot(`${slug}-m-full`, true);
  await viewport(1280, 800);
}

const results = [];
for (const t of targets) {
  const res = { page: t, controls: 0, issues: [], notes: [], mobile: null, desktop: null };
  current = { exceptions: [], consoleErrors: [], failed: [], dialogs: [], action: "load" };
  const t0 = Date.now();
  try { t === "home" ? await testHome(res) : await testProject(t, res); }
  catch (e) { res.issues.push({ kind: "crash", where: t, text: e.message }); }
  Object.assign(res, { exceptions: current.exceptions, consoleErrors: current.consoleErrors, failed: [...new Set(current.failed)], dialogs: current.dialogs, secs: ((Date.now() - t0) / 1000).toFixed(1) });
  results.push(res);
  process.stderr.write(`${t}: ${res.exceptions.length} exc, ${res.issues.length} issues (${res.secs}s)\n`);
}
current = null;
writeFileSync(join(SHOTS, "report.json"), JSON.stringify(results, null, 1));

// ---------- summary ----------
const pad = (s, n) => String(s).padEnd(n);
console.log("\n" + pad("page", 26) + pad("ctl", 5) + pad("exc", 5) + pad("cons", 6) + pad("404", 5) + pad("badtxt", 8) + pad("empty", 7) + pad("mob-ovf", 9) + "time");
for (const r of results) {
  const c = (k) => r.issues.filter((i) => i.kind === k).length;
  console.log(pad(r.page, 26) + pad(r.controls, 5) + pad(r.exceptions.length, 5) + pad(r.consoleErrors.length, 6) + pad(r.failed.length, 5) + pad(c("badtext") + c("nanchart"), 8) + pad(c("emptychart"), 7) + pad(r.mobile ? (r.mobile.overflow ? `YES ${r.mobile.sw}` : "no") : "-", 9) + r.secs + "s");
}
console.log("");
for (const r of results) {
  const lines = [];
  const uniq = (arr) => [...new Map(arr.map((x) => [x.msg, x])).values()];
  for (const e of uniq(r.exceptions)) lines.push(`  EXC   [${e.action}] ${e.msg} (${e.url}:${e.line})`);
  for (const e of uniq(r.consoleErrors)) lines.push(`  CONS  [${e.action}] ${e.msg}`);
  for (const f of r.failed) lines.push(`  HTTP  ${f}`);
  for (const i of r.issues) lines.push(`  ${i.kind.toUpperCase().padEnd(10)} [${i.action || ""}] ${i.where}: ${i.text}`);
  if (r.mobile?.overflow || r.mobile?.offenders?.length) lines.push(`  MOBILE scrollWidth ${r.mobile.sw} > ${r.mobile.W}; offenders: ${r.mobile.offenders.join(", ")}`);
  if (r.mobile?.clipped?.length) lines.push(`  MOBILE clipped charts: ${r.mobile.clipped.join(", ")}`);
  if (r.desktop?.overflow) lines.push(`  DESKTOP overflow ${r.desktop.sw}; ${r.desktop.offenders.join(", ")}`);
  for (const n of r.notes) lines.push(`  note  ${n}`);
  if (lines.length) console.log(r.page + "\n" + lines.join("\n"));
}
console.log(`\nScreenshots + report.json in ${SHOTS}`);
const totalExc = results.reduce((s, r) => s + r.exceptions.length, 0);
chrome.kill("SIGKILL");
process.exit(totalExc ? 1 : 0);
