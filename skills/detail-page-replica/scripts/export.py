#!/usr/bin/env python
"""export.py — 导出交付长图、审阅切片、总览图和上传切片。

用法:
  python export.py page-1500.png [outdir=output] [upload_width] [upload_height=1000]

产物:
  <outdir>/page-1500.png / page-1500.jpg   原尺寸长图（JPG 体积小，适合上传）
  <outdir>/page-750.png  / page-750.jpg    半尺寸长图
  <outdir>/review/seg_00..07.jpg           逐段审阅切片
  <outdir>/contact.jpg                     4×2 总览图
  <outdir>/upload/01.jpg ...               上传切片（给了 upload_width 才生成）

依赖: Pillow
"""
import os
import sys

from PIL import Image

SEGMENTS = 8
REVIEW_WIDTH = 750
CONTACT_WIDTH = 300


def main():
    if len(sys.argv) < 2:
        print("usage: python export.py page-1500.png [outdir] [upload_width] [upload_height]", file=sys.stderr)
        return 1

    src = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else "output"
    upload_width = int(sys.argv[3]) if len(sys.argv) > 3 else None
    upload_height = int(sys.argv[4]) if len(sys.argv) > 4 else 1000

    review_dir = os.path.join(outdir, "review")
    os.makedirs(review_dir, exist_ok=True)

    im = Image.open(src).convert("RGB")

    # 原尺寸：PNG + JPG
    im.save(os.path.join(outdir, "page-1500.png"))
    im.save(os.path.join(outdir, "page-1500.jpg"), quality=90, subsampling=1, optimize=True)

    # 750 宽
    half = im.resize((REVIEW_WIDTH, round(im.height * REVIEW_WIDTH / im.width)), Image.Resampling.LANCZOS)
    half.save(os.path.join(outdir, "page-750.png"))
    half.save(os.path.join(outdir, "page-750.jpg"), quality=90, subsampling=1, optimize=True)

    # 逐段审阅
    seg_h = (im.height + SEGMENTS - 1) // SEGMENTS
    segs = []
    for i in range(SEGMENTS):
        top = i * seg_h
        box = (0, top, im.width, min(top + seg_h, im.height))
        if box[1] >= box[3]:
            continue
        seg = im.crop(box)
        seg = seg.resize((REVIEW_WIDTH, round(seg.height * REVIEW_WIDTH / seg.width)), Image.Resampling.LANCZOS)
        seg.save(os.path.join(review_dir, f"seg_{i:02d}.jpg"), quality=88)
        segs.append(seg)

    # 4×2 总览
    cols, rows = 4, 2
    thumbs = [
        s.resize((CONTACT_WIDTH, round(s.height * CONTACT_WIDTH / s.width)), Image.Resampling.LANCZOS)
        for s in segs
    ]
    cell_h = max(t.height for t in thumbs)
    sheet = Image.new("RGB", (CONTACT_WIDTH * cols, cell_h * rows), "white")
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * CONTACT_WIDTH, (i // cols) * cell_h))
    sheet.save(os.path.join(outdir, "contact.jpg"), quality=88)

    # 上传切片（可选）
    upload_count = 0
    if upload_width:
        upload_dir = os.path.join(outdir, "upload")
        os.makedirs(upload_dir, exist_ok=True)
        scaled = im.resize((upload_width, round(im.height * upload_width / im.width)), Image.Resampling.LANCZOS)
        for i, top in enumerate(range(0, scaled.height, upload_height), start=1):
            part = scaled.crop((0, top, upload_width, min(top + upload_height, scaled.height)))
            part.save(os.path.join(upload_dir, f"{i:02d}.jpg"), quality=90, subsampling=1, optimize=True)
            upload_count += 1

    print(f"exported {im.width}x{im.height} -> {outdir}")
    print("  page-1500.png/.jpg, page-750.png/.jpg, contact.jpg, review/seg_00..07.jpg")
    if upload_count:
        print(f"  upload/{upload_count} slices at {upload_width}px wide")
    return 0


if __name__ == "__main__":
    sys.exit(main())
