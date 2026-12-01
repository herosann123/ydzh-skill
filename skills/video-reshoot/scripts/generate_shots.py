#!/usr/bin/env python3
"""Generate every `ai` shot in shots.json through a model adapter.

  python generate_shots.py --shots shots.json --out-dir out/gen \
      [--adapter bailian | ./adapters/my_product.py] \
      [--only shot_002 shot_005] [--duration 4] [--resolution 720P] [--ratio 9:16] \
      [--env-file .env] [--dry-run] [--force]

Adapter contract: <adapter> --job job.json --out clip.mp4   (see adapters/README.md)
Existing clips larger than 100 KB are skipped unless --force is given.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADAPTER_DIR = HERE / "adapters"
SUFFIXES = [".py", ".exe", ".cmd", ".bat"]


def resolve_adapter(name: str) -> Path:
    p = Path(name)
    if p.suffix.lower() in SUFFIXES or "/" in name or "\\" in name:
        if not p.exists():
            sys.exit(f"adapter not found: {p}")
        return p.resolve()
    for ext in SUFFIXES:
        cand = ADAPTER_DIR / f"{name}{ext}"
        if cand.exists():
            return cand.resolve()
    sys.exit(f"unknown adapter '{name}'; available: "
             + ", ".join(p.stem for p in ADAPTER_DIR.glob("*") if p.suffix in SUFFIXES))


def adapter_command(path: Path) -> list[str]:
    if path.suffix.lower() == ".py":
        return [sys.executable, str(path)]
    return [str(path)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--adapter", default="bailian")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--duration", type=int, default=4)
    ap.add_argument("--resolution", default="720P", choices=["720P", "1080P"])
    ap.add_argument("--ratio", default="9:16")
    ap.add_argument("--env-file", default=None, help="passed to the adapter as DASHSCOPE_ENV_FILE")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    cfg_path = Path(a.shots).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base = cfg_path.parent
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs_dir = out_dir / ".jobs"
    jobs_dir.mkdir(exist_ok=True)

    adapter = resolve_adapter(a.adapter)
    prefix = adapter_command(adapter)
    print(f"adapter: {adapter}", flush=True)

    shots = cfg.get("shots", [])
    if not shots:
        sys.exit("shots.json has no shots")

    todo = [s for s in shots if s.get("kind") == "ai"]
    if a.only:
        todo = [s for s in todo if s.get("id") in set(a.only)]
    if not todo:
        sys.exit("no ai shots selected")

    env = os.environ.copy()
    if a.env_file:
        env["DASHSCOPE_ENV_FILE"] = str(Path(a.env_file).resolve())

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

        job = {
            "id": sid,
            "image": str((base / ref).resolve()),
            "prompt": prompt,
            "duration": s.get("duration", a.duration),
            "ratio": s.get("ratio", a.ratio),
            "resolution": s.get("resolution", a.resolution),
            "start": s.get("start"),
            "end": s.get("end"),
            "extra": s.get("extra", {}),
        }
        job_path = jobs_dir / f"{sid}.json"
        job_path.write_text(json.dumps(job, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        cmd = prefix + ["--job", str(job_path), "--out", str(dest)]
        print(f"\n=== {sid} ===", flush=True)
        if a.dry_run:
            print(" ".join(cmd), flush=True)
            continue
        r = subprocess.run(cmd, env=env)
        if r.returncode != 0:
            print(f"{sid}: FAILED (exit {r.returncode})", flush=True)
            failed.append(sid)

    if failed:
        sys.exit(f"failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
