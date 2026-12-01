#!/usr/bin/env python3
"""Template adapter: plug your own generation pipeline in here.

  1. copy this file to my_product.py
  2. adjust submit() / poll() / download() to your API
  3. run: generate_shots.py --adapter my_product

Contract (see README.md): read --job JSON, write a video to --out, exit 0 on success.
This template exits with code 2 until you configure PRODUCT_API_URL.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path


def submit(job: dict) -> str:
    """Send the job to your API and return a task id.

    Adjust the payload to your API. The fields below are what the contract provides.
    """
    raise NotImplementedError


def poll(task_id: str) -> str:
    """Return the finished video URL, or '' while still running."""
    raise NotImplementedError


def download(url: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, out)


def generate(job: dict, out: Path) -> None:
    # TODO: replace with your pipeline. Example shape:
    #
    #   task = submit(job)
    #   while True:
    #       url = poll(task)
    #       if url:
    #           download(url, out)
    #           return
    #       time.sleep(10)
    #
    # The job dict has: image, prompt, duration, ratio, resolution, start, end, extra.
    raise NotImplementedError("edit template.py: implement submit/poll/download")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job")
    ap.add_argument("--out")
    ap.add_argument("--describe", action="store_true")
    a = ap.parse_args()

    if a.describe:
        print(json.dumps({
            "name": "template",
            "durations": [3, 15],
            "ratios": ["9:16", "16:9"],
            "resolutions": ["720P"],
            "reference_images": 1,
            "reference_video": False,
        }))
        return

    if not a.job or not a.out:
        sys.exit("--job and --out are required")
    if not os.environ.get("PRODUCT_API_URL"):
        sys.exit("PRODUCT_API_URL is not set: configure this adapter before using it")

    job = json.loads(Path(a.job).read_text(encoding="utf-8-sig"))
    try:
        generate(job, Path(a.out))
    except NotImplementedError as e:
        sys.exit(f"adapter not implemented: {e}")


if __name__ == "__main__":
    main()
