#!/usr/bin/env python3
"""Render a report and export a deterministic 3:4 social image."""

from __future__ import annotations

import argparse
import pathlib
import sys
import tempfile

from PIL import Image
from playwright.sync_api import sync_playwright


CSS_WIDTH = 1080
CSS_HEIGHT = 1440
DEVICE_SCALE_FACTOR = 2
OUTPUT_WIDTH = 1080
OUTPUT_HEIGHT = 1440


def capture(html_path: pathlib.Path, output_path: pathlib.Path, scroll_y: int) -> None:
    html_uri = html_path.resolve().as_uri()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="html-report-social-") as temp_dir:
        raw_path = pathlib.Path(temp_dir) / "capture-2x.png"

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(
                viewport={"width": CSS_WIDTH, "height": CSS_HEIGHT},
                device_scale_factor=DEVICE_SCALE_FACTOR,
            )
            page.goto(html_uri, wait_until="networkidle", timeout=90_000)
            page.add_style_tag(
                content=(
                    "*, *::before, *::after {"
                    "animation: none !important;"
                    "transition: none !important;"
                    "caret-color: transparent !important;"
                    "}"
                )
            )
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(800)

            if scroll_y:
                page.evaluate("(y) => window.scrollTo(0, y)", scroll_y)
                page.wait_for_timeout(250)

            metrics = page.evaluate(
                """() => ({
                    scrollWidth: document.documentElement.scrollWidth,
                    clientWidth: document.documentElement.clientWidth,
                    scrollY: window.scrollY
                })"""
            )
            if metrics["scrollWidth"] > metrics["clientWidth"] + 2:
                raise RuntimeError(
                    "Report has horizontal overflow: "
                    f"{metrics['scrollWidth']} > {metrics['clientWidth']}"
                )

            page.screenshot(
                path=str(raw_path),
                animations="disabled",
                caret="hide",
            )
            browser.close()

        with Image.open(raw_path) as image:
            expected = (CSS_WIDTH * DEVICE_SCALE_FACTOR, CSS_HEIGHT * DEVICE_SCALE_FACTOR)
            if image.size != expected:
                raise RuntimeError(f"Unexpected screenshot size: {image.size}, expected {expected}")
            final = image.convert("RGB").resize(
                (OUTPUT_WIDTH, OUTPUT_HEIGHT),
                Image.Resampling.LANCZOS,
            )
            final.save(output_path, format="PNG", optimize=True)

        print(f"Saved {output_path}")
        print(f"Size {OUTPUT_WIDTH}x{OUTPUT_HEIGHT}")
        print(f"Scroll offset {metrics['scrollY']}px")


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture a 3:4 report social image")
    parser.add_argument("html", type=pathlib.Path, help="Input HTML report")
    parser.add_argument("output", type=pathlib.Path, help="Output PNG path")
    parser.add_argument(
        "--scroll",
        type=int,
        default=0,
        help="Vertical scroll offset before capture",
    )
    args = parser.parse_args()

    if not args.html.is_file():
        print(f"Input report not found: {args.html}", file=sys.stderr)
        return 1

    capture(args.html, args.output, args.scroll)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
