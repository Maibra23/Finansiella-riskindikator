# KRI Kontrollpanel, UX/UI design system

How the dashboard is built and styled: the structure from the 2026-11
modernization (`UX_UI_MODERNIZATION_PLAN.md`) with the Riskatlas look of v1.0.0. This is the reference for changing the UI:
where each thing lives, which token to use, and which rule a new component must
follow.

| Concern | Location |
|---|---|
| Router, page registry | `app/main.py` |
| Pages (views) | `app/views/*.py` |
| Shell: sidebar, page header, footer | `app/ui/shell.py` |
| Components: KPI, card header, risk badge, kommun summary | `app/ui/components.py` |
| Number formatting | `app/formatting.py` |
| Data access (cached) | `app/data.py` |
| Charts (ECharts option builders) | `app/components/charts.py` |
| Map (Folium) | `app/components/sweden_choropleth.py` |
| Start page map (Riskatlas) | `app/components/riskatlas/` (Python, HTML, CSS, JS, outlines) and `app/styles/atlas_css.py` |
| Landing visuals | `app/components/landing_visuals.py` |
| Remaining CSS, landing HTML helpers, ECharts base | `app/styles/theme.py` |
| Native theme | `.streamlit/config.toml` |
| Fonts (Archivo, Archivo Narrow, OFL) | `app/static/fonts/` |
| Tokens and labels | `src/config.py` (`COLORS`, `INDICATOR_COLORS`, `SPACING`, `RADIUS`, `SWEDISH_LABELS`) |

---

## 1. Positioning and principles

A statistical publication, made interactive: numbers with provenance for
municipal finance officers, analysts, journalists and researchers. White
sheets on a slate ground: the ground belongs to the map, the sheets to the numbers.

1. **Numbers first, decoration last.** No gradients, no tag chips, no hover lift on static content.
2. **One meaning per colour.** Blue, sand and orange mean Låg, Medel and Hög, and a change toward lower or higher risk. Indicators have their own palette. Ink and slate are structure and selection.
3. **Say it, don't only colour it.** Every coloured state also has text, a sign or an icon.
4. **Provenance at the point of use.** Each card explains itself in an "Om" popover in its header.
5. **Same control, same place.** The year lives in the sidebar; a page-specific filter lives at the top of its page.
6. **Swedish numeric typography.** Decimal comma, narrow no-break space (U+202F) for thousands, ASCII hyphen with spaces for ranges ("3 - 9"), "73 av 290" for counts, tabular figures.

---

## 2. Application shell

### 2.1 Router (`app/main.py`)

`apply_streamlit_theme()` → `st.navigation(PAGES, position="hidden")` →
`load_kri_data()` → `render_sidebar()` → `page.run()`.

| Page | File | URL | Sidebar section |
|---|---|---|---|
| Startsida | `views/startsida.py` | `/` | Översikt |
| Riksöversikt | `views/riksoversikt.py` | `/riksoversikt` | Översikt |
| Kommunanalys | `views/kommunanalys.py` | `/kommunanalys` | Kommun |
| Riskdekomposition | `views/riskdekomposition.py` | `/riskdekomposition` | Kommun |
| Källor och metod | `views/kallor.py` | `/kallor` | Metod |

**Why `app/views/` and not `app/pages/`:** a folder named `pages/` next to the
entry script switches Streamlit into its legacy multipage mode. In that mode a
deep link such as `/riksoversikt` can run the page without the router on a
fresh server, so the page has no sidebar and no year. Never recreate an
`app/pages/` folder. `tests/test_app_smoke.py::test_every_page_runs_through_the_router` guards this.

Pages render after the shell, so heavy imports (ECharts, Folium, scikit-learn)
at the top of a view never delay the branded shell on a cold first visit.

### 2.2 Sidebar (`render_sidebar`)

Brand block → sections ÖVERSIKT / KOMMUN / METOD with `st.page_link(Page)` →
"Analysår" pills → footer ("Källa: SCB, Arbetsförmedlingen via Kolada · Data
2010 - 2024 · KRI v1.0").

The sidebar uses Streamlit's own collapse and expand controls (the expand button
is restyled in ink so it is visible on the slate page). Width is set natively with
`set_page_config(initial_sidebar_state=260)`, which is "auto": expanded on
desktop, collapsed on phones. Never force the width in CSS; that breaks
collapsing. Startsida is full bleed and hides the sidebar in CSS; it still runs
there, because it owns the year.

### 2.3 Shared state

| Key | Owner | Read by | Notes |
|---|---|---|---|
| `ar` | sidebar year pills | router | `required=True`, `bind="query-params"`: the URL carries `?ar=2015`, so views are shareable |
| `selected_year` | router (from `ar`) | every view | always an `int` |
| `selected_risks` | Riksöversikt filter (`rv_risk_filter`, `persist_state="session"`) | Riksöversikt | empty list = all |
| `selected_municipality` | Kommunanalys and Riskdekomposition selectors, Riskatlas | both pages | shared in both directions; pinning a municipality on the map sets it too |
| `atlas_pinned` | Startsida | Riskatlas | municipality name locked on the map; empty when the card is closed |
| `kri_df` | router | legacy readers | kept for backward compatibility |

### 2.4 Page header and footer

`render_page_header(eyebrow, title, subtitle, meta_value, meta_label="Analysår")`
renders the page's only `h1`. Eyebrows come from a fixed set: "Översikt",
"Kommun", "Metod". Källor uses `meta_label="Analysperiod"`.

`render_footer(first_year, last_year)` closes every page with the source line.

### 2.5 Riskatlas (Startsida)

A `st.components.v2` component without an iframe. All years are sent once, so the
year slider recolours the map in the browser. Python hears about three events: the
year when the slider is released (`ar`), the municipality that is pinned
(`kommun`) and the button that opens Kommunanalys (`oppna`).

- The fact card shows class, rank with interval, the five contributions on a fixed
  scale (`CONTRIBUTION_SCALES`), the raw values and, when one exists, a
  municipality with nearly the same debt in the opposite class.
- The map is a pointer shortcut. The search field (Ctrl K) reaches every
  municipality by keyboard, and the slider takes arrow keys.
- Up to 900 px the map, the slider and the card stack, and choosing a municipality
  scrolls its card into view.
- `atlas.css` holds no colours. It reads variables that `riskatlas/__init__.py`
  fills from `COLORS`.
- The component lives in a shadow DOM: Playwright locators reach into it,
  `document.querySelector` does not.

---

## 3. Tokens

### 3.1 Colours (`COLORS`, mirrored in `.streamlit/config.toml`)

| Token | Value | Use | Contrast on white |
|---|---|---|---|
| `primary` / `text_primary` | `#172033` | ink: headings, body, primary buttons, focus ring | 16.3 |
| `primary_hover` | `#2B3650` | hover on ink surfaces | 12.0 |
| `secondary` / `text_secondary` | `#475066` | supporting text, captions | 8.1 |
| `text_tertiary` / `accent_text` | `#5B6272` | eyebrows, micro labels | 6.1 |
| `accent` | `#8792A2` | rules and markers; text only on dark | non-text |
| `bg` / `card_bg` / `surface_muted` / `hover` | `#FFFFFF` / `#FFFFFF` / `#F1F3F6` / `#F7F8FA` | surfaces | |
| `border` / `border_strong` / `grid` | `#E3E6EB` / `#C9CFD8` / `#E5E7EB` | card borders / control borders / chart grid | |
| `slate` / `sidebar` / `panel` / `panel_border` | `#262C34` / `#1D222A` / `#323943` / `#59616D` | page ground, sidebar, controls on dark | |
| `on_slate` / `on_slate_muted` | `#FFFFFF` / `#C9D0DA` | text on dark (14.1 / 9.1 on slate) | |

Each risk class has three tokens, because one value cannot be bright on slate and
readable as text on white:

| Class | Fill: maps, charts | Text on white | Badge, white text on top |
|---|---|---|---|
| Låg (`low_risk*`) | `#4F8CC9` | `_text` `#1F5B87` (7.2) | `_badge` `#2C6FA3` (5.4) |
| Medel (`medium_risk*`) | `#B9AE8E` | `_text` `#6B6242` (6.1) | `_badge` `#6B6242` (6.1) |
| Hög (`high_risk*`) | `#D9603A` | `_text` `#9A3A22` (7.0) | `_badge` `#B4472C` (5.4) |

The fills have at least 3:1 on slate. The sand fill is only 2.2:1 on white, so
Medel histogram bars there carry an outline. The Folium map on Riksöversikt uses the
continuous `DIVERGING_SCALE` in the same three hues.

Existing keys are never removed or renamed (`report_gen` and tests read them).
No raw hex in pages, components or the PDF report: use the tokens.
`tests/test_design_tokens.py` checks this, the contrasts and that
`.streamlit/config.toml` mirrors the values.

### 3.2 Indicator palette (`INDICATOR_COLORS`)

| Indicator | Colour |
|---|---|
| Skuld per capita (`debt`) | `#182479` |
| Öppet arbetslösa (`unemployment`) | `#9C7094` |
| Försörjningskvot (`dependency_ratio`) | `#516B4F` |
| Befolkningstillväxt (`population_growth`) | `#741857` |
| Skattekraft (`tax_base`) | `#3C300D` |

Chosen so every pair, and every indicator against every risk class, stays apart
(CIE76 ΔE ≥ 19) under simulated deuteranopia, protanopia and tritanopia, and every
colour has at least 3:1 contrast on white. `tests/test_design_tokens.py` runs the
check.

### 3.3 Typography

Archivo, with Archivo Narrow for micro labels. Both are served by the app itself
(`app/static/fonts/`, OFL); no external font request. Numbers use the
same sans with `font-variant-numeric: tabular-nums`. Monospace only for code
on Källor.

| Role | Size / weight |
|---|---|
| Page title (h1) | 34 / 800 (26 below 640 px) |
| Card title | 15 / 700 |
| Body | 15 / 400 |
| Caption, help | 13 / 400, `text_secondary` |
| Micro label (KPI label, table header, eyebrow) | 12 / 600, Archivo Narrow, uppercase |
| KPI value | `metricValueFontSize` 1.75rem / 700 |

### 3.4 Spacing, radius, focus

`SPACING` 4 · 8 · 12 · 16 · 24 · 32 · 48 px. `RADIUS` 2 px everywhere
(`baseRadius`). Cards have a 1 px border and no shadow. Every
focusable element shows a 2 px ink outline with 2 px offset, white on dark surfaces.

---

## 4. Components (`app/ui/components.py`)

### 4.1 `kpi(label, value, *, delta, better_when, help, period_label, spark)`

A bordered `st.metric`. **Delta rule, product-wide:**

- the arrow shows the sign of the change (▲ increase, ▼ decrease);
- the colour shows desirability: `better_when="lower"` (KRI, skuld, arbetslöshet,
  försörjningskvot, högriskantal) → orange on increase; `"higher"` (skattekraft,
  befolkning, **rang**, because rang 1 is the most vulnerable) → blue on increase;
- `delta=None` (no previous year) and "Oförändrat" show grey without an arrow;
- `period_label` says what is compared ("mot 2023", "mot 2023, samma urval");
- delta text carries its unit: `+0,05`, `-2 platser`, `-42 kr`, `+0,5 p.e.`, `+13,2 %`.

Use `indicator_delta(current, previous, nd=, unit=)` to build the text.
`help` is reachable by mouse, keyboard and touch. `spark` adds the 15-year line.

### 4.2 `card_header(title, subtitle, help_md=None)`

Title and subtitle; with `help_md` an "Om" popover on the right holds the
explanation that used to sit in a stack of expanders.

### 4.3 `risk_badge(risk_class)` and `render_kommun_summary(row, sens_row, n_total)`

Badge: solid `_badge` fill, white text, the words "Hög risk" / "Medel risk" /
"Låg risk". Never white text on the map fills. The summary line is
`badge · KRI 1,07 · Rang 6 av 290 · Osäkerhet 3 - 9` (uncertainty only when
the sensitivity layer exists).

### 4.4 Tables

Top 15 on Riksöversikt: HTML `.kri-table` with risk badges. Data tables:
`st.dataframe` with a pandas Styler for Swedish formats and best/worst tints,
`column_config` for help and pinning, `alt` text for screen readers, and a
caption legend ("Orange = sämsta värdet i kolumnen, blått = bästa").

### 4.5 Exports

`st.download_button(on_click="ignore")`, so a download never reruns the page.
The PDF passes a callable (`lambda: cached_pdf(year)`): it is generated on
click, once per year per server (`app/data.cached_pdf`). CSV keeps Swedish Excel
conventions: `;` separator, `,` decimal, UTF-8 with BOM. The PDF takes its colours
from `COLORS`, so a class looks the same in the report as in the app. It has a cover
and one page per chapter; `tests/test_report.py` guards the page count.

### 4.6 States

| State | Pattern |
|---|---|
| Loading | `st.cache_data(show_spinner="Laddar data...")` |
| Empty filter | `st.info("Inga kommuner matchar filtret. ...")`, rest of page skipped |
| Missing sensitivity layer | no uncertainty column, sentence or interval; no message (degrades silently) |
| Missing GeoJSON | `st.warning` in the map card, rest of page works |
| Missing results file | `st.error` with the pipeline command, `st.stop()` |
| Peer calculation failure | `st.warning` in Swedish, exception logged, no traceback shown |

---

## 5. Formatting (`app/formatting.py`)

`fmt_decimal(v, nd)` · `fmt_int(v)` · `fmt_signed(v, nd)` · `fmt_pct(v, nd)` ·
`fmt_pp(v, nd)` · `fmt_kr(v)` · `fmt_count_of(n, total)` · `fmt_range(a, b)` ·
`fmt_range_decimal(a, b, nd)`. Pure functions; `None`/NaN render "Saknas";
`-0,00` never appears. Chart tooltips and axes use the matching JavaScript helper
`_JS_FMT` in `charts.py`.

---

## 6. Charts (`app/components/charts.py`)

- Base options from `theme.get_echarts_base_options()`: `aria.enabled` (ECharts
  writes a text description for screen readers), 250 ms animation, sans font.
- Risk zones always come from `RiskScale` built on the **unfiltered** year
  (`for_year`) or the whole period (`pooled`), so chart colours match `risk_class`.
- Annual lines are straight (`smooth: False`): smoothing would imply values between years.
- Contribution bars: colour by sign (orange raises risk, blue lowers it), an ink zero line, a fixed
  scale (`CONTRIBUTION_SCALES`) so municipalities are comparable, and a signed value label.
- Comparison bars: `INDICATOR_COLORS`, the same colour for an indicator everywhere.
- Histogram tooltip denominators are the number of kommuner actually plotted.

The map (`sweden_choropleth.py`) builds its colour scale from the whole year.
With a risk filter, kommuner outside it are drawn light grey with "Ej i urvalet"
in the tooltip. Known limitation: the branca legend ticks use a decimal point.

---

## 7. Copy rules

All user-facing text is Swedish (`scripts/verify_swedish_ui.py` enforces it,
including no en/em dashes, no "x till y" between numbers and no "a / b" counts).
Streamlit icon identifiers (`:material/...:`) are exempt. The unemployment
indicator is always "Öppet arbetslösa (% av 18-65 år)": a share of all residents,
not of the labour force.

---

## 8. Testing

| Test | Covers |
|---|---|
| `tests/test_app_smoke.py` | every page renders through the router; sidebar on every page; year persists across pages and via `?ar=`; kommun selection shared; KPI delta signs; empty filter; missing sensitivity layer |
| `tests/test_components.py` | delta rule, chart conventions (aria, no smoothing, sign colours, indicator palette, denominators), map filter keeps the scale |
| `tests/test_design_tokens.py` | contrast, colour vision, theme file mirrors the tokens, no hex in pages or the PDF, contribution scale covers the data |
| `tests/test_formatting.py` | every formatter incl. signed zero, NaN, numpy scalars |
| `scripts/verify_swedish_ui.py` | Swedish-only UI copy |

CI (`.github/workflows/ci.yml`) runs pytest and the copy check on every push and pull
request. Browser checks (Playwright via Edge) are recorded in `docs/ux-modernization-log.md`.
