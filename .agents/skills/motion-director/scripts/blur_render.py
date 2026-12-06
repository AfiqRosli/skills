#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Render one format with motion blur: render SUB frames per output frame, then
blend each group into one (ffmpeg tmix) and keep one frame per group.

Usage (from the project root): uv run <skill>/scripts/blur_render.py <out.mp4> [subframes] [quality]
  subframes: 4 (default), 8 or 16. fps x subframes must be <= 240 (HyperFrames' max),
  so at 30 fps use up to 8; at 60 fps use up to 4. For very fast moves, slowing the
  move down is often better than more subframes.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from hf import die, hf_cmd, run

CRF = {"looks": 16, "delivery": 14, "draft": 23}


def project_fps(index_html):
    """The composition's fps from index.html's data-fps attribute, default 30."""
    m = re.search(r'data-fps="(\d+)"', index_html)
    return int(m.group(1)) if m else 30


def check_subframes(fps, sub):
    hi = fps * sub
    if hi > 240:
        die(f"fps ({fps}) x subframes ({sub}) = {hi}, above HyperFrames' 240 fps limit. Use fewer subframes.")
    return hi


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", help="output mp4 path")
    p.add_argument("subframes", nargs="?", type=int, default=4)
    p.add_argument("quality", nargs="?", default="looks", choices=list(CRF))
    args = p.parse_args()

    fps = project_fps(Path("index.html").read_text(encoding="utf-8"))
    hi = check_subframes(fps, args.subframes)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / f".blur-{out.stem}.tmp.mp4"

    print(f"== Rendering {hi} fps ({args.subframes} subframes per frame)")
    run(hf_cmd("render", "-f", hi, "--crf", 10, "-o", str(tmp)))

    print(f"== Blending to {fps} fps")
    vf = f"tmix=frames={args.subframes},select='eq(mod(n\\,{args.subframes})\\,{args.subframes - 1})',setpts=N/{fps}/TB"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(tmp),
        "-vf", vf, "-r", str(fps), "-c:v", "libx264", "-crf", str(CRF[args.quality]),
        "-pix_fmt", "yuv420p", "-an", str(out),
    ], check=True)
    tmp.unlink(missing_ok=True)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
