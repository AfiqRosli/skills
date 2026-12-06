#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Study a reference film: extract frames and a contact sheet so its grammar (pacing,
type, transitions, camera) can be written into docs/style_guide.md and LOOK.md.

Take the grammar, never the content, logos or characters.
Usage (from the project root): uv run <skill>/scripts/review/ref_frames.py assets/refs/launch.mp4 [every-seconds]
Writes assets/refs/<name>/frame_*.png, contact.png and cuts.txt (detected scene changes).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", help="reference film to study")
    p.add_argument("every", nargs="?", type=float, default=0.5, help="seconds between extracted frames")
    args = p.parse_args()

    src = Path(args.video)
    out = Path("assets/refs") / src.stem
    out.mkdir(parents=True, exist_ok=True)
    fps = 1 / args.every

    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src),
                    "-vf", f"fps={fps},scale=640:-2", str(out / "frame_%03d.png")], check=True)
    n = len(list(out.glob("frame_*.png")))
    rows = (n + 5) // 6
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src),
                    "-vf", f"fps={fps},scale=320:-2,tile=6x{rows}:padding=4:color=0x333333",
                    "-frames:v", "1", str(out / "contact.png")], check=True)

    # Scene changes: where the reference cuts (or doesn't) tells you its pacing.
    probe = subprocess.run(["ffmpeg", "-v", "info", "-i", str(src), "-vf", "select='gt(scene,0.3)',showinfo",
                            "-f", "null", "-"], capture_output=True, text=True)
    cuts = re.findall(r"pts_time:([0-9.]+)", probe.stderr)
    (out / "cuts.txt").write_text("\n".join(cuts) + ("\n" if cuts else ""), encoding="utf-8")
    print(f"wrote {n} frames (every {args.every}s), {out}/contact.png, and {len(cuts)} detected cuts in {out}/cuts.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
