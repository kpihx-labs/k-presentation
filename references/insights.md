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
- This file is for lessons learned *while doing the work* — a defect
  reproduced on a real render belongs in `pitfalls.md` instead (permanent,
  curated); a retired workflow's lessons belong in
  `alternative-mcp-approach.md` (historical record). Keep the three files
  distinct.

## Insights

- 2026-09-05: `check-dashes.sh` wired as a symlink to the k-tex canonical copy
  (registered in `assets/links.jsonc` as `presentation-check-dashes`) — every
  deck project MUST run it FIRST in `make check`; renders rule adopted
  (`build/*` + `!build/*.pptx` + `!build/*.pdf`, renders always committed).
- Baseline created 2026-08-25 during the consolidation of this skill onto
  the "decks as code" doctrine (see `SKILL.md` changelog v3.0.0). No
  in-domain execution has happened yet under this doctrine from this
  kernel — the first non-trivial task in this domain should add its actual
  findings here, not this placeholder line.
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
- 2026-11-16 (ESP Cuba, option 2): For comparative film orals, keep history/biography in past and film plot in present (`En la película: … vive/sufre`) to avoid tense drift. Beginner SVC notes (3 short sentences, 1 action cue "Vemos el video: Ns") stay readable. Verify YouTube clips by extracted frames (ffmpeg) before embedding — a visually close scene can be the wrong film/episode context. When you replace a learner's manual PPTX, port all edits (order, wording, deletions) back into `slides/*.md` + `scripts/deck.py` (layout labels, KEPT, figure paths, video box ratio) so the next `render all` preserves them; re-run detectors on the final PDF.
