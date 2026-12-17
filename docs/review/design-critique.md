# Design critique: visual and interaction pass over all 30 pages + homepage

Reviewer hat: visual/interaction design (Awwwards jury plus a Pudding-style data desk). Date: 17 Dec 2026. I only read the site. This file is the only thing I wrote in the repo.

**Method.** Headless Chrome, four shots per page: first screen at 1280×1000 (light), the same with `?theme=dark`, a 430 px phone, and a full page at 1280×5000. Shots are in `/tmp/dz/` (`<slug>-first|dark|m|full.png`, contact sheets `sheet-*.png`). I also used a small CDP probe (`/tmp/dzs/probe.mjs`) to measure where the toy starts, how many KPI tiles each page has, and whether charts overflow. One note on the phone shots: the `--screenshot` one-shot mode draws some Plotly charts wider than their card at 430 px. When the page loads normally (CDP, after layout settles) nothing overflows. That artifact is still a warning, though: see shared fix #4 (ResizeObserver).

---

## 1. Site-wide verdict

The system is good. It has a warm paper palette, Fraunces display headlines with an italic category-coloured keyword, a mono kicker, the "▶ play with it" tab on a lifted toy card, a black answer card, and a pager. All 30 pages clearly belong to one family. There are no broken pages and no visual bugs at the level of "something is missing". The weaknesses are about **energy and economy**. Every page follows the same pattern, and most of them spend their first screen on words.

| Dimension | Grade | One-line read |
|---|---|---|
| First-screen impact | **C+** | The toy card starts on average **480 px** down a 1000 px screen (range 436–607). The chart inside starts around 650–750 px, so on a laptop you see half a chart under three paragraphs of text. |
| Visual hierarchy | B | h1 > toy > KPI is right. But the black hero KPI often competes with the chart, and the mono `.question` paragraph is a 3rd text voice that nobody reads. |
| Typography rhythm | B− | Fraunces/Inter/JetBrains is a lovely trio. But the hero has **four** voices stacked (mono kicker, serif h1, mono 11 px dek, sans lede). h1s leave single-word orphans ("not?", "money?", "earn?", "year?", "election?"). Long mono paragraphs (`.question`, at 160–290 chars) are tiring to read. |
| Spacing consistency | B− | The toy's side column is 250, 260, 270 or 300 px depending on the page. `.verdict` has **8 different local definitions** (italic serif, boxed insight, plain text...). `.toy-grid` has 15 variants across 33 copies. |
| Chart polish | B− | Plotly defaults show through: legends float at `y:1.12` and collide with annotations, x-gridlines add clutter, axis titles repeat the subtitle, and colour scales are set to the global max so the story cells come out pale. Details per page below. |
| Consistency between pages | B+ | One family, but some details drift. Number formats are mixed: `12.307 kr.` / `89 %` (Danish) vs `2,191 kcal` / `0.8%` / `11.0%` (English), sometimes on the same page (black-friday axis `0.25` next to bar label `1,11`). christmas-hot100's kicker says **"Free choice"** while the page is coloured and filed as Danish Christmas. |
| Dark mode | **C** | The palette is well tuned, but the two emphasis surfaces (`.kpi.hero-kpi`, `.answer`) are built as `background: var(--ink)`. So in dark mode they become **bright cream slabs**, the brightest thing on the page, right next to the chart. The toy also loses its lift (the shadow is invisible on #121110), so the hero object looks flat. |
| Mobile | B | Stacking works and nothing overflows. Real collisions: wedding-dates x-labels overlap, christmas-hot100's annotations overprint each other, pakkeleg's legend overlaps the "pile empty" annotation, the cape-valuation legend sits on top of the scatter, and julebonus waterfall labels are 8 px. The toy starts at 410–730 px on a phone, so the first screen is all text. |
| Delight | B− | Good touches: count-up numbers, pop on change, snow, dice buttons. But nothing invites the *first* touch. No affordance pulses and nothing moves until you act. The "play" tab is static text. |
| Dullness | C+ | Below the toy every page is the same 2-up grid of white cards with Plotly line/bar charts. Then a black answer card, a KPI row, coloured insight boxes and a wall of method text. Nothing is full-bleed, there are no pull quotes, no scrollytelling, and no change in scale. Thirty pages in, the rhythm reads like a dashboard export. |

### What is genuinely great (keep it)
- **global-temperature**: the warming stripes toy is the best first screen on the site. It is instantly legible, beautiful, and works the same in dark mode.
- **julehjerter**: the woven heart is a real *object*, not a chart. It is the only toy that feels crafted.
- **juleferie-optimizer**: the calendar toy is tactile and domain-native.
- **kyudo-simulator**: the targets are concrete and the guess-before-reveal mechanic is right (see one fix below).
- **fire-monte-carlo, stocks-vs-bonds, cape-valuation**: competent and polished finance charts.

---

## 2. The 8 weakest-looking pages

Ranked worst first. Every fix names a selector or Plotly property that exists in the page today.

### 1. coalition-builder: a form, not a toy
*What you see:* the toy opens with a grey QA strip ("✓ Checked against the official 2026 result"). Under it is a 4×3 grid of party cards, each with three small pill buttons, then **two** black KPI slabs side by side, one of which says **"0"**. The seat chart (`#seatbar`), which is the only visual, sits below the fold at about 1500 px. The toy starts at 607 px, the latest on the site, because the lede is 5 lines long and the mono dek is 294 chars. The page reads like a settings form.

Fixes:
- Move `#seatbar` to the **top** of `.toy`, directly under the play tab. Make it a 175-seat hemicycle or a single stacked bar with the 88 line, at `height: 220px`. This should be the first thing the eye lands on.
- Move `details#checkd` (the parity check) out of the toy into `.method`. A QA receipt is not a hero.
- Merge the two hero KPIs into one: `#hero2-n` ("547.480 voters to flip"). Turn `#hero1-*` into a one-line note. A giant "0" is a dead number.
- Pressed state: replace `.chip .seg button[aria-pressed="true"]{background:var(--ink)}` with the group colour, so assignment *is* the colour: `.chip.g1 .seg button[data-g="1"][aria-pressed="true"]{background:var(--g1);border-color:var(--g1);color:#fff}` (and the same for `g2`). The ink/grey pill looks disabled in the capture.
- Make the chip grid denser: `.chip .seg button{padding:2px 0;font-size:.72rem}` and `#chips{grid-template-columns:repeat(6,minmax(0,1fr))}` at ≥1100 px. 12 chips fit in 2 rows, not 3.
- Cut the `.question` to one sentence (≤120 chars).

### 2. julekalender-history: no visual in the toy at all
*What you see:* a full-width `<select>`, a black "87 %" slab floating left with empty space to its right, then three match cards whose reason lines are **word-for-word identical** ("Both are live-action comedies for adults set in a contemporary world, starring adults.") and whose tag chips are also identical. The 87 % on the slab repeats card #1's "87 % similar". Nothing to look at, nothing to drag.

Fixes:
- Bring the similarity scatter (`#simplot`, premiere year × similarity) into the toy as the main chart (`height: 340px`). Put your pick as a ◆ and the top 3 as ringed dots, then put the three cards under it in a compact row. The answer becomes *where* your matches sit among 81 calendars.
- Delete `#hk/#hkn` (the duplicate KPI). Then `.toy-grid` doesn't need the orphan slab.
- In `#recs` cards, show only the **differences** from the pick (for example "same era · also TV 2 · more magic"). When every reason line is identical it reads as a bug.
- Give each card a poster-ish header: a 6 px top border in the broadcaster colour (`DR` = `--series-1`, `TV 2` = `--series-2`, matching the scatter legend), with the year in large Fraunces numerals: `.rec .yr{font-family:var(--display);font-size:2rem;line-height:1}`.

### 3. black-friday-vs-christmas: two bars and a lot of air
*What you see:* the toy chart (`#tug`) is just two horizontal bars. `xaxis.range:[0,1.9]` with `dtick:.25` means the bars use about 58 % of the width, and **8 tick labels** describe two numbers. Below the chart sits an orphaned 3rem "2025" (`#yr-big`) with nothing to its right. The question is "November vs December over time", but the toy hides the time axis.

Fixes:
- Make the toy a **tug-of-war**: a diverging bar centred on Dec − Nov, with `xaxis:{range:[-.35,.35], zeroline:true, zerolinewidth:2, showgrid:false, showticklabels:false}`, labels "← November wins" / "December wins →" as annotations, and the bar coloured by sign (`--series-1` / `--series-2`). It reads at a glance, and the animation over years makes it swing.
- Or keep the bars, but trim `range` to `[0.8, 1.4]`, drop `dtick`, and add the gap as a bracket annotation ("+4 pts").
- Add a 2015–2025 sparkline of the gap beneath the bar (`height:90px`) with the current year as a dot. That gives the play button something to trace.
- Move `#yr-big` into the chart as a watermark annotation: `{text:S.yr, xref:'paper', yref:'paper', x:.98, y:.05, xanchor:'right', showarrow:false, font:{family:'Fraunces', size:64, color:c.grid}}`. That is the Gapminder trick and removes the orphan line.

### 4. risalamande-almond: the default state is an empty spreadsheet
*What you see:* "A full bowl… press Play" over a 9×5 grid of identical pale-blue rectangles (Plotly heatmap with `xgap:3`). There is stray x-tick residue under it, and the legend shows 5 swatches for things that aren't on screen yet. In dark mode the grid becomes a solid **navy slab**. The controls are three rows of mismatched widgets (select, two sliders with values underneath, then Play/Step/Reset/New bowl/Speed), and the strategy select sits on a different baseline from the sliders. On a Christmas page, the hero visual is a blue rectangle.

Fixes:
- Draw the bowl as a **bowl**: render `#abowl` as a scatter of circles (`marker:{size:18, symbol:'circle'}`) packed inside a half-ellipse path shape (`shapes:[{type:'path', path:'M 0 0 Q 4.5 6 9 0', line:{color:c.border,width:2}}]`). Use a cream rice colour, `marker.color:'#f3ead7'` light / `'#3a352d'` dark, instead of `--seq-100`.
- **Autoplay one serving on load** (`setTimeout(()=>document.getElementById('astep').click(), 600)`) so the first screen shows coloured spoonfuls, not a blank state.
- Remove axis residue: `xaxis:{visible:false}, yaxis:{visible:false}` (today `ticks` still draw).
- Group the transport buttons into one segmented control: `#aplay,#astep,#areset{border-radius:0}` inside a wrapper with `display:inline-flex; border:1px solid var(--border); border-radius:999px; overflow:hidden`. Make Play `button.primary` and move "New bowl" next to the dice icon.
- Align controls: `.toy .controls{align-items:end}` (the local override currently top-aligns the select against slider labels).

### 5. salary-guess: a grey histogram with a quarter of it empty
*What you see:* the guessing game is a nice idea, but the chart is a grey step-area (`fillcolor:"rgba(128,128,140,.35)"`). Its log x-axis starts at 100 while the first occupation is at about 170, so the left 25 % of the plot is a flat zero line. The guess line is **blue**, but the big guess number ("316 kr./h") is **green** (category colour). The slider sits on a separate row from the chart it controls, and the hero slab ("21 % average miss of a blind guesser") is about a strawman, not about *you*.

Fixes:
- `xaxis.range: [Math.log10(160), 3]` and drop `100` / `150` from `tickvals`.
- Colour the distribution in the category tint, not grey: `fillcolor: 'color-mix'` can't be used in Plotly, so compute `hexA(DS.cat(), .18)` and set `line:{color:DS.cat(), width:1.5}`. Draw the guess line with `DS.cat()` too, so the number and the line match. Reveal the true wage as a `--text-primary` line with a "✓ 359" label.
- Put the slider **directly on the x-axis**: give `#g` the same width as the plot area (`margin-left:44px; margin-right:14px` to match `margin:{l:44,r:14}`), placed right under `#dist`. The thumb then sits *on* the histogram value you are guessing. This is the single biggest "toy feel" upgrade available on the site.
- After lock-in, animate a dot from the guess to the truth (Plotly `transition`, 500 ms) and replace the hero slab with *your* running miss.

### 6. wedding-dates: a waterfall whose colours lie
*What you see:* the legend reads **Lowers (red) / Raises (blue) / Total (blue)**. Raises and Total are both `#257de0`, because `DS.series(0)` and `DS.colors().div[2]` resolve to the same token. Two steps ("Year level 2026", "Public holiday") are ≈0, so the 7-column chart has two empty columns. "Average day, 2025" and "Year level 2026" labels run into each other at 1280 px and overprint each other on a phone. The `<input type="date">` is unstyled browser chrome inside a beautifully styled toy.

Fixes:
- Colours: `mk("Total", tot, DS.colors().text)` (ink totals), `Raises` → `DS.colors().good`, `Lowers` → `DS.colors().critical`. Or keep the div pair but make totals `--text-primary`. Then put the legend items in waterfall order.
- Hide zero steps: filter `st.st` to `Math.abs(s.v) >= .5 || s.total` before building `x`, and mention "no public-holiday effect" in the subtitle instead.
- Labels: `xaxis:{tickangle:0, ticktext: x.map(s => s.replace(', ', '<br>'))}` (two-line labels). Below 560 px use `tickangle:-35` and `textfont:{size:10}`.
- Date input: `#dt{font-family:var(--display); font-size:1.6rem; border:0; border-bottom:2px solid var(--cat); border-radius:0; background:transparent; padding:0 2px}`. Then delete the duplicated `#datebig` ("26-06-2026" in the side column), because the input *becomes* the big date.

### 7. time-in-the-market: a static curve with a dot
*What you see:* the toy chart (`#c-prob`) is a smooth declining curve with an orange dot that slides along it. Dragging the slider moves the dot a few pixels, which is the whole interaction. The side column stacks **4 KPI tiles** (11 on the page, the most on the site, tied with julefrokost). The `Real / Nominal` segmented control is **accent blue** (`--accent`), not the green finance category colour. The "HOLDING PERIOD" label crowds the subtitle (`#s-prob` has no bottom margin).

Fixes:
- Make the toy show the **distribution for the chosen horizon**: a strip/beeswarm of all 1,752 window returns (`type:'scatter', mode:'markers', marker:{size:3, opacity:.5}`) with losses in `--critical` below a zero line. The probability curve goes into a 120 px inset above it. Dragging the horizon then visibly *compresses the cloud* above zero. That is the "aha", and today it is only implied.
- Side column: keep `#kpi-loss` as hero and collapse the other three into one `.kpi` with a 3-row mini table (`.note` lines). Below the toy, keep at most one KPI row.
- `#m-real[aria-pressed=true], #m-nom[aria-pressed=true]{background:var(--cat);border-color:var(--cat)}`. Or better, adopt the shared `.seg` from shared fix #3.
- `#s-prob{margin-bottom:14px}`.

### 8. danish-mortgage: the story cells are invisible
*What you see:* the heatmap's colour scale is symmetric around the **global** max (`zm` = max |z| over all 23 horizons, ≈1,700k). At the default 5-year horizon the key result ("loans taken in 2021 got burned", −112k) is a barely pink smear. The triangle of missing data takes half the plot area. The dotted "2022 shock" box frames mostly empty space. The page has 8 KPIs and 9 charts, and below the toy it is the densest page on the site.

Fixes:
- Clip the scale to what matters: `const zm = quantile(absValues, .9)` (or a fixed ±400k) with `zmin:-zm, zmax:zm`. Values beyond saturate, so red becomes visible.
- Highlight the selected horizon: add `shapes.push({type:'rect', xref:'paper', x0:0, x1:1, yref:'y', y0:S.h-.5, y1:S.h+.5, line:{color:c.text, width:1.5}, fillcolor:'rgba(0,0,0,0)'})`. The 5-year row is the sentence in the h2, so the eye needs to find it.
- Crop the empty triangle: `yaxis:{range:[.5, 12.5]}` by default, or flip to `xgap:1` and add a light `plot_bgcolor: c.grid` so the "no data yet" triangle reads as intentional hatching, not blank paper.
- Move the "2022 shock" box to a thin band along the top (`y0:.97, y1:1`, `fillcolor: hexA(c.warning,.6)`) with the label. It shouldn't be a dotted cage.
- Cut the KPI row `#k1–#k4` from 4 to 2 tiles.

### Close calls (fix if time allows)
- **kyudo-simulator**: the lede says "the model says the gap in hit rate per arrow is **11 points**", while the toy hides the answer behind "?" and asks you to guess. The hero spoils the game. Change the lede to "Make a guess below; the answer surprises most archers." Also hide the cm axes on the targets (`xaxis:{visible:false}, yaxis:{visible:false, scaleanchor:'x'}`) and enlarge the mato to fill the plot.
- **christmas-hot100**: the kicker reads "Free choice" on a Christmas-filed, red page. On a phone the three dashed-line annotations ("1963…", "Dec 1998…", "2018…") overprint each other: stagger them with `yshift: [0, 14, 28]` or put them in the legend.
- **christmas-trade-balance**: plain grouped bars for a "pack the sleigh" toy. A single diverging net bar per good (export − import, green right / red left) with the sleigh total as a running stacked bar would match the metaphor.
- **cape-valuation (mobile)** and **pakkeleg-simulator (mobile)**: the legend sits on top of data. Apply shared fix #4 (`legend.y:1.02, yanchor:'bottom'`, narrow-screen font).

---

## 3. Five shared-theme improvements (lift all 30 pages at once)

### Shared 1: Pull the toy into the first screen (hero compression + balanced h1)
Today the toy starts at 436–607 px. This change puts the toy top at about 300–340 px on a 1280×1000 screen and about 380 px on a phone. It also kills the one-word h1 orphans.

```css
/* assets/theme.css — replace the .hero / h1 / .question rules */
h1 { font-size: clamp(2.1rem, 4.4vw, 3.3rem); text-wrap: balance; max-width: 20ch; }
.hero { margin: 14px 0 18px; max-width: none; }
.hero .kicker { margin-bottom: 10px; }
.question { font-family: var(--display); font-style: italic; font-size: 1.02rem; line-height: 1.45;
  letter-spacing: 0; color: var(--text-secondary); margin: 0 0 6px; max-width: 62ch; text-wrap: pretty; }
.hero p.lede { font-size: 1.06rem; max-width: 62ch; margin: 0; text-wrap: pretty; }
.toy { margin-top: 20px; }
@media (min-width: 1080px) {
  .hero { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); column-gap: 44px; align-items: end; }
  .hero > .kicker { grid-column: 1 / -1; }
  .hero > h1 { grid-column: 1; grid-row: 2 / span 2; margin: 0; }
  .hero > .question { grid-column: 2; grid-row: 2; align-self: end; }
  .hero > .lede { grid-column: 2; grid-row: 3; }
}
@media (max-width: 700px) { .hero .question { display: none; } } /* phones: lede only */
```
The mono `.question` paragraph (160–290 chars of 11 px JetBrains) is the least-read text on every page. Restyling it as an italic serif dek turns it into a real typographic layer. Authors should also cap it at about 120 chars.

### Shared 2: Fix dark-mode emphasis surfaces and toy lift
`.kpi.hero-kpi` and `.answer` use `var(--ink)` as their background, so in dark mode they flip to cream slabs, the brightest pixels on the page. Use tokens instead:

```css
/* add to :root */
--emph-bg: var(--ink); --emph-fg: var(--bg); --emph-muted: color-mix(in srgb, var(--bg) 70%, transparent); --emph-border: var(--ink);
/* add to BOTH dark blocks (the prefers-color-scheme one and :root[data-theme="dark"]) */
--emph-bg: color-mix(in srgb, var(--cat) 14%, #1f1d1a); --emph-fg: #f3efe6; --emph-muted: #a39d92;
--emph-border: color-mix(in srgb, var(--cat) 45%, #34312c);
--lift: 0 0 0 1px rgba(255,255,255,.05), 0 24px 48px -24px rgba(0,0,0,.9);

/* then */
.kpi.hero-kpi { background: var(--emph-bg); color: var(--emph-fg); border-color: var(--emph-border); }
.kpi.hero-kpi .label, .kpi.hero-kpi .note { color: var(--emph-muted); }
.kpi.hero-kpi .value { color: var(--emph-fg); }
.answer { background: var(--emph-bg); color: var(--emph-fg); border: 1px solid var(--emph-border); }
.answer .q { color: var(--emph-muted); }
.answer h2, .answer p strong { color: var(--emph-fg); }
.answer p { color: color-mix(in srgb, var(--emph-fg) 82%, transparent); }
:root[data-theme="dark"] .toy { border-color: color-mix(in srgb, var(--cat) 30%, var(--border)); }
@media (prefers-color-scheme: dark) { :root:where(:not([data-theme="light"])) .toy { border-color: color-mix(in srgb, var(--cat) 30%, var(--border)); } }
```
Note that `--cat` is set on `body`, so `--emph-*` must be resolved on `body` too. Either put the dark `--emph-bg` / `--emph-border` lines in the `body[data-cat]` dark rules, or declare them on `body` instead of `:root`. Light mode stays exactly as it is.

### Shared 3: Promote the toy layout primitives into theme.css
`.toy-grid` exists in 15 variants (side column 250/260/270/300 px), `.verdict` in 8, and every page hand-rolls segmented buttons. Canonicalise them so pages delete their local copies:

```css
.toy-grid { display: grid; grid-template-columns: minmax(0, 1fr) 272px; gap: 24px; align-items: start; margin-top: 14px; }
.toy-side { display: flex; flex-direction: column; gap: 12px; position: sticky; top: 72px; }
.verdict { font-family: var(--display); font-style: italic; font-size: 1.05rem; line-height: 1.4; color: var(--text-secondary); margin: 0; min-height: 2.8em; }
.verdict b, .verdict strong { font-style: normal; color: var(--text-primary); }
@media (max-width: 860px) { .toy-grid { grid-template-columns: minmax(0, 1fr); } .toy-side { position: static; } }

/* One segmented control for every toggle on the site */
.seg { display: inline-flex; padding: 3px; gap: 2px; background: var(--surface-2); border-radius: 999px; }
.seg > button { border: 0; background: transparent; padding: 5px 12px; font-size: .85rem; }
.seg > button[aria-pressed="true"] { background: var(--surface-1); color: var(--text-primary); font-weight: 600;
  box-shadow: 0 1px 3px rgba(0,0,0,.12), inset 0 -2px 0 var(--cat); }
```
This one change fixes the time-in-the-market blue toggle, the coalition "disabled-looking" pills and kyudo's guess buttons, and it makes the KPI column line up across all pages.

### Shared 4: Plotly polish and resize safety in `DS.layout()` (common.js)
The defaults explain most of the label collisions: the legend at `y:1.12` floats into subtitles and annotations, x-gridlines double the clutter, ticks are full-ink, and nothing adapts to phones. Replace the `base` object and add a ResizeObserver:

```js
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
      itemwidth: 30, itemsizing: "constant", bgcolor: "rgba(0,0,0,0)" },
    template: { layout: { annotationdefaults: { font: { size: narrow ? 10 : 11, color: c.text2 } } } }, // defaults live in a template
    hovermode: "closest", bargap: 0.22,
    transition: { duration: 280, easing: "cubic-in-out" },
  };
  return deepMerge(base, extra);
}
// Plotly's `responsive` only listens to window resize; containers also change on details-toggle,
// web-font swap and grid collapse. Resize every plot when its box changes.
if ("ResizeObserver" in window) {
  const ro = new ResizeObserver((es) => es.forEach((e) => { if (e.target._fullLayout) Plotly.Plots.resize(e.target); }));
  new MutationObserver(() => document.querySelectorAll(".js-plotly-plot:not([data-ro])").forEach((el) => { el.dataset.ro = 1; ro.observe(el); }))
    .observe(document.body, { childList: true, subtree: true });
}
```
Also add a `separators` default that matches the page's language (`separators: ",."` for Danish-format pages). Then axis ticks (`0.25`) and bar labels (`1,11`) stop disagreeing on the same chart.

### Shared 5: Invite the first touch (idle nudge + toy entrance)
Nothing on any page says "touch me" except a static label. Add a gentle pulse on the toy's primary control that stops forever on first interaction, plus a one-time rise-in for the toy:

```css
@keyframes nudge { 0%,100% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--cat) 45%, transparent); } 50% { box-shadow: 0 0 0 8px color-mix(in srgb, var(--cat) 0%, transparent); } }
.toy .nudge { animation: nudge 1.6s ease-out 3; }
.toy input[type="range"].nudge::-webkit-slider-thumb { animation: nudge 1.6s ease-out 3; }
@keyframes toyIn { from { opacity: 0; transform: translateY(12px) scale(.99); } to { opacity: 1; transform: none; } }
.toy { animation: toyIn .55s cubic-bezier(.2,.7,.2,1) both .1s; }
.toy::before { transition: transform .2s; }
.toy:hover::before { transform: translateY(-2px) rotate(-2deg); }
@media (prefers-reduced-motion: reduce) { .toy, .toy .nudge, .toy input.nudge::-webkit-slider-thumb { animation: none; } }
```
```js
// common.js, inside DOMContentLoaded
const toy = document.querySelector(".toy");
if (toy && !reduced()) {
  const target = toy.querySelector("button.primary, .controls input[type=range], .controls button");
  let touched = false;
  const stop = () => { touched = true; target && target.classList.remove("nudge"); };
  ["pointerdown", "input", "keydown"].forEach((t) => toy.addEventListener(t, stop, { once: true, capture: true }));
  setTimeout(() => { if (!touched && target) target.classList.add("nudge"); }, 2500);
}
```

---

## 4. Rhythm below the toy (the "dullness" problem, no single fix)

Every page ends with the same stack. Three cheap ways to break it up without changing the system:
1. **One full-bleed feature chart per page.** Add `.card.feature { grid-column: 1 / -1; padding: 28px 32px; } .card.feature .chart { height: 480px; }` and use it for the single most important chart below the toy (global-temperature stripes, white-christmas map, julerally month bars).
2. **Pull-quote break.** Before the answer card, add `.pull { font-family: var(--display); font-size: clamp(1.6rem, 3vw, 2.4rem); line-height: 1.2; max-width: 24ch; margin: 56px 0; } .pull em { color: var(--cat); }`. Use one sentence, the h2 of the answer card.
3. **Collapse method by default.** `.card.method` is 40–60 % of page height on cape-valuation, julebonus-tax, danish-mortgage and white-christmas-odds. Wrap it in `<details class="method-wrap"><summary>Method & data</summary>…</details>` and style the summary like `.section-label`.

KPI discipline: 11 pages have ≥6 KPI tiles (time-in-the-market and julefrokost 11, global-temperature and white-christmas 10). A hard rule of one hero KPI plus at most 3 supporting tiles would remove about 60 tiles site-wide and make the remaining numbers land.
