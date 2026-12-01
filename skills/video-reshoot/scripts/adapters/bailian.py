#!/usr/bin/env python3
"""Default adapter: Alibaba Bailian happyhorse-1.0-r2v.

  python bailian.py --job job.json --out clip.mp4
  python bailian.py --describe

Wraps ../r2v.py so the API details live in one place.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R2V = HERE.parent / "r2v.py"

DESCRIBE = {
    "name": "bailian-happyhorse-1.0-r2v",
    "durations": [3, 15],
    "ratios": ["16:9", "9:16", "4:3", "3:4", "1:1", "5:4", "4:5", "9:21",
               "21:9", "3:1", "1:3", "3.2:1", "1:3.2", "4:1", "1:4"],
    "resolutions": ["720P", "1080P"],
    "reference_images": 1,
    "reference_video": False,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job")
    ap.add_argument("--out")
    ap.add_argument("--describe", action="store_true")
    a = ap.parse_args()

    if a.describe:
        print(json.dumps(DESCRIBE, ensure_ascii=False))
        return
    if not a.job or not a.out:
        sys.exit("--job and --out are required")

    job = json.loads(Path(a.job).read_text(encoding="utf-8-sig"))
    duration = max(3, min(15, int(job.get("duration", 4))))
    cmd = [sys.executable, str(R2V),
           "--image", job["image"], "--prompt", job["prompt"], "--out", a.out,
           "--duration", str(duration),
           "--resolution", job.get("resolution", "720P"),
           "--ratio", job.get("ratio", "9:16")]
    env_file = job.get("env_file") or os.environ.get("DASHSCOPE_ENV_FILE")
    if env_file:
        cmd += ["--env-file", env_file]
    r = subprocess.run(cmd)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
