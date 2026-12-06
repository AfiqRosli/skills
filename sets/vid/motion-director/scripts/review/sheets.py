#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Review sheets for a rendered video: what the director looks at in the critique loop.

Usage (from the project root):
  uv run <skill>/scripts/review/sheets.py out/vertical.final.mp4 [fast-move-time ...]
Writes to out/review/:
  contact.png    2 frames per second: layout, pacing, variety, dead beats
  phone.png      1 frame per second at 360 px wide: can it be read on a phone?
  first.png      frame one = the thumbnail on a muted feed: does it say the pain in words?
  poster.png     a full-size frame from 40% in, for sharing
  strip-<t>.png  12 consecutive frames around each fast move: pops, overlaps, ghosting
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hf import ffprobe  # noqa: E402


def sheet(out, video, vf, extra_input=None):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if extra_input:
        cmd += extra_input
    cmd += ["-i", str(video), "-vf", vf, "-frames:v", "1", str(out)]
    subprocess.run(cmd, check=True)


def tile_rows(frames, cols):
    return max(1, math.ceil(frames / cols))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", help="rendered mp4 to sheet")
    p.add_argument("times", nargs="*", type=float, help="fast-move times for strip sheets")
    args = p.parse_args()

    out = Path("out/review")
    out.mkdir(parents=True, exist_ok=True)
    dur = float(ffprobe("format=duration", args.video))
    w = int(ffprobe("stream=width", args.video, stream="v:0"))
    h = int(ffprobe("stream=height", args.video, stream="v:0"))

    cols = 5 if w > h else 6
    sheet(out / "contact.png", args.video,
          f"fps=2,scale=320:-2,tile={cols}x{tile_rows(math.ceil(dur * 2), cols)}:padding=6:color=0x333333")
    sheet(out / "phone.png", args.video,
          f"fps=1,scale=360:-2,tile=5x{tile_rows(math.ceil(dur), 5)}:padding=6:color=0x333333")

    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.video, "-frames:v", "1", str(out / "first.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * 0.4:.3f}", "-i", args.video,
                    "-frames:v", "1", str(out / "poster.png")], check=True)

    for t in args.times:
        start = max(0, t - 0.2)
        sheet(out / f"strip-{t}.png", args.video,
              "scale=320:-2,tile=12x1:padding=4:color=0x333333",
              extra_input=["-ss", f"{start:.3f}"])

    strip = ", strip-*.png" if args.times else ""
    print(f"wrote {out}/contact.png, phone.png, first.png, poster.png{strip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
