# k-presentation assets

Public, generic assets only. Heavy generated demo artifacts, personal photo
albums and third-party decks are excluded and gitignored (see root
`.gitignore`); regenerate any local reference material outside this repo.

| Path | Contents |
|---|---|
| `templates/Template_X.pptx` | Official École polytechnique 16:9 blank template (13.333 x 7.5 in, 36 layouts, 3 hidden official instruction slides, hidden help slides regenerable). Metadata scrubbed. |
| `fonts/` | Self-hosted `MavenPro-*.ttf` and `Roboto-*.ttf` for template-bound reproductions. Register with `python scripts/check_fonts.py --install-bundled` before `libreoffice` export. |
| `pi-deck/` | **Engine A** native HTML/CSS/JS deck kernel: `deck.css`, `deck.mjs`, `index.template.html`, and `vendor/` real copies of k-ui `tokens.css`, `primitives.css`, `pi-field.js`, `pi-transition.js`, adaptive SVG logos, vector shapes and self-hosted Inter. |
| `Makefile`, `.gitignore` | Canonical self-contained copies shared with `k-tex/assets`. |

## Engine A vendor copies (`pi-deck/vendor/`)

Real copies of `k-ui/pi-ui` so a generated deck is publishable standalone with
zero dependency on `~/.agents`. The `tokens.css` file is the single source of
truth for `scripts/tokens_pptx.py` (Engine B) and for the LaTeX/PDF bridges.
The `pi-field.js` engine provides 4-corner puzzle emergence, shared
`shape:pi`, and Lavoisier conservation morphing; `pi-transition.js` provides
the calibrated Lavoisier veil classes and reduced-motion bypass.

## Engine B template (`templates/Template_X.pptx`)

Derived from the official École polytechnique template with content slides
removed. Its three official instruction slides stay in first position with
`show="0"`: present in the file, absent from the running order. They carry the
palette rules, master usage, the five text levels, and the `.potx` recipe.
Keep them; some authors deliberately preserve them at the top of every deck.

The 36 layouts cover covers, sommaires, section dividers, single and double
text blocks, bullets with photo or arms, tables, timelines, image grids, org
charts, macarons and maps. Read the layout inventory on the generated help
slides before inventing anything.

Generate or refresh hidden cheat sheets:

```bash
uv run --with python-pptx python ../scripts/make_help_slides.py templates/Template_X.pptx
uv run --with python-pptx python ../scripts/make_help_slides.py templates/Template_X.pptx \
    -o /var/tmp/visible.pptx --visible
```

`marL=0` on every body level is the norm, which is why
`deckkit.set_bullets` sets indentation itself: see `../references/typography.md`.

## Three ways to start (Engine B)

```python
import deckkit as kit

prs, mode = kit.open_deck(kit.TEMPLATE_X, keep=3)  # keep the 3 official slides
prs, mode = kit.open_deck()  # blank 16:9 canvas, k-ui palette from tokens_pptx
```

With no template you get one usable layout and draw page furniture yourself
from `theme.py` (`kit.chrome`, `kit.title_of`, `kit.footer`,
`kit.set_gradient_background`, `kit.rounded_card`). You are then the design
authority: import the palette from `tokens_pptx` and never hardcode hex values.

## Adding a template

Drop the `.pptx` or `.potx` here, empty it of content, scrub `docProps/core.xml`
of personal names, generate help slides, and record its provenance:

```bash
uv run --with python-pptx python ../scripts/inspect_template.py NewTemplate.pptx
uv run --with python-pptx python ../scripts/make_help_slides.py NewTemplate.pptx
```

Never commit a house template you are not allowed to redistribute.
