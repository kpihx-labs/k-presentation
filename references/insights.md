# k-presentation Insights

Purpose: autonomous runtime memory for this skill domain, to avoid repeated
mistakes, repeated dead-end searches, and repeated ineffective action
patterns.

## Governance

- Read this file before non-trivial work in this skill domain.
- Update this file at the end of the task whenever a durable insight is
  learned.
- Keep entries concise, actionable, and focused on anti-repeat value.
- Reorganize, merge, or prune stale entries autonomously to keep signal high.
- This file is for lessons learned *while doing the work*  -  a defect
  reproduced on a real render belongs in `pitfalls.md` instead (permanent,
  curated); a retired workflow's lessons belong in
  `alternative-mcp-approach.md` (historical record). Keep the three files
  distinct.

## Insights

- 2026-09-05: `check-dashes.sh` wired as a symlink to the k-tex canonical copy
  (registered in `assets/links.jsonc` as `presentation-check-dashes`)  -  every
  deck project MUST run it FIRST in `make check`; renders rule adopted
  (`build/*` + `!build/*.pptx` + `!build/*.pdf`, renders always committed).
- 2026-12-31 (density gate): `render.py check` in deck repos silently raised
  `deckkit.validate` caps from `5 lines / 6 words` to `6 lines / 14-15 words`
  and excluded `title` and `top_image_cards` from `text_layouts`. Decks passed
  green while projecting 128-151 words and up to 15 words per bullet. Fixed by
  `scripts/litote.py`: LOCKED caps (6 words/line, 6 lines, 6 bullets, 36 body
  words, 2 focal points) covering EVERY projected layout including covers and
  card grids. Overrides now fail loudly; the only escape hatch is
  `density_exception:` in `RULES.md` + `--allow-density-exception` on
  template-bound `pptx` only, with a printed banner.
- 2026-12-31 (font drift): `fc-match "Maven Pro"` resolves to Noto Sans on a
  stock machine, and exported PDFs embedded NotoSans-Bold / ArialMT / Carlito.
  `scripts/check_fonts.py` now gates `fc-match` and `pdffonts`, and
  `--install-bundled` registers `assets/fonts/` in fontconfig before rendering.
  Engine A self-hosts Inter so Playwright PDF embeds Inter deterministically.
- 2026-12-31 (kernel alignment): zero k-ui imports existed across all four
  presentation skills. `scripts/tokens_pptx.py` now parses the vendored
  `assets/pi-deck/vendor/tokens.css` deterministically (no hardcoded hex), and
  `scripts/check_deck_ui.py` blocks `#0B1120` / `#6D28D9` / `#FAFDFB` /
  `#818CF8`, AI-cliche accents, radii > 8px, em-dash and silent cap overrides.
- 2026-12-31 (engine split): default to Engine A (native pi-ui HTML/CSS/JS with
  4-corner pi-field emergence, shared `shape:pi`, Lavoisier 680ms transitions,
  `.k-reveal`, OS-first D1/L1, exact 960x540pt Playwright PDF) for KpihX-owned
  talks; keep Engine B (python-pptx) for imposed external `.pptx` templates or
  required native editability. Both consume the same `slides/*.md` + litote gate.
- 2026-11-01: X2025 formation-humaine soutenances use a 10-minute limit and
  recommend roughly 10 useful slides, unlike the X2024 2A directive's
  15-minute / 12-slide budget. Always bind timing to the supplied directive,
  never to the canonical deck's defaults; update both `TALK_MINUTES` and its
  explanatory docstring.
- 2026-11-01: WhatsApp photo bursts frequently contain duplicates and may omit
  a project that the report discusses. Never label a merely adjacent photo as
  the missing activity. Use an analytical card for the undocumented project
  and reserve photos for events whose identity is visually or textually
  established.
- 2026-11-01: Template metadata survives the visual rebuild. Set PowerPoint
  core properties (`title`, `subject`, `author`, `last_modified_by`) explicitly
  before saving, then confirm the exported PDF with `pdfinfo`; otherwise the
  template designer remains credited in the final deliverable.
- 2026-11-08: Language-course orals (ESP LES 51201) still benefit from the
  Template_X academic pipeline, but timing is clip-aware: speaker-note budgets
  of about 6 min leave room for 2-3 film extracts to reach a 12-15 min slot. Prefer
  course-cited film pairs when choosing among thematic options. Wikimedia
  Commons often 429s; Wikipedia REST summary thumbnails are a more reliable
  fetch path. `check-dashes` also blocks `~` approximate markers in prose
  (`~12-15` fails) - write `12-15` or `about 12-15`.
- 2026-11-08 (continue): After first green build, re-audit image pixel sizes before
  calling the deck finished - Wikipedia fair-use posters are often under 300px and
  look soft on `Liste à puces + photo` banners. Prefer Commons stills at 1000px+
  when available (`Los olvidados` US stills, Silvia Pinal/Viridiana publicity). For
  city themes, give consecutive photo slides distinct images (aerial vs Habana Vieja
  street) instead of recycling one Malecón. Detector uncanny "mixed" on decks is
  usually list/heading structure bias; trust houtini sentence labels more for oral
  notes, and densify notes if speech budget falls under about 5 min without clips.
- 2026-11-08 (UI rewrite): On Template_X, `Liste à puces + photo` is hostile for
  orals: picture placeholder is 13.33×1.92 from y=5.58 to the slide edge and
  overlaps the footer at 6.95. Contain-fit = postage stamp; cover-fit still fights
  portraits/posters and captions collide. Prefer Double bloc / Timeline / authored
  figures. Put chronology early in the spine (never as annexe). Breadcrumbs must
  be chronological (`II · 1929 París`), not one static part label repeated across
  three film slides. Always open every preview PNG before declaring done.
- 2026-11-16 (ESP Cuba, option 2): For comparative film orals, keep history/biography in past and film plot in present (`En la película: … vive/sufre`) to avoid tense drift. Beginner SVC notes (3 short sentences, 1 action cue "Vemos el video: Ns") stay readable. Verify YouTube clips by extracted frames (ffmpeg) before embedding  -  a visually close scene can be the wrong film/episode context. When you replace a learner's manual PPTX, port all edits (order, wording, deletions) back into `slides/*.md` + `scripts/deck.py` (layout labels, KEPT, figure paths, video box ratio) so the next `render all` preserves them; re-run detectors on the final PDF.
- 2026-12-01 (Neural ODE deck): When a matplotlib convergence chart uses a log
  x-axis plus explicit `set_xticklabels`, the automatic log formatter can still
  print overlapping minor labels. Plot against a linear `-log10(dt)` axis and
  label the exact tick positions instead: clean, readable, zero collisions.
- 2026-12-01 (Neural ODE deck): For an animated MP4 whose loop has two phases
  (forward then reverse), the middle-frame poster can land exactly at the
  turnaround and look empty. Offset the loop phase by a quarter cycle so the
  poster shows a mid-sweep state while the animation remains seamless.
- 2026-12-01 (submodule hygiene): The global pre-commit gate requires a
  submodule's HEAD to be an ancestor of `refs/remotes/github/<branch>` or
  `refs/remotes/gitlab/<branch>`; an `origin` remote alone is not enough. When
  no real mirror is reachable, seed those refs from the local bare mirror and
  keep remotes named exactly `github` and `gitlab` rather than bypassing hooks.
- 2026-12-01 (submodule hygiene): After registering a submodule from a bare
  mirror, the ignored `build/figs`, `build/anim` and `build/preview` artifacts
  are absent in the fresh clone. Regenerate them in place; if the rebuild only
  changes timestamp bytes in the tracked PPTX/PDF, restore those two files so
  the working tree stays clean while all deliverable paths exist.
- 2026-12-01 (dash gate): The gate scans tracked markdown, so a user-requested
  title containing an em dash must be rendered with a colon or comma in the
  slide head to pass. Always run the gate before writing the narrative.
