#!/usr/bin/env python
"""stitch.py — 把纵向分块截图拼成一张长图。

用法: python stitch.py out.png part000.png part001.png ...
依赖: Pillow
"""
import sys

from PIL import Image


def main():
    if len(sys.argv) < 3:
        print("usage: python stitch.py out.png part0.png part1.png ...", file=sys.stderr)
        return 1

    out_path, parts = sys.argv[1], sys.argv[2:]
    images = [Image.open(p).convert("RGB") for p in parts]
    width = images[0].width
    total_h = sum(im.height for im in images)
    canvas = Image.new("RGB", (width, total_h), "white")
    y = 0
    for im in images:
        if im.width != width:
            im = im.resize((width, im.height), Image.Resampling.LANCZOS)
        canvas.paste(im, (0, y))
        y += im.height
    canvas.save(out_path)
    print(f"stitched {len(images)} parts -> {out_path} ({width}x{total_h})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
