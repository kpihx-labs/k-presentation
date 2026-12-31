---
name: k-presentation
description: >
  Build slide decks as code with a hybrid engine: one canonical slides/*.md
  narrative and one non-relaxable litote gate feed either Engine A (default:
  native HTML/CSS/JS pi-ui deck with animated pi-field, Lavoisier transitions,
  OS-first Obsidienne/Brume themes and exact 16:9 Playwright PDF) or Engine B
  (python-pptx for imposed external .pptx templates and native editability).
  Use when creating, rebuilding, reviewing, auditing or fixing any slide deck:
  academic defence, technical talk, keynote, demo, narrative or teaching deck.
metadata:
  author: KpihX
  scope: content-authoring
allowed-tools: Bash, Read, Write, Edit
---

# k-presentation - hybrid decks as code

> **Design kernel**: always load `k-ui/SKILL.md` before designing a deck.
> Both engines inherit k-ui Law 1 (litote), Law 2 (zero em-dash), Law 4 (no AI
> cliches), Law 5 (Zero Cherry-Picking + Controlled Thematic Accent Adaptation:
> tint only `--k-accent`, never break the structural form), Law 7 (OS-first
> D1 Obsidienne / L1 Brume), Law 8 (`check_ui.py`) and Iron Law 3 (centralized
> sculptural animated pi motion identity).
> Never ship PII, personal signatures, third-party named decks or secrets.

## Phase 0: choose the engine (before mapping a template)

Declare `engine: pi-ui-html | pptx` in the deck's `README.md` and `RULES.md`.

| Condition | Engine |
|---|---|
| KpihX-owned talk, keynote, technical demo, public lecture, narrative deck; no mandatory external `.pptx` template; design identity and progressive disclosure matter | **A: `pi-ui-html` (default)** |
| Mandatory school/corporate `.pptx` template; reviewer edits text/charts natively in PowerPoint; native editable chart; X directive forbids animation; offline with no browser engine | **B: `pptx`** |

Litote, palette and zero-em-dash apply to **both**. Pi motion (`pi-field`,
Lavoisier transitions) applies to **Engine A only**, and never overrides a
binding no-animation rule (e.g. X soutenance directive).

## The non-relaxable litote gate (P0)

Canonical: `scripts/litote.py`, called by `scripts/deckkit.py::validate` and
`scripts/build_deck_html.py` BEFORE any render. LOCKED caps for every
non-annexe slide:

| Cap | Value |
|---|---|
| Words per projected line | **6** |
| Projected lines / bullets per slide | **6** |
| Lines per `##` block | **5** |
| Projected body words per slide (notes excluded) | **36** |
| Focal points per slide (cards + blocks + title + quote) | **2** |
| Bullet depth | **1** |

Every projected layout is checked: `title`, `top_image_cards`, `columns`,
`split`, `video`, `figure` caption, tables and front-matter card/KPI fields.
`A*.md` annexes and `## Notes` are reference material, not projected.

**No silent relaxation.** Passing `max_words_per_line=14`,
`max_lines_single=7`, etc. to `deckkit.validate` raises a fatal `SystemExit`.
The only escape hatch, for a binding institutional rule on a template-bound
`pptx` deck only, is:

1. `RULES.md` contains `density_exception: <quoted binding sentence>`;
2. check/build is run with `--allow-density-exception`;
3. a loud `[check] DENSITY EXCEPTION ACTIVE` banner prints every time.

Engine A never needs an exception: move detail into `## Notes` or a
`.k-reveal` hidden panel. Run `sh scripts/check-dashes.sh` FIRST (zero
U+2014 / U+2013 / triple-hyphen prose dashes).

## Shared source of truth

One slide = one `slides/NN_name.md` with YAML front-matter (`layout:`,
`title:`, optional `part:`, `quote:`, `caption:`, `figure:`, `image:`),
bullets with 2-space levels, optional `## Named block` columns and
`## Notes` (never projected). Numbers in filenames are sort keys, not page
numbers (`04b_*.md` inserts without renaming).

`scripts/slides.py` parses only. Python places, parses and draws; Python never
writes a sentence into a deck.

## Engine A: native pi-ui deck (default)

Bundled kernel: `assets/pi-deck/` (real vendored copies of k-ui `tokens.css`,
`primitives.css`, `pi-field.js`, `pi-transition.js`, adaptive 2-token SVG
logos, vector shapes, self-hosted Inter). Zero dependency on `~/.agents`.

```bash
uv run python scripts/build_deck_html.py --slides slides --out dist --title "Talk"
uv run --with playwright python scripts/export_pdf.py dist/index.html dist/deck.pdf --theme light --slides N
```

What the runtime (`assets/pi-deck/deck.mjs`) enforces:

- **OS-first themes**: inline head pre-hydration resolves
  `localStorage('pi-ui-theme') || matchMedia('(prefers-color-scheme: dark)')`
  before first paint; live OS listener only when no manual override exists;
  sun/moon toggle persists to `pi-ui-theme`. Never hardcode `data-theme="dark"`.
- **Animated pi-field**: `initPiField` with 4-corner puzzle emergence,
  `data-pi-default="shape:pi"` and `shape:pi` shared in every slide's cycle;
  centered sculptural motifs only, never a wall-to-wall grid wallpaper.
- **Lavoisier slide transitions**: calibrated ~680ms (180ms isotropic veil
  fade, 380ms same-particle morph into `shape:pi`, arrival fade); instant
  bypass on `prefers-reduced-motion` or modifier keys.
- **Litote disclosure**: 1 heading + 1 short line per card; extra lines hidden
  in `.k-reveal` (hover/focus/click or step-wise click).
- **Navigation**: arrows / PageUp / PageDown / Space / Home / End / 1-9,
  `N` notes, `F` fullscreen, `P` print, `#slide-N` deep links, touch swipe.
- **PDF export**: Playwright Chromium, `13.333in x 7.5in` (960 x 540 pt),
  `printBackground`, zero margins, `document.fonts.ready` settle, exact page
  count = slide count, selectable self-hosted Inter text.

Run `python3 <k-ui>/pi-ui/scripts/check_ui.py dist` before finalizing.

## Engine B: python-pptx (imposed templates)

1. **Map the template FIRST**:
   ```bash
   uv run --with python-pptx python scripts/inspect_template.py deck.pptx
   uv run --with python-pptx python scripts/inspect_template.py deck.pptx --slides
   ```
   Placeholder `idx` is not in reading order (pair by coordinates); check
   `marL` on the master. Add hidden cheat sheets with
   `scripts/make_help_slides.py`. Never reproduce a template by hand.
2. **Quote binding rules** in `RULES.md` (`references/rules-soutenance-x.md`
   for X defences) and state which wins on conflict.
3. **Import the deterministic k-ui bridge** (`scripts/tokens_pptx.py` parses
   `assets/pi-deck/vendor/tokens.css`; zero hardcoded palette hex):
   ```python
   from tokens_pptx import get_theme_palette, get_bg_stops, get_hex

   deckkit.set_gradient_background(slide, get_bg_stops("light"))  # L1 Brume
   deckkit.rounded_card(slide, box, get_hex("light", "--k-bg-surface"))
   ```
   `light` (L1 Brume) is the default for talks and defences; `dark`
   (D1 Obsidienne) for technical demos. Cap decorative accents at one, use
   4px / 8px radii only, never `#0B1120`, `#6D28D9`, `#FAFDFB`, `#818CF8`.
4. **Font availability gate** (never let Maven Pro silently substitute):
   ```bash
   uv run python scripts/check_fonts.py --from-theme theme.py --install-bundled
   uv run python scripts/check_fonts.py --pdf build/deck.pdf --strict
   ```
   Fails loudly naming ArialMT / Noto Sans / Carlito substitutions;
   `check_deck_ui.py` wires the same check into `render.py check`.
5. **Validate, render, look**: `uv run python render.py check`, then `all`;
   open every preview PNG. `deckkit.budget()` prints the 140 wpm speaking
   budget from `## Notes` on every build.

Scaffold contract: `uv init --bare`, maintain `pyproject.toml` with
`[tool.uv] package = false` and every imported package, ship a `README.md`,
copy (never symlink) `assets/.gitignore` to the deck root.

## Scripts

| File | Purpose |
|---|---|
| `scripts/litote.py` | LOCKED non-relaxable litote gate + audited exception protocol |
| `scripts/build_deck_html.py` | Engine A builder from `slides/*.md` with litote gate |
| `scripts/export_pdf.py` | Playwright exact 16:9 PDF export |
| `scripts/deckkit.py` | python-pptx primitives, gradient ground, 4/8px cards, `validate` |
| `scripts/tokens_pptx.py` | Deterministic k-ui palette parsed from vendored `tokens.css` |
| `scripts/check_fonts.py` | `fc-match` + `pdffonts` font substitution gate |
| `scripts/check_deck_ui.py` | k-ui palette / cliche / radius / dash / font guard |
| `scripts/slides.py` | Markdown parser (YAML front-matter, bullet levels, notes) |
| `scripts/inspect_template.py` | Map a template's theme, levels, layouts, decorations |
| `scripts/make_help_slides.py` | Generate hidden cheat sheets in a template |
| `scripts/figkit.py` | Matplotlib primitives with inches as data units |
| `scripts/preview.py` | pptx -> PDF -> PNG per slide + contact sheets |
| `scripts/render.py` | Hybrid entry point: `check`, `deck-html`, `deck-pptx`, `pdf`, `all` |
| `scripts/check-dashes.sh` | Real self-contained copy of canonical dash gate |

## Assets & references

`assets/AGENTS.md` documents `templates/Template_X.pptx`, `fonts/`,
`pi-deck/` and the canonical Makefile/.gitignore copies. Heavy generated demo
artifacts and personal/third-party decks are excluded and gitignored, keeping
this public skill lightweight and PII-free.

References: `architecture.md`, `template-first.md`, `typography.md`,
`visual-systems.md`, `design-sources.md`, `ai-tools.md`, `pitfalls.md`,
`rules-soutenance-x.md`, `alternative-mcp-approach.md`, `insights.md`.

## Standard Makefile & `check-dashes`

`assets/Makefile` + `assets/.gitignore` are real copies of the `k-tex`
canonical files (`check` gates `build`; `sh scripts/check-dashes.sh` runs
FIRST). Render rule: `build/*` + `!build/*.pdf` + `!build/*.pptx`. Copy,
never symlink, `.gitignore` into a new deck root.

## Insights Discipline (mandatory)

- Read `$HOME/.agents/skills/k-presentation/references/insights.md` before non-trivial work in this skill domain.
- Update `$HOME/.agents/skills/k-presentation/references/insights.md` at the end of the task with durable lessons (mistakes to avoid, validated fixes, and anti-repeat guidance).
- Keep insights autonomous and evolutionary: add/refine/restructure entries proactively to prevent repeated errors.
