"""Measure the usable area of static PNG icons. No uploads, edits or API calls.

Optional dependency: Pillow. Example:
    python inspect_icons.py --alpha 4 5 12 -- crab.png potion.png
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MAX_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_SIDE = 8192


def rounded(num: int, den: int) -> int:
    """Round a positive ratio to pixels, with halves rounded up like a canvas."""
    return (2 * num + den) // (2 * den)


def fit(w: int, h: int, side: int) -> tuple[int, int]:
    longest = max(w, h)
    return max(1, rounded(w * side, longest)), max(1, rounded(h * side, longest))


def validate(slot: int, pad: int, thresholds: list[int]) -> None:
    if not 1 <= slot <= 8192:
        raise ValueError("slot must be between 1 and 8192")
    if pad < 0 or 2 * pad >= slot:
        raise ValueError("padding must leave at least one pixel in the slot")
    if not thresholds or any(not 1 <= a <= 255 for a in thresholds):
        raise ValueError("each alpha threshold must be between 1 and 255")


def measure(path: Path, slot: int, pad: int, thresholds: list[int]) -> dict:
    from PIL import Image

    validate(slot, pad, thresholds)
    if not path.is_file():
        raise ValueError("expected a regular PNG file")
    with path.open("rb") as f:
        if f.seek(0, 2) > MAX_BYTES:
            raise ValueError("PNG exceeds 12 MiB")
        f.seek(0)
        with Image.open(f, formats=["PNG"]) as im:
            if im.width * im.height > MAX_PIXELS or max(im.size) > MAX_SIDE:
                raise ValueError("PNG exceeds 16 MP or 8192 px on one side")
            if getattr(im, "is_animated", False) or getattr(im, "custom_mimetype", "") == "image/apng":
                raise ValueError("use a static PNG instead of APNG")
            size = im.size
            # Expanding the palette also handles PNG tRNS transparency.
            alpha = im.convert("RGBA").getchannel("A")
    full = fit(*size, slot)
    rows = []
    for limit in dict.fromkeys(thresholds):
        box = alpha.point([0] * limit + [255] * (256 - limit)).getbbox()
        row = dict(alpha=limit, bounds=None, original=None, fitted=None)
        if box:
            left, top, right, bottom = box
            w, h = right - left, bottom - top
            row["bounds"] = [left, top, w, h]
            row["original"] = [rounded(w * full[0], size[0]), rounded(h * full[1], size[1])]
            row["fitted"] = list(fit(w, h, slot - 2 * pad))
        rows.append(row)
    return dict(file=path.name, size=list(size), slot=slot, padding=pad, measurements=rows)


def dimensions(pair) -> str:
    return f"{pair[0]}x{pair[1]}"


def show(record: dict) -> None:
    print(f"{ascii(record['file'])}  {dimensions(record['size'])}  "
          f"slot {record['slot']}  padding {record['padding']}")
    for row in record["measurements"]:
        label = f"  alpha >= {row['alpha']:3}"
        if row["bounds"] is None:
            print(label, " empty")
        else:
            x, y, w, h = row["bounds"]
            print(f"{label}  {w}x{h} at ({x},{y})  "
                  f"original {dimensions(row['original'])}  fitted {dimensions(row['fitted'])}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Read local PNG bounds and predict square icon sizes.")
    p.add_argument("files", type=Path, nargs="+", help="static PNG files")
    p.add_argument("--slot", type=int, default=48, help="square width in pixels")
    p.add_argument("--pad", type=int, default=3, help="padding on each side of the longer dimension")
    p.add_argument("--alpha", type=int, default=[4, 5, 12], nargs="+",
                   help="opacity thresholds from 1 to 255. Put -- before filenames.")
    p.add_argument("--json", action="store_true", help="emit one JSON line per readable PNG")
    args = p.parse_args(argv)
    try:
        validate(args.slot, args.pad, args.alpha)
    except ValueError as exc:
        p.error(str(exc))
    try:
        from PIL import Image
    except ImportError:
        print("Install the optional dependency with python -m pip install Pillow", file=sys.stderr)
        return 2
    failed = False
    for path in args.files:
        try:
            record = measure(path, args.slot, args.pad, args.alpha)
        except (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError) as exc:
            print(f"Cannot read {ascii(path.name)}: {ascii(str(exc))}", file=sys.stderr)
            failed = True
            continue
        if args.json:
            print(json.dumps(record, separators=(",", ":")))
        else:
            show(record)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
