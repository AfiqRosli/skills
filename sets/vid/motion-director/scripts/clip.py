#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Render ONE scene as its own clip, with its slice of the music and effects.

Build and judge each scene alone before joining them: when a clip is wrong,
you know exactly which part broke.

Usage (from the project root): uv run <skill>/scripts/clip.py <scene-id> [draft|looks|delivery] [format]
Writes out/clips/<scene-id>.mp4 (and .final.mp4 with sound).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from hf import SKILL_DIR, has_cues, has_music, hf_cmd, project, run, shells, sibling


def render_solo(scene, quality, fmt, primary, machine=False):
    """Build one scene as a solo clip, always restoring the project's primary format —
    even when a step fails. Returns True when sound was mixed in."""
    Path("out/clips").mkdir(parents=True, exist_ok=True)
    progress = sys.stderr if machine else sys.stdout
    child_out = sys.stderr if machine else None
    try:
        shells(fmt, "--solo", scene, **({"stdout": child_out} if child_out else {}))
        print(f"== Checking scene {scene}", file=progress)
        run(hf_cmd("check"), stdout=child_out)
        print(f"== Rendering scene {scene}", file=progress)
        run(hf_cmd("render", "-q", quality, "-o", f"out/clips/{scene}.mp4"), stdout=child_out)

        sounded = has_music() or has_cues()
        if sounded:
            run(sibling("audio/mix.py", "--solo", scene), stdout=child_out)
            run(sibling("audio/mux.py", f"out/clips/{scene}.mp4"), stdout=child_out)
            if has_cues():
                run(sibling("audio/verify.py", f"out/clips/{scene}.final.mp4", "--solo", scene),
                    stdout=child_out)
        return sounded
    finally:
        shells(primary, **({"stdout": child_out} if child_out else {}))


def machine_result(args, sounded, error=None):
    suffix = ".final" if sounded else ""
    artifact = f"out/clips/{args.scene}{suffix}.mp4"
    return {"status": "failed" if error else "ok", "command": "clip",
            "scene": args.scene, "quality": args.quality,
            "format": args.format, "artifacts": [] if error else [artifact],
            "errors": [str(error)] if error else [],
            "fix": "inspect stderr, fix the failed scene render, then re-run clip" if error else "",
            "next": "" if error else f"review/sheets.py {artifact}"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", help="scene id from project.json")
    p.add_argument("quality", nargs="?", default="draft", choices=["draft", "looks", "delivery"])
    p.add_argument("format", nargs="?", default=None, help="format name; defaults to the project's primary format")
    p.add_argument("--json", action="store_true",
                   help="emit one final machine-result object on stdout; progress goes to stderr")
    args = p.parse_args()

    primary = project()["formats"][0]
    args.format = args.format or primary
    error = None
    try:
        sounded = render_solo(args.scene, args.quality, args.format, primary,
                              machine=args.json)
    except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
        if not args.json:
            raise
        sounded, error = False, e
    result = machine_result(args, sounded, error)
    if args.json:
        print(json.dumps(result))
    else:
        print(f"Next: uv run {SKILL_DIR}/scripts/review/sheets.py {result['artifacts'][0]}")
    return 1 if error else 0


if __name__ == "__main__":
    sys.exit(main())
