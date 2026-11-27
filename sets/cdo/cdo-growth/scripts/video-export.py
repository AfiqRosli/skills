#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""video-export.py — push a rendered cut into the exports tree + INDEX.

The deterministic half of the video filing convention: builds the
exports/{platform}/{format}/{YYYY}/{MM}/{slug}/ slot, copies the
scheduler-ready artifacts out of the project's out/ dir, and upserts the
row in video/INDEX.md (slug · channel · date · version · path).

Copies:
  projects/{slug}/out/*.final.mp4 (first match) -> {slug}.mp4
  projects/{slug}/out/poster.png                -> poster.png   (warn if absent)
  projects/{slug}/out/first.png                 -> first.png    (warn if absent)

Usage:
  uv run video-export.py --video-dir /path/video \
      --project {slug} --platform {platform} --format {format} [--version {v}]

Exit codes: 0=exported, 2=error
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

SEGMENT_RE = re.compile(r"^[a-z0-9][a-z0-9\-]*$")
STATUS_TOKENS = ("queued", "published", "drafted")


def parse_args():
    p = argparse.ArgumentParser(
        description="Copy a rendered cut into the video exports tree and "
                    "upsert the INDEX.md register row.")
    p.add_argument("--video-dir", required=True,
                   help="the video domain dir ({output_folder}/video)")
    p.add_argument("--project", required=True, help="project slug")
    p.add_argument("--platform", required=True, help="e.g. instagram, youtube, tiktok")
    p.add_argument("--format", required=True, dest="format_",
                   help="e.g. reels, shorts, feed, story, 16x9, gallery")
    p.add_argument("--version", help="render version; defaults to project.json's "
                                   "version field, else v1")
    p.add_argument("-o", "--output")
    return p.parse_args()


def bad(msg):
    print(json.dumps({"errors": [msg]}))
    sys.exit(2)


def upsert_index(index_path, slug, channel, date, version, rel_path):
    """Insert or update the INDEX.md register row for (slug, channel)."""
    rows_marker = "| Slug | Channel (platform/format) | Date | Version | Path |"
    new_row = f"| {slug} | {channel} | {date} | {version} | {rel_path} |"
    if index_path.is_file():
        lines = index_path.read_text(encoding="utf-8").splitlines()
    else:
        lines = ["# Video register", "", rows_marker, "|---|---|---|---|---|"]
    row_re = re.compile(rf"^\|\s*{re.escape(slug)}\s*\|\s*{re.escape(channel)}\s*\|")
    for i, line in enumerate(lines):
        if row_re.match(line):
            lines[i] = new_row
            break
    else:
        lines.append(new_row)
    index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    args = parse_args()
    for label, seg in (("project", args.project),
                       ("platform", args.platform),
                       ("format", args.format_)):
        if not SEGMENT_RE.match(seg):
            bad(f"invalid --{label} '{seg}' — expected lowercase letters, "
                "digits, hyphens")

    video = Path(args.video_dir).resolve()
    project = video / "projects" / args.project
    out_dir = project / "out"
    if not project.is_dir():
        bad(f"project not found: {project}")
    if not out_dir.is_dir():
        bad(f"project has no out/ dir: {out_dir}")

    finals = sorted(out_dir.glob("*.final.mp4"))
    if not finals:
        bad(f"no *.final.mp4 under {out_dir} — render the project first")

    version = args.version
    if not version:
        pj = project / "project.json"
        if pj.is_file():
            try:
                version = str(json.loads(pj.read_text(
                    encoding="utf-8")).get("version") or "") or None
            except json.JSONDecodeError:
                version = None
        version = version or "v1"

    date = time.strftime("%Y-%m-%d")
    yyyy, mm = date[:4], date[5:7]
    slot = (video / "exports" / args.platform / args.format_ /
            yyyy / mm / args.project)
    slot.mkdir(parents=True, exist_ok=True)

    import shutil
    copied = []
    dest_mp4 = slot / f"{args.project}.mp4"
    shutil.copy2(finals[0], dest_mp4)
    copied.append(dest_mp4.name)
    warnings = []
    for still in ("poster.png", "first.png"):
        src = out_dir / still
        if src.is_file():
            shutil.copy2(src, slot / still)
            copied.append(still)
        else:
            warnings.append(f"{still} not found in {out_dir} — slot incomplete")

    rel = f"exports/{args.platform}/{args.format_}/{yyyy}/{mm}/{args.project}/"
    channel = f"{args.platform}/{args.format_}"
    upsert_index(video / "INDEX.md", args.project, channel, date, version, rel)

    result = {"status": "exported", "slot": str(slot), "channel": channel,
              "version": version, "date": date, "copied": copied,
              "warnings": warnings}
    out = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        print(out)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
