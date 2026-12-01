#!/usr/bin/env python3
"""Assemble the reshoot: generated AI shots + original footage, same timeline.

  python assemble.py --shots shots.json --gen-dir out/gen \
      --ass out/ref/packaging/overlays.ass --title "笔记没人看，先别删" \
      --delogo 402,806,76,38 --out out/remake.mp4

- AI shots are trimmed to the original shot length, scaled/cropped to the source size,
  optionally de-logoed, and get their own timing-shifted subtitles.
- Original shots are cut straight from the source (their subtitles are already burned in).
- The source audio is kept.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TS = re.compile(r"^(\d):(\d\d):(\d\d)\.(\d\d)$")
MIN_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 480
PlayResY: 854

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: subtitle_1,Sans,25,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def to_s(t: str) -> float:
    m = TS.match(t.strip())
    if not m:
        raise ValueError(t)
    h, mi, s, c = (int(x) for x in m.groups())
    return h * 3600 + mi * 60 + s + c / 100


def fmt(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    mi = int(t % 3600 // 60)
    return f"{h}:{mi:02d}:{t % 60:05.2f}"


def split_ass(text: str) -> tuple[str, list[str]]:
    if "[Events]" in text:
        head, events = text.split("[Events]", 1)
        head += "[Events]"
    else:
        head, events = MIN_HEADER, ""
    return head, events.splitlines()


def shot_ass(head: str, events: list[str], start: float, end: float,
             title: str | None) -> str:
    out = [l for l in events if l.startswith("Format:")]
    for line in events:
        if not line.startswith("Dialogue:"):
            continue
        parts = line.split(",", 9)
        if len(parts) < 10:
            continue
        layer = parts[0].split(":", 1)[-1].strip()
        style = parts[3].strip()
        if layer != "0" or not style.startswith("subtitle"):
            continue  # keep subtitle events only, drop OCR'd UI labels
        a, b = to_s(parts[1]), to_s(parts[2])
        if not (start <= (a + b) / 2 < end):
            continue
        out.append(f"Dialogue: 0,{fmt(a - start)},{fmt(b - start)},{','.join(parts[3:])}")
    if title:
        out.append(f"Dialogue: 0,{fmt(0)},{fmt(end - start)},subtitle_1,,0,0,0,,"
                   f"{{\\an5\\pos(240,70)\\fs34\\b1\\bord2\\shad1}}{title}")
    return head + "\n".join(out) + "\n"


def run(args: list[str], cwd: Path | None = None) -> None:
    r = subprocess.run(args, cwd=str(cwd) if cwd else None)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {' '.join(args)}")


def has_audio(path: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                        "-show_entries", "stream=index", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--src", default=None, help="source video (default: shots.json source)")
    ap.add_argument("--gen-dir", required=True)
    ap.add_argument("--ass", default=None, help="full-video ASS with subtitles")
    ap.add_argument("--title", default=None, help="persistent title re-added to AI shots")
    ap.add_argument("--delogo", default=None, help="x,y,w,h in output pixels")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--no-audio", action="store_true")
    a = ap.parse_args()

    cfg_path = Path(a.shots).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base = cfg_path.parent
    src = Path(a.src) if a.src else (base / cfg.get("source", "reference.mp4"))
    src = src.resolve()
    if not src.exists():
        sys.exit(f"source video not found: {src}")

    W, H = a.width or cfg.get("size", [480, 854])[0], a.height or cfg.get("size", [480, 854])[1]
    FPS = a.fps or cfg.get("fps", 24)
    gen_dir = Path(a.gen_dir)

    if a.ass:
        head, events = split_ass(Path(a.ass).read_text(encoding="utf-8-sig"))
    else:
        head, events = MIN_HEADER, []

    delogo = ""
    if a.delogo:
        x, y, w, h = (int(v) for v in a.delogo.split(","))
        delogo = f"delogo=x={x}:y={y}:w={w}:h={h},"

    out = Path(a.out).resolve()
    seg_dir = out.parent / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)

    segs = []
    for s in cfg.get("shots", []):
        sid = s["id"]
        start, end = float(s["start"]), float(s["end"])
        dur = round(end - start, 3)
        dst = seg_dir / f"{sid}.mp4"
        if s.get("kind") == "ai":
            gen = gen_dir / f"{sid}.mp4"
            if not gen.exists():
                sys.exit(f"missing generated clip: {gen}")
            ass_name = f"{sid}.ass"
            (seg_dir / ass_name).write_text(shot_ass(head, events, start, end, a.title),
                                            encoding="utf-8")
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"{delogo}fps={FPS},setsar=1,ass={ass_name}")
            run(["ffmpeg", "-v", "error", "-y", "-ss", "0", "-t", str(dur), "-i", str(gen),
                 "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                 "-pix_fmt", "yuv420p", str(dst)], cwd=seg_dir)
        else:
            vf = f"scale={W}:{H},fps={FPS},setsar=1"
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(src),
                 "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                 "-pix_fmt", "yuv420p", str(dst)])
        print(f"{sid}: {dur:.3f}s {s.get('kind', 'original')}", flush=True)
        segs.append(dst)

    (seg_dir / "list.txt").write_text(
        "".join(f"file '{p.name}'\n" for p in segs), encoding="utf-8")
    concat = out.parent / "concat.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt",
         "-c", "copy", str(concat)], cwd=seg_dir)

    if a.no_audio or not has_audio(src):
        run(["ffmpeg", "-v", "error", "-y", "-i", str(concat), "-c", "copy", str(out)])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", str(concat), "-i", str(src),
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "192k", "-shortest", str(out)])
    print("written:", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
