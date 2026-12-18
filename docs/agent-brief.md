# Build brief for coding agents — "Infinite Data Science" portfolio

You are building data science projects for a static GitHub Pages site (repo `Ceqv/Ceqv.github.io`, root = `/home/user/site`).
The owner is Cédric, a Danish data scientist building a portfolio. Projects must look polished and be genuinely analytical, not toy demos.

## Hard rules
1. **Each project lives in `/home/user/site/projects/<slug>/`** and contains:
   - `index.html` — the dashboard. Start by copying `/home/user/site/TEMPLATE.html`. Keep the topbar, theme toggle, hero, controls row, KPI row, cards, Method & data section and footer structure. Replace placeholders (title, CATEGORY, SLUG).
   - `analysis/` — the Python that produces the data (`python3 analysis/build.py` regenerates `data/*.json`). Use pandas/numpy/scipy/statsmodels/scikit-learn (installed). Keep it readable; this is what recruiters read. Add a short `analysis/README.md` (what, how to run, findings).
   - `data/` — small JSON (target < 1.5 MB per project, hard cap 3 MB) that the dashboard loads with `DS.loadJSON("data/x.json")`. Do not commit raw multi-MB CSVs; download in build.py from the source URL, and cache in `analysis/.cache/` (gitignored).
   - `meta.json` — `{"slug","title","category":"Finance"|"Danish Christmas"|"Free choice","tagline":"one line","tags":["..."],"data":"real"|"simulated"|"curated","order":N}`.
     (`added`, the publish date used for "Newest", is filled in by `scripts/build_index.py`; leave it out.)
2. **Only shared assets:** `../../assets/theme.css`, `../../assets/common.js` (read it: `DS.layout`, `DS.config`, `DS.series(i)`, `DS.colors()`, `DS.onRender`, `DS.bind`, `DS.table`, `DS.rng`, `DS.randn`, `DS.fmt`), `../../assets/plotly.min.js` (Plotly **cartesian** bundle: scatter, bar, histogram, histogram2d, heatmap, box, violin, contour, pie is NOT included). No other CDNs or external scripts/fonts. Do not edit files in `assets/` — if you need something, put it in a `<style>`/`<script>` in your page.
3. **Network**: only GitHub raw content, PyPI and npm are reachable. Real-data sources verified to work:
   - S&P 500 monthly since 1871 (Shiller: SP500, Dividend, Earnings, CPI, Long Interest Rate, Real Price, PE10): `https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv`
   - Global temperature: `https://raw.githubusercontent.com/datasets/global-temp/main/data/monthly.csv` (also `annual.csv`)
   - 538 candy: `https://raw.githubusercontent.com/fivethirtyeight/data/master/candy-power-ranking/candy-data.csv`
   - Spotify songs: `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-01-21/spotify_songs.csv`
   - BoardGameGeek: `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2022/2022-01-25/details.csv` and `ratings.csv` in same folder
   Other github.com `datasets/*`, `fivethirtyeight/data`, `rfordatascience/tidytuesday` files are fine too.
   **Honesty**: if data is simulated or hand-curated, say so in the hero badge (`badge sim` "Simulated" / `badge real` "Real data" / `badge` "Curated") and in Method. Never invent facts presented as real. For curated facts (Danish Christmas), only include things you are confident are true; prefer fewer, solid facts; list sources by name in Method. If unsure about a number, model it as an assumption the user can adjust with a slider instead of asserting it.
4. **Interactivity is the point**: every dashboard needs a controls row (sliders/selects) that changes the charts live, KPI tiles, 3–5 charts, hover tooltips (Plotly default hover on, sensible `hovertemplate`), and a "Show data table" `<details>` under at least the main chart. Heavy computing goes in Python; light simulations (Monte Carlo up to ~20k runs) can run in-browser JS using `DS.rng(seed)`.
5. **Chart design rules** (from our dataviz system):
   - Colors only via `DS.series(i)` (fixed order per entity, never by rank), `DS.colors().seq` for magnitude, `.div` for diverging (neg/neutral/pos). Status colors only for good/bad state with a text label.
   - Never dual y-axes. Thin lines (width 2), markers >= 8px, bars with gaps. Legend for >= 2 series. Scatter/maps: max 3 categorical colors, fold the rest into "Other" (use `DS.colors().text2` grey).
   - Chart titles state the takeaway ("Valuations predict the next decade, not the next year"), sub-line states axes/units.
   - Wrap every Plotly draw in `DS.onRender(() => Plotly.react(id, traces, DS.layout({...}), DS.config))` so the dark-mode toggle re-colors. Read colors inside the render fn.
6. **Write-up**: hero lede has the headline finding with a real number. 2–3 `.insight` callouts. Method & data section with sources (links), model description, caveats.
7. **Verify** before you finish: run `build.py` cleanly; serve the site (`cd /home/user/site && python3 -m http.server <your port> &`) and screenshot each page in light AND dark mode:
   `google-chrome --headless=new --no-sandbox --disable-gpu --window-size=1280,2400 --virtual-time-budget=8000 --screenshot=/tmp/<slug>.png http://localhost:<port>/projects/<slug>/`
   and dark mode via the URL `http://localhost:<port>/projects/<slug>/?theme=dark`. Look at the screenshot with the Read tool and fix overlaps, empty charts, NaN, broken layout. Also check the JS console by running chrome with `--enable-logging=stderr --v=0` and grepping for "Uncaught"/"Error".
8. Do NOT touch other agents' project folders, the homepage, or git. Do not create GitHub repos or push.
9. Final message to manager: per project — slug, 1-line headline finding, data type (real/sim/curated), anything uncertain or any fact you could not verify. Keep it short.
