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
import json
import subprocess
import sys
from pathlib import Path

from hf import has_cues, has_music, hf_cmd, project, run, shells, sibling


def render_formats(formats, quality, machine=False):
    """Render each format in order. Returns nothing; raises on failure."""
    progress = sys.stderr if machine else sys.stdout
    child_out = sys.stderr if machine else None
    for name in formats:
        shells(name, **({"stdout": child_out} if child_out else {}))
        print(f"== Checking {name}", file=progress)
        run(hf_cmd("check"), stdout=child_out)
        print(f"== Rendering {name}", file=progress)
        run(hf_cmd("render", "-q", quality, "-o", f"out/{name}.mp4"), stdout=child_out)


def render_and_restore(formats, quality, machine=False):
    """Render every format, always leaving the project on its primary format —
    even when a render fails halfway."""
    child_out = sys.stderr if machine else None
    try:
        render_formats(formats, quality, machine=machine)
    finally:
        shells(formats[0], **({"stdout": child_out} if child_out else {}))


def machine_result(formats, quality, sounded, error=None):
    artifacts = [] if error else [
        f"out/{name}{'.final' if sounded else ''}.mp4" for name in formats]
    return {"status": "failed" if error else "ok", "command": "render_all",
            "quality": quality, "formats": formats, "artifacts": artifacts,
            "errors": [str(error)] if error else [],
            "fix": "inspect stderr, fix the failed render, then re-run render_all" if error else ""}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("quality", nargs="?", default="looks", choices=["draft", "looks", "delivery"])
    p.add_argument("--json", action="store_true",
                   help="emit one final machine-result object on stdout; progress goes to stderr")
    args = p.parse_args()

    formats = project()["formats"]
    primary = formats[0]
    Path("out").mkdir(parents=True, exist_ok=True)
    progress = sys.stderr if args.json else sys.stdout
    child_out = sys.stderr if args.json else None
    error = None
    sounded = False

    try:
        render_and_restore(formats, args.quality, machine=args.json)
        sounded = has_music() or has_cues()
        if sounded:
            print("== Mixing sound", file=progress)
            run(sibling("audio/mix.py"), stdout=child_out)
            for name in formats:
                run(sibling("audio/mux.py", f"out/{name}.mp4"), stdout=child_out)
            if has_cues():
                run(sibling("audio/verify.py", f"out/{primary}.final.mp4"), stdout=child_out)
    except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
        if not args.json:
            raise
        error = e

    result = machine_result(formats, args.quality, sounded, error)
    if args.json:
        print(json.dumps(result))
    else:
        print()
        for mp4 in sorted(Path("out").glob("*.mp4")):
            print(f"  {mp4} {mp4.stat().st_size / 1e6:.1f} MB")
    return 1 if error else 0


if __name__ == "__main__":
    sys.exit(main())
