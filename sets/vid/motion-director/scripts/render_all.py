#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Check, then render every format listed in project.json, then add the sound.

Silent renders: out/<format>.mp4. With sound: out/<format>.final.mp4
Usage (from the project root): uv run <skill>/scripts/render_all.py [draft|looks|delivery]
  draft    fast preview renders
  looks    default quality (CRF 16)
  delivery final high-quality renders
"""
import argparse
import subprocess
import sys
from pathlib import Path

from hf import has_cues, has_music, hf_cmd, project, run, shells, sibling


def render_formats(formats, quality):
    """Render each format in order. Returns nothing; raises on failure."""
    for name in formats:
        shells(name)
        print(f"== Checking {name}")
        run(hf_cmd("check"))
        print(f"== Rendering {name}")
        run(hf_cmd("render", "-q", quality, "-o", f"out/{name}.mp4"))


def render_and_restore(formats, quality):
    """Render every format, always leaving the project on its primary format —
    even when a render fails halfway."""
    try:
        render_formats(formats, quality)
    finally:
        shells(formats[0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("quality", nargs="?", default="looks", choices=["draft", "looks", "delivery"])
    args = p.parse_args()

    formats = project()["formats"]
    primary = formats[0]
    Path("out").mkdir(parents=True, exist_ok=True)

    render_and_restore(formats, args.quality)

    if has_music() or has_cues():
        print("== Mixing sound")
        run(sibling("audio/mix.py"))
        for name in formats:
            run(sibling("audio/mux.py", f"out/{name}.mp4"))
        if has_cues():
            run(sibling("audio/verify.py", f"out/{primary}.final.mp4"), check=False)

    print()
    for mp4 in sorted(Path("out").glob("*.mp4")):
        print(f"  {mp4} {mp4.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
