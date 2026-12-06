#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Create a new Motion Director project on top of HyperFrames.

Usage: uv run <skill>/scripts/new_project.py <project-name>
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from hf import HF_VERSION, SKILL_DIR, die, hf_cmd, run, shells

GSAP_VERSION = os.environ.get("GSAP_VERSION", "3.14.2")

FONTS_CSS = """/* Fonts live here, at the project root, with root-relative paths (assets/fonts/...).
   Paths in src/style.css would resolve from src/ in the browser but from the root in
   HyperFrames' check, so @font-face rules must not go there. Example:
@font-face { font-family: Inter; font-weight: 700; src: url(assets/fonts/inter-latin-700-normal.woff2); }
*/
"""

CLAUDE_SECTION = """
## Motion Director
This project is directed with the motion-director skill ({skill_dir}).
- One file per scene in src/scenes/ (API at the top of src/film.js); order and beats in project.json. Composition uses src/layout.js anchors/recipes (see references/layout.md). Styles in src/style.css.
- Render one scene alone: uv run {skill_dir}/scripts/clip.py <scene-id>
- Never edit index.html by hand: change project.json, then run node {skill_dir}/scripts/shells.mjs [format]
- Follow {skill_dir}/references/house-rules.md on every video.
- Render all formats with: uv run {skill_dir}/scripts/render_all.py
"""


def check_requirements():
    out = subprocess.run(["node", "--version"], capture_output=True, text=True)
    major = int(re.sub(r"\D", "", out.stdout.split(".")[0] or "0"))
    if major < 22:
        die(f"Node 22+ required, found {out.stdout.strip() or 'none'}", 1)
    if shutil.which("ffmpeg") is None:
        die("FFmpeg is required (brew install ffmpeg / apt install ffmpeg)", 1)
    if shutil.which("uv") is None:
        die("uv is required — pipeline scripts declare their deps as PEP 723 metadata (https://docs.astral.sh/uv/)", 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", help="project directory to create")
    args = p.parse_args()

    check_requirements()

    # HyperFrames project (also installs the HyperFrames agent skills)
    run(hf_cmd("init", args.name, "--non-interactive", "--resolution", "portrait"))
    os.chdir(args.name)

    # GSAP served locally: renders never depend on a CDN
    run(["npm", "i", "--silent", f"gsap@{GSAP_VERSION}"])
    vendor = Path("assets/vendor")
    vendor.mkdir(parents=True, exist_ok=True)
    shutil.copy("node_modules/gsap/dist/gsap.min.js", vendor / "gsap.min.js")

    # Motion Director template
    shutil.copytree(SKILL_DIR / "templates/project/src", "src", dirs_exist_ok=True)
    shutil.copy(SKILL_DIR / "templates/project/project.json", "project.json")
    for d in ["docs", "out", "assets/refs", "assets/audio/sfx", "assets/fonts"]:
        Path(d).mkdir(parents=True, exist_ok=True)
    Path("fonts.css").write_text(FONTS_CSS, encoding="utf-8")
    Path("docs/cues.json").write_text("[]\n", encoding="utf-8")
    Path(".memlog.md").write_text(
        "# Project memory log\n\nRecord headless assumptions, blocked states, "
        "verification outcomes, and completion evidence here.\n",
        encoding="utf-8")
    for template, target in [
        ("brief.md", "docs/BRIEF.md"),
        ("review_log.md", "docs/review_log.md"),
        ("LOOK.md", "docs/LOOK.md"),
        ("shotlist.md", "docs/shotlist.md"),
    ]:
        shutil.copy(SKILL_DIR / "templates" / template, target)
    shells()

    # Point the project's CLAUDE.md at Motion Director
    with open("CLAUDE.md", "a", encoding="utf-8") as f:
        f.write(CLAUDE_SECTION.format(skill_dir=SKILL_DIR))

    print(f"\nMotion Director project ready: {Path.cwd()}")
    print(f"Next: uv run {SKILL_DIR}/scripts/doctor.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
