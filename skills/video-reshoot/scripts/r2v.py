#!/usr/bin/env python3
"""Generate one clip with Alibaba Bailian happyhorse-1.0-r2v (reference image -> video).

  python r2v.py --image ref.jpg --prompt "..." --out clip.mp4 \
      [--duration 4] [--resolution 720P] [--ratio 9:16] [--env-file .env]

Reads DASHSCOPE_API_KEY from the environment or from the given .env file.
The key is never printed.
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://dashscope.aliyuncs.com/api/v1"
SUBMIT = f"{BASE}/services/aigc/video-generation/video-synthesis"
RATIOS = ["16:9", "9:16", "4:3", "3:4", "1:1", "5:4", "4:5", "9:21",
          "21:9", "3:1", "1:3", "3.2:1", "1:3.2", "4:1", "1:4"]


def load_key(env_file: str | None) -> str:
    key = os.environ.get("DASHSCOPE_API_KEY")
    if key:
        return key.strip()
    candidates = [Path(env_file)] if env_file else [Path.cwd() / ".env", Path.home() / ".ydzh-skill" / ".env"]
    for p in candidates:
        if p.exists():
            for line in p.read_text(encoding="utf-8-sig").splitlines():
                line = line.strip()
                if line.startswith("DASHSCOPE_API_KEY="):
                    return line.split("=", 1)[1].strip().strip("'\"")
    sys.exit("DASHSCOPE_API_KEY not found: set the environment variable or put it in .env")


def request(url: str, key: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("Content-Type", "application/json")
    if data is not None:
        req.add_header("X-DashScope-Async", "enable")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:800]}")


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def main() -> None:
    ap = argparse.ArgumentParser(description="happyhorse-1.0-r2v: reference image -> video")
    ap.add_argument("--image", required=True, help="reference image (>=300x300)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt", help="prompt text")
    g.add_argument("--prompt-file", help="read the prompt from a UTF-8 file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=int, default=4, help="3-15 seconds (default 4)")
    ap.add_argument("--resolution", default="720P", choices=["720P", "1080P"])
    ap.add_argument("--ratio", default="9:16", choices=RATIOS)
    ap.add_argument("--model", default="happyhorse-1.0-r2v")
    ap.add_argument("--env-file", default=None)
    ap.add_argument("--poll", type=int, default=15)
    ap.add_argument("--timeout", type=int, default=1800)
    a = ap.parse_args()

    if not 3 <= a.duration <= 15:
        sys.exit("--duration must be between 3 and 15 seconds")

    img = Path(a.image)
    if not img.exists():
        sys.exit(f"image not found: {img}")
    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip() if a.prompt_file else a.prompt

    key = load_key(a.env_file)
    body = {
        "model": a.model,
        "input": {"prompt": prompt, "media": [{"type": "reference_image", "url": data_uri(img)}]},
        "parameters": {"resolution": a.resolution, "duration": a.duration, "ratio": a.ratio},
    }
    print(f"submit: {a.model} {img.name} {a.resolution} {a.duration}s {a.ratio} "
          f"({img.stat().st_size} bytes)", flush=True)
    resp = request(SUBMIT, key, body)
    task_id = resp.get("output", {}).get("task_id")
    if not task_id:
        sys.exit(f"no task_id: {resp}")
    print("task:", task_id, flush=True)

    started = time.time()
    while time.time() - started < a.timeout:
        time.sleep(a.poll)
        st = request(f"{BASE}/tasks/{task_id}", key)
        out = st.get("output", {})
        status = out.get("task_status", "UNKNOWN")
        if status == "SUCCEEDED":
            url = out.get("video_url")
            if not url:
                sys.exit(f"succeeded without video_url: {st}")
            dest = Path(a.out)
            dest.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(url, dest)
            print(json.dumps({"task_id": task_id, "video": str(dest),
                              "bytes": dest.stat().st_size}, ensure_ascii=False))
            return
        if status in {"FAILED", "CANCELED"}:
            sys.exit(f"task {status}: {json.dumps(st, ensure_ascii=False)[:1000]}")
    sys.exit(f"timeout after {a.timeout}s")


if __name__ == "__main__":
    main()
