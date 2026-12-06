#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Stills preview: capture a few frames BEFORE any full render and tile them into one sheet.

Catching a problem on a still takes 2 minutes; catching it on a full render costs a re-render.
Usage (from the project root):
  uv run <skill>/scripts/review/stills.py              -> 4 evenly spaced stills
  uv run <skill>/scripts/review/stills.py 2 8 14 20    -> stills at those BEATS
Writes out/review/stills/*.png and out/review/stills.png
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hf import hf_cmd, project, run  # noqa: E402


def still_times(beats, bpm, offset, duration):
    """Beat numbers (or 4 evenly spaced defaults) mapped to clamped seconds. Pure: unit-testable."""
    ts = [offset + b * 60 / bpm for b in beats] if beats else [p * duration for p in (0.15, 0.4, 0.65, 0.9)]
    return [round(min(duration - 0.02, max(0, t)), 3) for t in ts]


def tile_geometry(n, max_cols=4):
    cols = min(n, max_cols)
    return cols, (n + cols - 1) // cols


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("beats", nargs="*", type=float, help="beat numbers to capture; empty = 4 evenly spaced")
    args = p.parse_args()

    cfg = project()
    times = still_times(args.beats, cfg.get("bpm", 120), cfg.get("beatOffset", 0), cfg["duration"])

    outdir = Path("out/review/stills")
    shutil.rmtree(outdir, ignore_errors=True)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"== Stills at {', '.join(f'{t}s' for t in times)}")
    run(hf_cmd("snapshot", "--at", ",".join(str(t) for t in times), "--no-end", "-o", str(outdir)), capture=True)

    pngs = sorted(outdir.glob("*.png"))
    if not pngs:
        print("no stills written — check the snapshot output above", file=sys.stderr)
        return 1
    cols, rows = tile_geometry(len(pngs))
    # Concat demuxer instead of a glob pattern: ffmpeg's glob support is inconsistent
    # across platforms, a list file is exact everywhere.
    lst = outdir / "concat.txt"
    lst.write_text("".join(f"file '{png.name}'\n" for png in pngs), encoding="utf-8")
    vf = f"scale=480:-2,tile={cols}x{rows}:padding=12:margin=12:color=0x333333"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
                    "-vf", vf, "-frames:v", "1", "../stills.png"], check=True, cwd=outdir)
    print(f"wrote out/review/stills.png ({len(pngs)} stills). Look at it before rendering.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
