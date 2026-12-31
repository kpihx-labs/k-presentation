#!/usr/bin/env python3
"""Export an Engine A pi-ui HTML deck to an exact 16:9 PDF via Playwright.

    uv run --with playwright python export_pdf.py dist/index.html dist/deck.pdf --theme light
    uv run --with playwright python export_pdf.py dist/index.html dist/deck.pdf --theme dark --slides 5

Width 13.333in x height 7.5in (960 x 540 pt), printBackground, zero margins,
selectable text, deterministic page count = slide count. Waits for
`document.fonts.ready` and one animation frame so self-hosted Inter and the
pi-field settle before capture.
"""

from __future__ import annotations

import argparse
import pathlib
import sys


def export(
    html_path: pathlib.Path,
    pdf_path: pathlib.Path,
    *,
    theme: str = "light",
    slide_count: int | None = None,
) -> pathlib.Path:
    from playwright.sync_api import sync_playwright

    html_path = pathlib.Path(html_path).resolve()
    pdf_path = pathlib.Path(pdf_path).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 900})
        page.emulate_media(media="print", color_scheme=theme)
        page.goto(html_path.as_uri(), wait_until="networkidle")
        page.evaluate(
            "(mode) => document.documentElement.setAttribute('data-theme', mode)", theme
        )
        page.evaluate("() => document.fonts.ready")
        page.evaluate(
            "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
        )
        page.pdf(
            path=str(pdf_path),
            width="13.333in",
            height="7.5in",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            display_header_footer=False,
        )
        browser.close()

    if slide_count is not None:
        import subprocess

        info = subprocess.run(
            ["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True
        ).stdout
        for line in info.splitlines():
            if line.startswith("Pages:"):
                pages = int(line.split(":", 1)[1].strip())
                if pages != slide_count:
                    raise SystemExit(
                        f"[export_pdf] page count {pages} != slide count {slide_count}"
                    )
                break
    print(f"[export_pdf] {pdf_path} (theme={theme})")
    return pdf_path


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", type=pathlib.Path)
    ap.add_argument("pdf", type=pathlib.Path)
    ap.add_argument("--theme", choices=("dark", "light"), default="light")
    ap.add_argument("--slides", type=int, default=None)
    args = ap.parse_args(argv)
    export(args.html, args.pdf, theme=args.theme, slide_count=args.slides)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
