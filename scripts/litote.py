"""Non-relaxable litote gate shared by Engine A (pi-ui-html) and Engine B (pptx).

k-ui Law 1: 1 heading + 1 short line per card or block, 1-2 focal points per
slide, secondary detail revealed on hover/focus/click (Engine A) or moved to
speaker notes (Engine B). The X directive states it as "fewer than six lines
and fewer than six words per line".

This gate is LOCKED. A deck's `render.py check` cannot pass cap overrides to
soften it: `deckkit.validate` rejects any such keyword with a fatal error.
The only escape hatch is an explicit, audited `density_exception` declared in
`RULES.md` AND enabled with `--allow-density-exception` on a template-bound
`pptx` deck. It prints a loud banner on every check/build.

Every projected layout is covered: title, top_image_cards, columns, split,
video, figure (caption), tables, and all front-matter card/KPI fields.
Annexes (`A*.md`) and `## Notes` are reference material, not projected.
"""

from __future__ import annotations

import pathlib
import re

LOCKED_CAPS: dict[str, int] = {
    "max_words_per_line": 6,
    "max_lines_single": 6,
    "max_lines_per_block": 5,
    "max_bullets_per_slide": 6,
    "max_words_per_slide": 36,  # 6 lines x 6 words, body only; title <= 6 words
    "max_focal_points": 2,
    "max_level": 1,
}

FORBIDDEN_OVERRIDES = frozenset(LOCKED_CAPS)

#: Front-matter keys whose text is projected on the slide (cards, KPI bands, etc.).
PROJECTED_META_KEYS = (
    "subtitle",
    "quote",
    "caption",
    "outcome",
    "takeaway",
    "kicker",
    "footer_text",
)
CARD_META_KEYS = ("cards", "kpis", "stats", "top_image_cards", "metrics", "pillars")

_MARKUP = re.compile(r"\*\*|__|\*")
_EXCEPTION_RE = re.compile(
    r"^\s*density_exception\s*:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE
)


def words(text: str) -> list[str]:
    return _MARKUP.sub("", str(text)).split()


def _flatten(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple)):
        out: list[str] = []
        for item in value:
            out.extend(_flatten(item))
        return out
    if isinstance(value, dict):
        out: list[str] = []
        for k, v in value.items():
            out.append(str(k))
            out.extend(_flatten(v))
        return out
    return [str(value)]


def projected_cells(slide) -> list[tuple[str, str]]:
    """All projected text cells as `(origin, text)` pairs. Notes excluded."""
    cells: list[tuple[str, str]] = []
    for key in PROJECTED_META_KEYS:
        val = slide.meta.get(key)
        for item in _flatten(val):
            if item.strip():
                cells.append((key, item.strip()))
    for key in CARD_META_KEYS:
        val = slide.meta.get(key)
        if not val:
            continue
        for item in _flatten(val):
            if item.strip():
                cells.append((f"card:{key}", item.strip()))
    for sec in slide.sections:
        if sec.name:
            cells.append(("##", sec.name))
        for line in sec.lines:
            if line.strip():
                cells.append(("line", line.strip()))
        for b in sec.bullets:
            for cell in b.cells:
                if cell.strip():
                    cells.append(("bullet", cell.strip()))
    return cells


def count_focal_points(slide) -> int:
    """Cards + named blocks + quote + cover title (capped idea by idea)."""
    n = len([s for s in slide.sections if s.name])
    for key in CARD_META_KEYS:
        val = slide.meta.get(key)
        if isinstance(val, (list, tuple)):
            n += len(val)
        elif isinstance(val, dict):
            n += len(val)
        elif isinstance(val, str) and val.strip():
            n += 1
    if slide.meta.get("quote"):
        n += 1
    if slide.meta.get("title"):
        n += 1
    return n


def read_density_exception(rules_path: pathlib.Path | str | None) -> str | None:
    """Return the quoted binding sentence from RULES.md, or None."""
    if not rules_path:
        return None
    p = pathlib.Path(rules_path)
    if not p.is_file():
        return None
    m = _EXCEPTION_RE.search(p.read_text(encoding="utf-8"))
    return m.group(1).strip() if m else None


def check_slides(
    all_slides,
    *,
    engine: str = "pi-ui-html",
    rules_path: pathlib.Path | str | None = None,
    allow_density_exception: bool = False,
    caps: dict[str, int] | None = None,
) -> list[str]:
    """Return a list of actionable litote violations.

    `caps` may ONLY relax values when an audited density exception is active;
    otherwise any non-locked value raises SystemExit immediately.
    """
    effective = dict(LOCKED_CAPS)
    exception = None
    if caps:
        for key, value in caps.items():
            if key not in LOCKED_CAPS:
                raise SystemExit(f"[litote] unknown cap {key!r}")
            if value > LOCKED_CAPS[key]:
                if not (allow_density_exception and engine == "pptx"):
                    raise SystemExit(
                        f"[litote] NON-RELAXABLE CAP: {key} cannot be raised from "
                        f"{LOCKED_CAPS[key]} to {value}. Remove the override from "
                        "render.py / deckkit.validate and apply litote (<=6 words "
                        "per line, <=6 projected lines, <=2 focal points). For a "
                        "binding institutional rule only: declare "
                        "`density_exception: <quoted binding sentence>` in "
                        "RULES.md and run check with --allow-density-exception."
                    )
                exception = read_density_exception(rules_path)
                if not exception:
                    raise SystemExit(
                        "[litote] DENSITY EXCEPTION REQUESTED WITHOUT RULES.md: "
                        "add `density_exception: <quoted binding sentence>` to "
                        "RULES.md before using --allow-density-exception."
                    )
                effective[key] = value
        print(
            f"[check] DENSITY EXCEPTION ACTIVE (engine={engine}): "
            f"RULES.md quotes: {exception!r}. Caps: {effective}"
        )
    elif allow_density_exception:
        # Flag is present but no cap override is requested: nothing is relaxed.
        pass

    problems: list[str] = []
    for s in all_slides:
        if getattr(s, "is_annexe", False):
            continue
        name = s.path.name
        title_words = words(s.title)
        if len(title_words) > effective["max_words_per_line"]:
            problems.append(
                f"{name}: title has {len(title_words)} words "
                f"(cap {effective['max_words_per_line']})."
            )

        cells = projected_cells(s)
        body_lines = 0
        body_words = 0
        for origin, text in cells:
            n = len(words(text))
            if origin == "##" and n > effective["max_words_per_line"]:
                problems.append(
                    f"{name}: block heading “{text[:44]}” has {n} words "
                    f"(cap {effective['max_words_per_line']})."
                )
            if n > effective["max_words_per_line"]:
                problems.append(
                    f"{name}: {origin} “{text[:44]}” has {n} words "
                    f"(cap {effective['max_words_per_line']})."
                )
            if origin != "##":
                body_lines += 1
                body_words += n

        bullets = sum(len(sec.bullets) for sec in s.sections)
        if bullets > effective["max_bullets_per_slide"]:
            problems.append(
                f"{name}: {bullets} bullets (cap {effective['max_bullets_per_slide']})."
            )
        if body_lines > effective["max_lines_single"]:
            problems.append(
                f"{name}: {body_lines} projected lines "
                f"(cap {effective['max_lines_single']})."
            )
        if body_words > effective["max_words_per_slide"]:
            problems.append(
                f"{name}: {body_words} projected body words "
                f"(cap {effective['max_words_per_slide']})."
            )
        for sec in s.columns if hasattr(s, "columns") else []:
            n = len(sec.bullets) + 1
            if n > effective["max_lines_per_block"]:
                problems.append(
                    f"{name}: block “{sec.name}” has {n} lines "
                    f"(cap {effective['max_lines_per_block']})."
                )
        focal = count_focal_points(s)
        if focal > effective["max_focal_points"]:
            problems.append(
                f"{name}: {focal} focal points (cap {effective['max_focal_points']}); "
                "use .k-reveal (Engine A) or move detail to ## Notes (Engine B)."
            )
        if s.depth > effective["max_level"]:
            problems.append(
                f"{name}: bullet depth {s.depth} > {effective['max_level']}."
            )
    return problems
