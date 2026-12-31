#!/usr/bin/env python3
"""Deterministic k-ui token bridge for python-pptx (Engine B).

Source of truth: assets/pi-deck/vendor/tokens.css (real copy of
k-ui/pi-ui/tokens/tokens.css). Every colour, radius and font is parsed from
CSS custom properties at runtime: ZERO hardcoded palette hex values in this
bridge, and none in generated decks.

    from tokens_pptx import get_theme_palette, get_bg_stops, get_hex
    palette = get_theme_palette("light")   # L1 Brume default for talks
    deckkit.set_gradient_background(slide, get_bg_stops("dark"))  # D1 Obsidienne
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

CSS_PATH = (
    pathlib.Path(__file__).resolve().parent.parent
    / "assets"
    / "pi-deck"
    / "vendor"
    / "tokens.css"
)

# Audited anti-drift sentinels from blue-tinted obsidian / violet AI-cliche decks.
FORBIDDEN_PALETTE_HEX = frozenset({"0B1120", "6D28D9", "FAFDFB", "818CF8"})

_VAR = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", re.IGNORECASE)
_BLOCK = re.compile(r"(?P<sel>[^{}]+)\{(?P<body>[^{}]+)\}")
_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
_LINEAR = re.compile(r"linear-gradient\([^)]*\)")


def load_tokens_css(path: pathlib.Path = CSS_PATH) -> str:
    return pathlib.Path(path).read_text(encoding="utf-8")


def parse_css_tokens(css: str) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for match in _BLOCK.finditer(css):
        sel = " ".join(match.group("sel").split())
        if '[data-theme="dark"]' in sel:
            mode = "dark"
        elif '[data-theme="light"]' in sel:
            mode = "light"
        else:
            continue
        vars_ = {k.strip(): v.strip() for k, v in _VAR.findall(match.group("body"))}
        out.setdefault(mode, {}).update(vars_)
    if set(out) != {"dark", "light"}:
        raise SystemExit(f"[tokens_pptx] expected dark and light themes in {CSS_PATH}")
    return out


def _theme(mode: str) -> dict[str, str]:
    if mode not in ("dark", "light"):
        raise SystemExit(f"[tokens_pptx] mode must be 'dark' or 'light', got {mode!r}")
    return parse_css_tokens(load_tokens_css())[mode]


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    s = hex_color.lstrip("#")
    if len(s) != 6:
        raise SystemExit(f"[tokens_pptx] expected #rrggbb, got {hex_color!r}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def get_hex(mode: str, token: str) -> str:
    return _theme(mode)[token]


def get_rgb(mode: str, token: str) -> tuple[int, int, int]:
    return hex_to_rgb(get_hex(mode, token))


def get_bg_stops(mode: str) -> list[str]:
    """The 4 atmospheric stops of the pi-ui ground gradient, in order."""
    grad = _LINEAR.search(_theme(mode)["--k-bg-gradient"])
    if not grad:
        raise SystemExit("[tokens_pptx] --k-bg-gradient has no linear-gradient()")
    return _HEX.findall(grad.group(0))


def get_theme_palette(mode: str = "light") -> dict[str, tuple[int, int, int]]:
    """RGB tuples compatible with `RGBColor.from_string` / k-ui tokens_pptx API."""
    vars_ = _theme(mode)
    stops = get_bg_stops(mode)
    return {
        "bg_root": hex_to_rgb(vars_["--k-bg-root"]),
        "bg_start": hex_to_rgb(stops[0]),
        "bg_mid": hex_to_rgb(stops[1]),
        "bg_end": hex_to_rgb(stops[-1]),
        "text_primary": hex_to_rgb(vars_["--k-text-primary"]),
        "text_secondary": hex_to_rgb(vars_["--k-text-secondary"]),
        "text_muted": hex_to_rgb(vars_["--k-text-muted"]),
        "accent": hex_to_rgb(vars_["--k-accent"]),
        "pi": tuple(int(x.strip()) for x in vars_["--k-pi-rgb"].split(",")),
    }


def get_geometry() -> dict[str, float]:
    vars_ = _theme("dark")
    return {
        "radius_sm_px": float(vars_["--k-radius-sm"].removesuffix("px")),
        "radius_md_px": float(vars_["--k-radius-md"].removesuffix("px")),
    }


def get_fonts() -> dict[str, str]:
    vars_ = _theme("dark")
    return {
        "sans": re.search(r'"([^"]+)"', vars_["--k-font-sans"]).group(1),
        "mono": re.search(r'"([^"]+)"', vars_["--k-font-mono"]).group(1),
    }


def scan_forbidden(paths: list[pathlib.Path]) -> list[str]:
    """Fail on the audited blue-tinted / AI-cliche hex sentinels."""
    hits: list[str] = []
    for p in paths:
        if not p.is_file() or p.suffix.lower() not in {
            ".py",
            ".html",
            ".css",
            ".md",
            ".tex",
            ".json",
        }:
            continue
        for n, line in enumerate(
            p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1
        ):
            for hx in _HEX.findall(line):
                if hx.lstrip("#").upper() in FORBIDDEN_PALETTE_HEX:
                    hits.append(f"{p}:{n}: forbidden hex #{hx.lstrip('#').upper()}")
    return hits


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--scan",
        nargs="*",
        type=pathlib.Path,
        help="Scan files for forbidden non-k-ui palette sentinels",
    )
    args = ap.parse_args(argv)
    if args.scan is not None:
        hits = scan_forbidden(args.scan)
        for h in hits:
            print("[tokens_pptx] " + h)
        return 1 if hits else 0
    for mode in ("dark", "light"):
        print(
            f"[tokens_pptx] {mode}: stops={get_bg_stops(mode)} "
            f"accent={get_hex(mode, '--k-accent')} "
            f"text={get_hex(mode, '--k-text-primary')}"
        )
    print(f"[tokens_pptx] geometry={get_geometry()} fonts={get_fonts()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
