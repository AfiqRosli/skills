#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24"]
# ///
"""Pop scan and loop check: find glitches the eye misses at full speed.

Usage (from the project root):
  uv run <skill>/scripts/review/popscan.py out/vertical.final.mp4 [--loop]

Pop: a single frame that jumps far more than its neighbours (frame i differs from both
i-1 and i+1, while i-1 and i+1 are close to each other). Viewers notice these on the
third loop even when you don't at full speed.
--loop: also checks that the last frame equals the first, so an X/Instagram loop is seamless.

Prints every pop with its time and writes out/review/pops.png (each pop with its
neighbours) when any are found. Needs numpy and ffmpeg.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SMALL = 160  # analyse at 160 px wide: fast, and pops are big by definition


def frames(path):
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,r_frame_rate", "-of", "csv=p=0", path],
                          capture_output=True, text=True, check=True).stdout.strip().split(",")
    w, h = int(info[0]), int(info[1])
    num, den = map(int, info[2].split("/"))
    fps = num / den
    sh = int(round(h * SMALL / w / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={SMALL}:{sh}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, sh, SMALL).astype(np.float32), fps


def machine_result(video, frame_count, pops, fps, loop_checked, seam):
    errors = []
    if pops:
        errors.append(f"{len(pops)} single-frame pop(s)")
    if loop_checked and seam is not None and seam >= 1.0:
        errors.append("loop seam differs")
    return {"status": "failed" if errors else "ok", "command": "popscan",
            "video": video, "frames": frame_count,
            "checks": {
                "pops": [{"frame": i, "time": round(i / fps, 3), "jump": j}
                         for i, j in pops],
                "loop": {"checked": loop_checked, "seam_difference": seam,
                         "ok": (not loop_checked) or (seam is not None and seam < 1.0)},
            },
            "artifacts": ["out/review/pops.png"] if pops else [],
            "errors": errors,
            "fix": ("inspect out/review/pops.png and smooth the offending frame/handoff" if pops
                    else "match the first and last frame for a seamless loop" if errors else "")}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="rendered video to scan")
    ap.add_argument("--loop", action="store_true", help="also check the loop seam (last frame equals the first)")
    ap.add_argument("--json", action="store_true",
                    help="emit one final machine-result object on stdout; progress goes to stderr")
    args = ap.parse_args()
    path, loop = args.video, args.loop
    progress = sys.stderr if args.json else sys.stdout
    f, fps = frames(path)
    d = lambda a, b: float(np.mean(np.abs(a - b)))
    pops = []
    for i in range(1, len(f) - 1):
        a, b, skip = d(f[i - 1], f[i]), d(f[i], f[i + 1]), d(f[i - 1], f[i + 1])
        jump = min(a, b)
        if jump > 6 and jump > 3 * (skip + 1):
            pops.append((i, jump))

    if pops:
        print(f"✗ {len(pops)} single-frame pop(s):", file=progress)
        for i, j in pops:
            print(f"  frame {i} at {i / fps:.3f}s (jump {j:.1f})", file=progress)
        Path("out/review").mkdir(parents=True, exist_ok=True)
        i = pops[0][0]
        t0 = max(0, (i - 1) / fps)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", path, "-vf",
                        "scale=480:-2,tile=3x1:padding=6:color=0x333333", "-frames:v", "1", "out/review/pops.png"])
        print("  first pop with its neighbours: out/review/pops.png", file=progress)
    else:
        print(f"✓ no single-frame pops in {len(f)} frames", file=progress)

    seam = None
    if loop:
        seam = d(f[0], f[-1])
        if seam < 1.0:
            print(f"✓ loop seam: last frame matches the first (difference {seam:.2f})", file=progress)
        else:
            print(f"✗ loop seam: last frame differs from the first (difference {seam:.2f}); the loop will jump",
                  file=progress)

    result = machine_result(path, len(f), pops, fps, loop, seam)
    if args.json:
        print(json.dumps(result))
    sys.exit(0 if result["status"] == "ok" else 1)


if __name__ == "__main__":
    main()
