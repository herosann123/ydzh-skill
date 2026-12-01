#!/usr/bin/env python3
"""Generate every `ai` shot in shots.json, sequentially.

  python generate_shots.py --shots shots.json --out-dir out/gen \
      [--only shot_002 shot_005] [--duration 4] [--resolution 720P] [--ratio 9:16]
      [--env-file .env] [--dry-run] [--force]

Existing clips larger than 100 KB are skipped unless --force is given.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--duration", type=int, default=4)
    ap.add_argument("--resolution", default="720P", choices=["720P", "1080P"])
    ap.add_argument("--ratio", default="9:16")
    ap.add_argument("--env-file", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    cfg_path = Path(a.shots).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base = cfg_path.parent
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    shots = cfg.get("shots", [])
    if not shots:
        sys.exit("shots.json has no shots")

    todo = [s for s in shots if s.get("kind") == "ai"]
    if a.only:
        todo = [s for s in todo if s.get("id") in set(a.only)]
    if not todo:
        sys.exit("no ai shots selected")

    failed = []
    for s in todo:
        sid = s.get("id") or "shot"
        dest = out_dir / f"{sid}.mp4"
        if dest.exists() and dest.stat().st_size > 100_000 and not a.force:
            print(f"{sid}: exists, skip", flush=True)
            continue
        ref = s.get("ref")
        prompt = (s.get("prompt") or "").strip()
        if not ref or not prompt:
            print(f"{sid}: missing ref or prompt, skip", flush=True)
            failed.append(sid)
            continue
        ref_path = (base / ref).resolve()
        cmd = [sys.executable, str(HERE / "r2v.py"),
               "--image", str(ref_path), "--prompt", prompt, "--out", str(dest),
               "--duration", str(s.get("duration", a.duration)),
               "--resolution", s.get("resolution", a.resolution),
               "--ratio", s.get("ratio", a.ratio)]
        if a.env_file:
            cmd += ["--env-file", a.env_file]
        print(f"\n=== {sid} ===", flush=True)
        if a.dry_run:
            print(" ".join(cmd), flush=True)
            continue
        r = subprocess.run(cmd)
        if r.returncode != 0:
            print(f"{sid}: FAILED (exit {r.returncode})", flush=True)
            failed.append(sid)

    if failed:
        sys.exit(f"failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
