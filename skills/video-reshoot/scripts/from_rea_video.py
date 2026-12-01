#!/usr/bin/env python3
"""Build a shots.json skeleton from a rea-video breakdown.

  python from_rea_video.py --breakdown out/ref/breakdown.json \
      --refs out/ref/remake/refs --out shots.json

AI shots get kind="ai" and a reference frame matched by "shot_002" in the file name.
Prompts are left empty on purpose: copy them per shot from out/ref/video/remake.md.
"""
import argparse
import json
import re
import sys
from pathlib import Path

AI_LABELS = {"ai_video", "avatar"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--breakdown", required=True)
    ap.add_argument("--refs", required=True, help="directory with cleaned reference frames")
    ap.add_argument("--out", required=True)
    ap.add_argument("--source", default=None, help="override the source video path")
    a = ap.parse_args()

    b = json.loads(Path(a.breakdown).read_text(encoding="utf-8-sig"))
    src = b.get("source", {})
    refs_dir = Path(a.refs)
    refs = list(refs_dir.glob("*.jpg")) + list(refs_dir.glob("*.png")) if refs_dir.exists() else []

    def find_ref(sid: str) -> str:
        num = re.sub(r"\D", "", sid)
        for p in refs:
            if f"shot_{num}" in p.name or f"shot{num}" in p.name:
                return str(p.resolve())
        return ""

    def label_of(s: dict) -> str:
        for key in ("base", "verdict", "review"):
            v = s.get(key)
            if isinstance(v, dict) and v.get("label"):
                return v["label"]
        return s.get("label", "")

    shots, missing = [], []
    for s in b.get("shots", []):
        sid = s.get("id") or f"shot_{int(s.get('index', 0)):03d}"
        label = label_of(s)
        kind = "ai" if label in AI_LABELS else "original"
        item = {"id": sid, "start": round(float(s["start"]), 3),
                "end": round(float(s["end"]), 3), "kind": kind}
        if kind == "ai":
            item["ref"] = find_ref(sid)
            item["prompt"] = ""
            if not item["ref"]:
                missing.append(sid)
        shots.append(item)

    cfg = {
        "source": a.source or src.get("filename") or src.get("path") or "reference.mp4",
        "size": [src.get("width", 480), src.get("height", 854)],
        "fps": src.get("fps", 24),
        "shots": shots,
    }
    out = Path(a.out)
    out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ai = sum(1 for s in shots if s["kind"] == "ai")
    print(f"wrote {out}: {len(shots)} shots, {ai} ai")
    if missing:
        print("no reference frame found for:", ", ".join(missing))
    print("next: fill each ai shot's prompt from video/remake.md, then run generate_shots.py")


if __name__ == "__main__":
    main()
