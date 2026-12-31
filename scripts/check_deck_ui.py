#!/usr/bin/env python3
"""k-ui alignment gate for both deck engines (Engine A HTML and Engine B pptx).

    uv run python check_deck_ui.py <deck_dir> [--engine pi-ui-html|pptx]

Checks:
  * forbidden non-k-ui palette sentinels (#0B1120, #6D28D9, #FAFDFB, #818CF8)
  * AI-cliche accent names (indigo/violet/purple/cyan) in theme/CSS
  * silent litote cap relaxation in render.py / deck.py / deckkit.py
  * radius > 8px in CSS (k-ui locked 4px / 8px scale)
  * em-dash U+2014 in projected markdown / source
  * deterministic k-ui bridge usage (tokens_pptx for pptx, pi-deck vendor for HTML)
  * font availability via check_fonts.py (no silent Maven Pro -> Noto Sans)
"""

from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT)]

import check_fonts
import tokens_pptx

TEXT_EXT = {".py", ".html", ".css", ".md", ".js", ".mjs", ".tex", ".json"}
CODE_EXT = {".py", ".html", ".css", ".js", ".mjs", ".tex"}
IGNORE_DIRS = {".git", "build", "dist", "node_modules", "__pycache__", "vendor"}
#: Guard/bridge sources document the blocklist itself and are exempt from keyword scans.
GUARD_FILES = {
    "check_deck_ui.py",
    "tokens_pptx.py",
    "litote.py",
    "check_fonts.py",
    "deckkit.py",
    "render.py",
}
CLICHE = __import__("re").compile(
    r"\b(?:indigo|violet|purple|cyan)(?:_soft)?\b", __import__("re").IGNORECASE
)
CAP_RELAX = __import__("re").compile(
    r"max_(?:words_per_line|lines_single|lines_per_block|bullets_per_slide|"
    r"words_per_slide|focal_points)\s*=\s*(?:[7-9]|[1-9][0-9])"
)
RADIUS = __import__("re").compile(r"border-radius\s*:\s*(\d+(?:\.\d+)?)px")
FONT_DECL = __import__("re").compile(
    r"(?:HEAD_FONT|BODY_FONT|FONT_SANS|FONT_MONO|FONT_HEAD|FONT_BODY)\s*=\s*[\"']([^\"']+)[\"']"
)


def norm(s: str) -> str:
    return check_fonts.norm(s)


def scan(deck: pathlib.Path, engine: str) -> list[str]:
    problems: list[str] = []
    files = [
        p
        for p in sorted(deck.rglob("*"))
        if p.is_file() and not (set(p.relative_to(deck).parts) & IGNORE_DIRS)
    ]
    problems.extend(
        tokens_pptx.scan_forbidden(
            [
                p
                for p in files
                if p.suffix.lower() in CODE_EXT and p.name not in GUARD_FILES
            ]
        )
    )

    for p in files:
        if p.suffix.lower() not in TEXT_EXT:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        rel = p.relative_to(deck)
        guard = p.name in GUARD_FILES
        if not guard and p.suffix.lower() in CODE_EXT:
            m = CLICHE.search(text)
            if m:
                problems.append(
                    f"{rel}: forbidden AI-cliche accent {m.group(0)!r} (k-ui Law 4)"
                )
        if p.suffix.lower() == ".py" and not guard:
            m = CAP_RELAX.search(text)
            if m:
                problems.append(
                    f"{rel}: silent litote cap relaxation {m.group(0)!r} "
                    "(caps are non-relaxable; see scripts/litote.py)"
                )
        if p.suffix.lower() == ".css":
            for m in RADIUS.finditer(text):
                if float(m.group(1)) > 8:
                    problems.append(
                        f"{rel}: radius {m.group(1)}px > 8px (k-ui locked scale)"
                    )
        if "\u2014" in text and p.suffix.lower() in {".md", ".html", ".py", ".css"}:
            problems.append(f"{rel}: em-dash U+2014 forbidden (k-ui Law 2)")

    # Bridge presence
    if engine == "pptx":
        py_text = "\n".join(
            p.read_text(encoding="utf-8", errors="ignore")
            for p in files
            if p.suffix.lower() == ".py"
        )
        if "tokens_pptx" not in py_text:
            problems.append(
                "pptx deck must import the deterministic tokens_pptx bridge"
            )
    else:
        kernel = next(
            (
                p
                for p in (deck, deck / "assets" / "pi-deck")
                if (p / "deck.mjs").is_file()
                and (p / "vendor" / "tokens.css").is_file()
            ),
            None,
        )
        if kernel is None:
            problems.append(
                "pi-ui-html deck must ship assets/pi-deck vendor copies + deck.mjs"
            )

    # Font availability
    fonts = list(
        dict.fromkeys(
            m
            for p in files
            if p.suffix.lower() == ".py"
            for m in FONT_DECL.findall(p.read_text(encoding="utf-8", errors="ignore"))
        )
    )
    if not fonts:
        fonts = list(tokens_pptx.get_fonts().values())
    bundled = check_fonts.bundled_families()
    token_mono = tokens_pptx.get_fonts()["mono"]
    for name in fonts:
        if name == token_mono:
            if norm(name) != norm(check_fonts.fc_match(name)):
                print(
                    f"[fonts] WARN  optional mono {name!r} falls back to "
                    f"{check_fonts.fc_match(name)!r}"
                )
            continue
        problems.extend(check_fonts.check_one(name, bundled, do_install=False))
    return problems


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("deck", type=pathlib.Path, default=pathlib.Path("."), nargs="?")
    ap.add_argument("--engine", choices=("pi-ui-html", "pptx"), default="pi-ui-html")
    args = ap.parse_args(argv)
    problems = scan(args.deck.resolve(), args.engine)
    if problems:
        print("[check_deck_ui] problems:")
        for p in problems:
            print("  - " + p)
        return 1
    print(f"[check_deck_ui] k-ui alignment verified ({args.engine})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
