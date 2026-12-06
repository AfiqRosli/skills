#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Check that a Motion Director project can render.

Usage (from the project root): uv run <skill>/scripts/doctor.py

Runs HyperFrames' own doctor, then checks the pieces Motion Director adds:
vendored GSAP (renders never depend on a CDN), project files, the uv/Python
audio toolchain, and CDN references in the composition. Exits 1 when any check fails.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from hf import SKILL_DIR, hf_cmd, run


def checks():
    """The project-local checks as (label, ok, fix) rows. Pure: testable without a project."""
    rows = []
    rows.append((
        "GSAP served locally",
        Path("assets/vendor/gsap.min.js").is_file(),
        "assets/vendor/gsap.min.js missing (re-run new_project.py or copy it from node_modules/gsap/dist)",
    ))
    rows.append(("project.json", Path("project.json").is_file(), "project.json missing"))
    rows.append((
        "src/film.js + src/scenes/",
        Path("src/film.js").is_file() and Path("src/scenes").is_dir(),
        "src/film.js or src/scenes/ missing",
    ))
    rows.append((
        "uv on PATH (audio tools resolve their own deps through it)",
        shutil.which("uv") is not None,
        "install uv (https://docs.astral.sh/uv/) — audio scripts declare numpy/scipy as PEP 723 deps",
    ))
    cdn_hits = []
    for f in [Path("index.html"), *sorted(Path("src").glob("*.js"))]:
        if f.is_file():
            text = f.read_text(encoding="utf-8", errors="replace")
            if any(host in text for host in ("cdn.jsdelivr", "cdnjs", "unpkg")):
                cdn_hits.append(str(f))
    rows.append((
        "no CDN scripts",
        not cdn_hits,
        f"CDN script found in {', '.join(cdn_hits)}: serve libraries from assets/vendor so renders work offline",
    ))
    return rows


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    print("== HyperFrames doctor")
    run(hf_cmd("doctor"), check=False)

    print("\n== Motion Director checks")
    ok = True
    for label, passed, fix in checks():
        print(f"  {'✓' if passed else '✗'} {label}" if passed else f"  ✗ {fix}")
        ok = ok and passed

    print("""
If Chrome is reported missing and `npx hyperframes browser ensure` cannot download it,
point HyperFrames at any installed Chrome or Chromium:
  export HYPERFRAMES_BROWSER_PATH="/path/to/chrome"
""")
    if ok:
        print("Ready.")
        return 0
    print("Fix the ✗ items above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
