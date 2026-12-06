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
import sys
from pathlib import Path

from hf import SKILL_DIR, has_cues, has_music, hf_cmd, project, run, shells, sibling


def render_solo(scene, quality, fmt, primary):
    """Build one scene as a solo clip, always restoring the project's primary format —
    even when a step fails. Returns True when sound was mixed in."""
    Path("out/clips").mkdir(parents=True, exist_ok=True)
    try:
        shells(fmt, "--solo", scene)
        print(f"== Checking scene {scene}")
        run(hf_cmd("check"))
        print(f"== Rendering scene {scene}")
        run(hf_cmd("render", "-q", quality, "-o", f"out/clips/{scene}.mp4"))

        sounded = has_music() or has_cues()
        if sounded:
            run(sibling("audio/mix.py", "--solo", scene))
            run(sibling("audio/mux.py", f"out/clips/{scene}.mp4"))
            if has_cues():
                run(sibling("audio/verify.py", f"out/clips/{scene}.final.mp4", "--solo", scene), check=False)
        return sounded
    finally:
        shells(primary)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", help="scene id from project.json")
    p.add_argument("quality", nargs="?", default="draft", choices=["draft", "looks", "delivery"])
    p.add_argument("format", nargs="?", default=None, help="format name; defaults to the project's primary format")
    args = p.parse_args()

    primary = project()["formats"][0]
    fmt = args.format or primary
    sounded = render_solo(args.scene, args.quality, fmt, primary)

    suffix = ".final" if sounded else ""
    print(f"Next: uv run {SKILL_DIR}/scripts/review/sheets.py out/clips/{args.scene}{suffix}.mp4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
