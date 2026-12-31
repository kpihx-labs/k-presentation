#!/usr/bin/env python3
"""Engine A: build a native pi-ui HTML/CSS/JS deck from slides/*.md.

    uv run python build_deck_html.py --slides slides --out dist --title "Talk title"
    uv run python build_deck_html.py --slides slides --out dist --pdf dark

Single canonical narrative (slides/*.md) + non-relaxable litote gate, then a
zero-build-step pi-ui deck consuming k-ui tokens, primitives, animated pi-field
(4-corner emergence + shared shape:pi), Lavoisier slide transitions, .k-reveal
progressive disclosure and OS-first Obsidienne/Brume themes.
"""

from __future__ import annotations

import argparse
import html
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT)]

import litote
import slides as slidesmod


def budget(all_slides, *, words_per_minute: int = 140, talk_minutes: int = 15) -> None:
    talk = [s for s in all_slides if not s.is_annexe]
    words = sum(len(s.notes.split()) for s in talk)
    minutes = words / words_per_minute
    print(
        f"[deck] speaking budget ({words_per_minute} wpm): {words} words, "
        f"~{minutes:.1f} min ({'within' if minutes <= talk_minutes else 'OVER'} "
        f"the {talk_minutes} min limit)."
    )


PI_DECK = ROOT.parent / "assets" / "pi-deck"
_INLINE = re.compile(r"(\*\*.+?\*\*|__.+?__|\*.+?\*)", re.DOTALL)


def inline(text: str) -> str:
    """Escape then render the tiny inline emphasis grammar as HTML."""
    out = []
    for part in _INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(f"<strong>{html.escape(part[2:-2])}</strong>")
        elif part.startswith("__") and part.endswith("__"):
            out.append(
                f'<span style="color:var(--k-accent)">{html.escape(part[2:-2])}</span>'
            )
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"<em>{html.escape(part[1:-1])}</em>")
        else:
            out.append(html.escape(part))
    return "".join(out)


def card_html(sec) -> str:
    """1 heading + 1 short line; remaining lines become .k-reveal detail."""
    lines = [inline(b.text) for b in sec.bullets] + [inline(x) for x in sec.lines]
    heading = lines[0] if lines else html.escape(sec.name or "")
    short = lines[1] if len(lines) > 1 else ""
    detail = lines[2:]
    reveal = ""
    if detail:
        reveal = '<div class="k-reveal" tabindex="0">' + " ".join(detail) + "</div>"
    return (
        '<article class="k-card" tabindex="0">'
        f"<h3>{heading}</h3>"
        + (f"<p>{short}</p>" if short else "")
        + reveal
        + "</article>"
    )


def slide_html(s, out_dir: pathlib.Path) -> str:
    title = html.escape(s.title, quote=True)
    parts = [
        f'<section class="deck-slide" data-title="{title}" '
        f'data-notes="{html.escape(s.notes, quote=True)}">'
    ]

    if s.get("part"):
        parts.append(f'<p class="deck-kicker">{inline(s.get("part"))}</p>')
    if s.title:
        tag = "h1" if s.layout == "title" else "h2"
        parts.append(f"<{tag}>{inline(s.title)}</{tag}>")

    body = s.body
    body_texts = [b.text for b in body.bullets] + list(body.lines)
    if body_texts:
        parts.append(f'<p class="deck-lead">{inline(" ".join(body_texts))}</p>')

    if s.get("quote"):
        parts.append(
            f'<blockquote class="deck-quote">{inline(s.get("quote"))}</blockquote>'
        )

    cards = "".join(card_html(sec) for sec in s.columns)
    if cards:
        parts.append(f'<div class="deck-cards">{cards}</div>')

    src = ""
    if s.image:
        src = s.image
    elif s.figure:
        fig = out_dir / "figures" / f"{s.figure}.png"
        if fig.is_file():
            shutil.copy2(fig, out_dir / "assets" / f"{s.figure}.png")
            src = f"assets/{s.figure}.png"
    if src:
        parts.append(
            f'<figure class="deck-figure"><img src="{html.escape(src, quote=True)}" alt=""></figure>'
        )
    if s.get("caption"):
        parts.append(f'<p class="deck-caption">{inline(s.get("caption"))}</p>')
    for key in ("outcome", "takeaway", "subtitle"):
        if s.get(key):
            parts.append(f'<p class="deck-lead">{inline(s.get(key))}</p>')

    parts.append("</section>")
    return "\n".join(parts)


def build(
    slides_dir: pathlib.Path,
    out_dir: pathlib.Path,
    title: str,
    *,
    rules: pathlib.Path | None = None,
    allow_density_exception: bool = False,
    pdf_theme: str | None = None,
) -> int:
    all_slides = slidesmod.load(slides_dir)
    problems = litote.check_slides(
        all_slides,
        engine="pi-ui-html",
        rules_path=rules,
        allow_density_exception=allow_density_exception,
    )
    if problems:
        print(
            "[litote] NON-RELAXABLE GATE FAILED (pi-ui-html has .k-reveal; "
            "move detail into notes or hidden reveals):"
        )
        for p in problems:
            print("  - " + p)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    for item in PI_DECK.iterdir():
        dst = out_dir / item.name
        if item.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(item, dst)
        else:
            shutil.copy2(item, dst)
    (out_dir / "assets").mkdir(exist_ok=True)

    template = (PI_DECK / "index.template.html").read_text(encoding="utf-8")
    sections = "\n".join(slide_html(s, out_dir) for s in all_slides)
    page = template.replace("__DECK_TITLE__", html.escape(title)).replace(
        "__DECK_SLIDES__", sections
    )
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    budget(all_slides)
    print(f"[deck-html] {len(all_slides)} slide(s) -> {out_dir / 'index.html'}")

    if pdf_theme:
        from export_pdf import export

        export(
            out_dir / "index.html",
            out_dir / "deck.pdf",
            theme=pdf_theme,
            slide_count=len(all_slides),
        )
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slides", type=pathlib.Path, default=pathlib.Path("slides"))
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("dist"))
    ap.add_argument("--title", default="pi-ui deck")
    ap.add_argument("--rules", type=pathlib.Path)
    ap.add_argument("--allow-density-exception", action="store_true")
    ap.add_argument(
        "--pdf",
        choices=("dark", "light"),
        default=None,
        help="Also export 16:9 PDF with forced theme",
    )
    args = ap.parse_args(argv)
    return build(
        args.slides,
        args.out,
        args.title,
        rules=args.rules,
        allow_density_exception=args.allow_density_exception,
        pdf_theme=args.pdf,
    )


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
