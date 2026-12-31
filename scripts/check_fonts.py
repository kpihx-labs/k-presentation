#!/usr/bin/env python3
"""Font availability gate: never let Maven Pro silently substitute to Noto Sans.

    uv run python check_fonts.py --fonts Inter,"Maven Pro"
    uv run python check_fonts.py --from-theme theme.py --install-bundled
    uv run python check_fonts.py --pdf build/deck.pdf --strict

Runs `fc-match` for every declared font family. If the resolved family differs
from the requested one, checks the skill's bundled `assets/fonts/` first:
  * `--install-bundled` registers bundled TTF/OTF files in
    `$HOME/.local/share/fonts/k-presentation` and refreshes `fc-cache`,
    then re-verifies;
  * otherwise fails loudly, naming the substituted family (ArialMT / Noto Sans /
    Carlito). `--pdf` additionally scans `pdffonts` output for substitutions.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import subprocess
import sys

BUNDLED = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"
SUBSTITUTES = frozenset(
    {
        "noto sans",
        "arialmt",
        "arial",
        "carlito",
        "liberation sans",
        "dejavu sans",
        "nimbus sans",
        "calibri",
    }
)
_FAMILY = re.compile(
    r'HEAD_FONT\s*=\s*["\']([^"\']+)["\']|'
    r'BODY_FONT\s*=\s*["\']([^"\']+)["\']|'
    r'FONT_(?:SANS|SERIF|MONO|HEAD|BODY)?\s*=\s*["\']([^"\']+)["\']'
)
_TARGET = pathlib.Path.home() / ".local" / "share" / "fonts" / "k-presentation"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fc_match(name: str) -> str:
    out = subprocess.run(
        ["fc-match", "-f", "%{family}", name],
        capture_output=True,
        text=True,
        check=False,
    )
    return out.stdout.strip().split(",")[0].strip()


def bundled_families() -> dict[str, pathlib.Path]:
    found: dict[str, pathlib.Path] = {}
    if not BUNDLED.is_dir():
        return found
    for p in sorted(BUNDLED.iterdir()):
        if p.suffix.lower() not in {".ttf", ".otf"}:
            continue
        out = subprocess.run(
            ["fc-scan", "-f", "%{family}", str(p)],
            capture_output=True,
            text=True,
            check=False,
        )
        for fam in out.stdout.strip().split(","):
            found[norm(fam)] = p
    return found


def install_bundled() -> None:
    _TARGET.mkdir(parents=True, exist_ok=True)
    for p in sorted(BUNDLED.iterdir()):
        if p.suffix.lower() in {".ttf", ".otf"}:
            shutil.copy2(p, _TARGET / p.name)
    subprocess.run(["fc-cache", "-f", str(_TARGET)], check=True, capture_output=True)


def check_one(
    name: str, bundled: dict[str, pathlib.Path], *, do_install: bool
) -> list[str]:
    resolved = fc_match(name)
    if norm(resolved) == norm(name) or norm(name) in norm(resolved):
        print(f"[fonts] OK    {name!r} -> {resolved}")
        return []
    hint = ""
    if norm(name) in bundled:
        if do_install:
            install_bundled()
            resolved2 = fc_match(name)
            if norm(resolved2) == norm(name) or norm(name) in norm(resolved2):
                print(f"[fonts] OK    {name!r} -> {resolved2} (bundled registered)")
                return []
            resolved = resolved2
        else:
            hint = (
                " Bundled font available; run with --install-bundled to "
                "register it in fontconfig."
            )
    print(f"[fonts] FAIL  {name!r} substitutes to {resolved!r}.{hint}")
    return [f"{name!r} -> {resolved!r} (substituted)"]


def check_pdf(pdf: pathlib.Path) -> list[str]:
    out = subprocess.run(
        ["pdffonts", str(pdf)], capture_output=True, text=True, check=True
    ).stdout
    problems = []
    for line in out.splitlines()[2:]:
        parts = line.split()
        if len(parts) < 2:
            continue
        family = parts[0]
        if norm(family) in SUBSTITUTES:
            problems.append(f"{pdf.name}: substituted PDF font {family}")
            print(f"[fonts] FAIL  {pdf.name}: substituted PDF font {family}")
    if not problems:
        print(f"[fonts] OK    {pdf.name}: no substitute fonts in pdffonts")
    return problems


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fonts", default="", help="Comma-separated font families")
    ap.add_argument(
        "--from-theme",
        type=pathlib.Path,
        help="Parse HEAD_FONT/BODY_FONT from theme.py",
    )
    ap.add_argument("--pdf", type=pathlib.Path, help="Also audit pdffonts output")
    ap.add_argument("--install-bundled", action="store_true")
    args = ap.parse_args(argv)

    names = [x.strip() for x in args.fonts.split(",") if x.strip()]
    if args.from_theme:
        text = args.from_theme.read_text(encoding="utf-8")
        names.extend(m for group in _FAMILY.findall(text) for m in group if m)
    if not names:
        from tokens_pptx import get_fonts

        names = list(get_fonts().values())

    bundled = bundled_families()
    problems: list[str] = []
    for name in dict.fromkeys(names):
        problems.extend(check_one(name, bundled, do_install=args.install_bundled))
    if args.pdf:
        problems.extend(check_pdf(args.pdf))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
