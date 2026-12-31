"""Single entry point for the hybrid deck engine - copy into a deck folder.

    uv run python render.py check                 non-relaxable litote + k-ui + font gate
    uv run python render.py figures               build only the PNGs (Engine B)
    uv run python render.py deck-pptx             Engine B (imposed external .pptx template)
    uv run python render.py deck-html             Engine A (default pi-ui HTML deck)
    uv run python render.py pdf --theme light     exact 16:9 PDF from Engine A
    uv run python render.py preview               pptx -> PNG + contact sheets
    uv run python render.py all                   figures + deck-pptx + preview

`engine: pi-ui-html | pptx` is declared in README.md and RULES.md (Phase 0).
`check` NEVER relaxes density caps: see scripts/litote.py for the audited
density_exception protocol (template-bound pptx with a binding institutional
sentence only).
"""

from __future__ import annotations

import argparse
import importlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]

#: Figure modules, in build order. Each must expose `ALL`, a list of
#: zero-argument builders declaring `key = "..."` on their first line.
FIGURE_MODULES: tuple[str, ...] = ("badges", "flows")


def figures(which: tuple[str, ...] = ()) -> None:
    for name in which or FIGURE_MODULES:
        if name not in FIGURE_MODULES:
            raise SystemExit(
                f"unknown figure module {name!r} - pick from {FIGURE_MODULES}"
            )
        module = importlib.import_module(f"figures.{name}")
        for build in module.ALL:
            build()


def check(*, engine: str = "pi-ui-html", allow_density_exception: bool = False) -> int:
    import check_deck_ui
    import deckkit
    import litote
    import slides as slidesmod

    rules = ROOT.parent / "RULES.md"
    all_slides = slidesmod.load(ROOT.parent / "slides")
    problems = litote.check_slides(
        all_slides,
        engine=engine,
        rules_path=rules,
        allow_density_exception=allow_density_exception,
    )
    if engine == "pptx":
        try:
            import deck

            problems.extend(deck.validate(all_slides))
        except (ImportError, AttributeError):
            pass
    problems.extend(check_deck_ui.scan(ROOT.parent, engine))
    talk = [s for s in all_slides if not s.is_annexe]
    print(
        f"[check] {len(talk)} talk slide(s), {len(all_slides) - len(talk)} annexe(s), engine={engine}"
    )
    for s in all_slides:
        flag = "!!" if any(s.path.name in p for p in problems) else "  "
        print(
            f"  {flag} {s.label:>3}  {s.layout:<26} {s.line_count} line(s)  {s.path.name}"
        )
    if problems:
        print("\n[check] problems:")
        for p in problems:
            print("  - " + p)
        return 1
    deckkit.budget(all_slides)
    print("[check] non-relaxable litote + k-ui + font gates satisfied.")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "cmd",
        nargs="?",
        default="all",
        choices=(
            "figures",
            "deck",
            "deck-pptx",
            "deck-html",
            "pdf",
            "preview",
            "check",
            "all",
        ),
    )
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--engine", choices=("pi-ui-html", "pptx"), default="pi-ui-html")
    ap.add_argument("--allow-density-exception", action="store_true")
    ap.add_argument("--theme", choices=("dark", "light"), default="light")
    ap.add_argument("--title", default="pi-ui deck")
    args = ap.parse_args(argv)

    if args.cmd == "check":
        return check(
            engine=args.engine, allow_density_exception=args.allow_density_exception
        )
    if args.cmd in ("figures", "all"):
        figures(tuple(args.rest) if args.cmd == "figures" else ())
    if args.cmd in ("deck-pptx", "deck", "all"):
        import deck

        deck.build()
    if args.cmd in ("deck-html", "all"):
        import build_deck_html

        rc = build_deck_html.build(
            ROOT.parent / "slides",
            ROOT.parent / "dist",
            args.title,
            rules=ROOT.parent / "RULES.md",
            allow_density_exception=args.allow_density_exception,
        )
        if rc:
            return rc
    if args.cmd == "pdf":
        import export_pdf

        export_pdf.export(
            ROOT.parent / "dist" / "index.html",
            ROOT.parent / "build" / "deck.pdf",
            theme=args.theme,
        )
    if args.cmd in ("preview", "all"):
        import preview

        preview.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
