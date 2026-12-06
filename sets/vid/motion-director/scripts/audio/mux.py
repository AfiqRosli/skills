#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Put the mixed soundtrack onto one or more rendered videos (video stream copied, no re-encode).

Usage (from the project root): uv run <skill>/scripts/audio/mux.py out/vertical.mp4 [out/wide.mp4 ...]
Each input gets a sibling with sound: out/vertical.mp4 -> out/vertical.final.mp4
"""
import argparse
import subprocess
import sys
from pathlib import Path


def final_name(video):
    """out/vertical.mp4 -> out/vertical.final.mp4 (posix spelling: the pipeline's path convention)"""
    v = Path(video)
    return v.with_name(v.stem + ".final" + v.suffix).as_posix()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("videos", nargs="+", help="silent mp4 renders to receive the mix")
    args = p.parse_args()

    if not Path("out/mix.wav").is_file():
        print("out/mix.wav missing: run mix.py first", file=sys.stderr)
        return 1
    for video in args.videos:
        out = final_name(video)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", "out/mix.wav",
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "256k", "-shortest", out], check=True)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
