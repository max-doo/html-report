#!/usr/bin/env python3
"""
Converts local image references in an HTML report into Base64 Data URIs,
guaranteeing a 100% self-contained single-file HTML report.

Supports optional progressive JPEG compression when the output exceeds max_mb
(requires Pillow). Transparent PNG/WebP/GIF images are safely composited onto
a solid background color (default pure white) before JPEG conversion to avoid
black background artifacts.
"""

from __future__ import annotations

import argparse
import base64
import io
import mimetypes
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

COMPRESSION_TIERS: list[tuple[int | None, int | None]] = [
    (None, None),
    (1600, 86),
    (1200, 82),
    (900, 72),
]

IMG_SRC_PATTERN = re.compile(r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', re.IGNORECASE)


def _guess_mime(path: str) -> str:
    mime, _ = mimetypes.guess_type(path)
    if mime:
        return mime
    lower = path.lower()
    if lower.endswith(".svg"):
        return "image/svg+xml"
    if lower.endswith(".webp"):
        return "image/webp"
    if lower.endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    return "image/png"


def _resolve_local_path(filepath: str, base_dir: str) -> str | None:
    if os.path.isabs(filepath):
        return filepath if os.path.exists(filepath) else None
    candidate = os.path.join(base_dir, filepath)
    if os.path.exists(candidate):
        return candidate
    if os.path.exists(filepath):
        return os.path.abspath(filepath)
    return None


def _encode_asset(
    resolved_path: str,
    max_dim: int | None = None,
    quality: int | None = None,
    bg_color: tuple[int, int, int] = (255, 255, 255),
) -> tuple[str, str, int]:
    """Return (mime, base64_ascii, byte_len)."""
    with open(resolved_path, "rb") as img_f:
        raw_data = img_f.read()

    mime = _guess_mime(resolved_path)
    final_data = raw_data
    final_mime = mime

    if max_dim is not None and quality is not None and mime != "image/svg+xml":
        try:
            from PIL import Image
        except ImportError:
            Image = None

        if Image is not None:
            try:
                with Image.open(io.BytesIO(raw_data)) as im:
                    resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
                    work = im.copy()
                    work.thumbnail((max_dim, max_dim), resample)

                    # Safely composite transparent images onto solid background before RGB conversion.
                    has_alpha = work.mode in ("RGBA", "LA") or (
                        work.mode == "P" and "transparency" in work.info
                    )
                    if has_alpha:
                        rgba = work.convert("RGBA")
                        canvas = Image.new("RGB", rgba.size, bg_color)
                        canvas.paste(rgba, mask=rgba.split()[3])
                        rgb_im = canvas
                    else:
                        rgb_im = work.convert("RGB")

                    buf = io.BytesIO()
                    rgb_im.save(buf, format="JPEG", quality=quality, optimize=True)
                    compressed = buf.getvalue()
                    if len(compressed) < len(raw_data):
                        final_data = compressed
                        final_mime = "image/jpeg"
            except Exception as e:
                print(f"[Warning] Failed to compress {resolved_path}: {e}", file=sys.stderr)

    b64_data = base64.b64encode(final_data).decode("ascii")
    return final_mime, b64_data, len(final_data)


def inline_images(
    src_path: str,
    out_path: str | None = None,
    max_mb: float = 6.0,
    bg_color: tuple[int, int, int] = (255, 255, 255),
) -> str:
    if out_path is None:
        out_path = src_path

    base_dir = os.path.dirname(os.path.abspath(src_path))
    with open(src_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    max_bytes = max_mb * 1024 * 1024
    has_local_imgs = False
    missing_warned: set[str] = set()

    updated_html = html_content
    chosen_tier: tuple[int | None, int | None] = (None, None)
    logs: list[str] = []

    for tier_idx, (max_dim, quality) in enumerate(COMPRESSION_TIERS):
        tier_logs: list[str] = []

        def replace_src(match: re.Match[str]) -> str:
            nonlocal has_local_imgs
            prefix = match.group(1)
            filepath = match.group(2).strip()
            suffix = match.group(3)

            if filepath.startswith(("data:", "http://", "https://")):
                return match.group(0)

            resolved = _resolve_local_path(filepath, base_dir)
            if not resolved:
                if filepath not in missing_warned:
                    print(f"[Warning] Local asset not found: {filepath}", file=sys.stderr)
                    missing_warned.add(filepath)
                return match.group(0)

            has_local_imgs = True
            try:
                mime, b64_data, byte_len = _encode_asset(
                    resolved, max_dim=max_dim, quality=quality, bg_color=bg_color
                )
                tier_label = "original" if max_dim is None else f"max {max_dim}px q{quality}"
                tier_logs.append(
                    f"[Inlined] {filepath} -> data:{mime};base64,... ({byte_len / 1024:.1f} KB, {tier_label})"
                )
                return f"{prefix}data:{mime};base64,{b64_data}{suffix}"
            except Exception as e:
                print(f"[Error] Failed to inline {resolved}: {e}", file=sys.stderr)
                return match.group(0)

        candidate_html = IMG_SRC_PATTERN.sub(replace_src, html_content)
        updated_html = candidate_html
        chosen_tier = (max_dim, quality)
        logs = tier_logs

        if not has_local_imgs:
            break
        if len(updated_html.encode("utf-8")) <= max_bytes:
            break
        if tier_idx == 0:
            try:
                import PIL.Image  # noqa: F401
            except ImportError:
                print(
                    f"[Warning] Output exceeds {max_mb:.1f} MB, but Pillow is not installed; skipping compression.",
                    file=sys.stderr,
                )
                break

    for line in logs:
        print(line)

    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(updated_html)

    final_mb = len(updated_html.encode("utf-8")) / (1024 * 1024)
    if final_mb > max_mb:
        print(
            f"[Warning] Output size ({final_mb:.2f} MB) still exceeds target limit ({max_mb:.1f} MB) "
            f"after compression tier {chosen_tier}. Consider reducing image dimensions or count.",
            file=sys.stderr,
        )

    print(f"Asset inlining complete -> {out_path} ({final_mb * 1024:.1f} KB)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inline local image assets as Base64 Data URIs with optional progressive compression."
    )
    parser.add_argument("input", help="Source HTML file path")
    parser.add_argument("output", nargs="?", default=None, help="Output HTML file path")
    parser.add_argument(
        "--max-mb",
        type=float,
        default=6.0,
        help="Target maximum HTML size in MB before progressive JPEG compression (default: 6.0)",
    )
    args = parser.parse_args()
    inline_images(args.input, args.output, max_mb=args.max_mb)


if __name__ == "__main__":
    main()
