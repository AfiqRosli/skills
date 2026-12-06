#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24"]
# ///
"""Smoke test: prove the pipeline before building a real film.

Usage (from the project root): uv run <skill>/scripts/smoke_test.py
  1. Determinism: the same frame rendered twice is byte-identical.
  2. Check: HyperFrames check passes.
  3. Sound sync: a test beep placed at 1.0s lands within 10 ms in the final MP4.
Writes out/smoke.png (first, middle and last frames side by side).
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from hf import hf_cmd, project, run, sibling


def frame_hash(video, at, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", str(video),
                    "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", str(out)], check=True)
    return hashlib.md5(Path(out).read_bytes()).hexdigest()


def machine_result(check_rows, artifacts):
    failed = [row["label"] for row in check_rows if not row["ok"]]
    return {"status": "failed" if failed else "ok", "command": "smoke_test",
            "artifacts": artifacts if not failed else [],
            "checks": check_rows,
            "errors": failed,
            "fix": "inspect stderr and fix the failed pipeline prerequisite checks" if failed else ""}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true",
                    help="emit one final machine-result object on stdout; progress goes to stderr")
    args = ap.parse_args()
    progress = sys.stderr if args.json else sys.stdout
    smoke = Path("out/.smoke")
    smoke.mkdir(parents=True, exist_ok=True)
    check_rows = []

    print("== 1/3 HyperFrames check", file=progress)
    check_ok = run(hf_cmd("check"), check=False, capture=True).returncode == 0
    check_rows.append({"label": "hyperframes-check", "ok": check_ok,
                       "fix": "run npx hyperframes check" if not check_ok else ""})
    print("  ✓ check passed" if check_ok else "  ✗ check failed (run: npx hyperframes check)",
          file=progress)

    print("== 2/3 Determinism (render twice, compare the middle frame)", file=progress)
    determinism_ok = False
    determinism_fix = ""
    try:
        dur = project()["duration"]
        mid = dur / 2
        hashes = []
        for i in (1, 2):
            run(hf_cmd("render", "-q", "draft", "-o", str(smoke / f"run{i}.mp4")), capture=True)
            hashes.append(frame_hash(smoke / f"run{i}.mp4", mid, smoke / f"frame{i}.raw"))
        determinism_ok = hashes[0] == hashes[1]
        if not determinism_ok:
            determinism_fix = f"frame at {mid:.3f}s differs between renders: something depends on time, randomness or the network"
    except Exception as e:
        determinism_fix = f"determinism render/check failed: {e}"
        try:
            dur = project().get("duration", 0) if Path("project.json").is_file() else 0
        except Exception:
            dur = 0
        mid = dur / 2
    check_rows.append({"label": "determinism", "ok": determinism_ok, "fix": determinism_fix})
    if determinism_ok:
        print(f"  ✓ frame at {mid:.3f}s identical across renders", file=progress)
    else:
        print(f"  ✗ {determinism_fix}", file=progress)

    artifacts = []
    if determinism_ok:
        last = max(0, dur - 0.05)
        try:
            for t in (0, mid, last):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(smoke / "run1.mp4"),
                                "-frames:v", "1", "-vf", "scale=-1:360", str(smoke / f"f_{t}.png")], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y",
                            "-i", str(smoke / "f_0.png"), "-i", str(smoke / f"f_{mid}.png"), "-i", str(smoke / f"f_{last}.png"),
                            "-filter_complex", "hstack=inputs=3", "out/smoke.png"], check=True)
            artifacts.append("out/smoke.png")
            print("  first / middle / last frames: out/smoke.png", file=progress)
        except Exception as e:
            check_rows.append({"label": "smoke-contact-image", "ok": False, "fix": str(e)})
            print(f"  ✗ smoke image extraction failed ({e})", file=progress)

    print("== 3/3 Sound sync (test beep at 1.0s)", file=progress)
    sound_ok = False
    sound_fix = ""
    if determinism_ok:
        try:
            sound_sync_ok(dur, progress)
            sound_ok = True
            print("  ✓ sound lands on time", file=progress)
        except Exception as e:
            sound_fix = f"sound sync failed ({e})"
            print(f"  ✗ {sound_fix}", file=progress)
    else:
        sound_fix = "skipped because determinism render did not produce the input video"
        print(f"  ✗ {sound_fix}", file=progress)
    check_rows.append({"label": "sound-sync", "ok": sound_ok, "fix": sound_fix})

    result = machine_result(check_rows, artifacts)
    if args.json:
        print(json.dumps(result))
    else:
        print("Smoke test passed." if result["status"] == "ok" else "Smoke test failed.")
    return 0 if result["status"] == "ok" else 1


def sound_sync_ok(dur, progress=sys.stdout):
    """Place a beep at 1.0s in a sandbox project and verify it lands within 10 ms."""
    import numpy as np

    sbox = Path("out/.smoke/audio")
    shutil_rmtree(sbox)
    (sbox / "docs").mkdir(parents=True)
    (sbox / "out").mkdir(parents=True)

    sr = 48000
    t = np.arange(int(0.12 * sr)) / sr
    beep = (np.sin(2 * np.pi * 1000 * t) * np.exp(-t * 25) * 0.8).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1",
                    "-i", "-", str(sbox / "beep.wav")], input=beep.tobytes(), check=True)
    (sbox / "project.json").write_text(json.dumps({"duration": dur, "fps": 30, "bpm": 120, "beatOffset": 0}), encoding="utf-8")
    (sbox / "docs/cues.json").write_text(json.dumps([{"t": 1.0, "sound": "beep"}]), encoding="utf-8")

    import shutil
    shutil.copy("out/.smoke/run1.mp4", sbox / "out/v.mp4")

    def in_sandbox(cmd):
        # sandbox-relative sibling invocations run with cwd inside the sandbox
        return subprocess.run(cmd, cwd=sbox, capture_output=True, text=True)

    for step in [
        sibling("audio/kit.py", "."),
        sibling("audio/mix.py"),
        sibling("audio/mux.py", "out/v.mp4"),
    ]:
        res = in_sandbox(step)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or f"step failed: {' '.join(map(str, step))}")

    res = in_sandbox(sibling("audio/verify.py", "out/v.final.mp4"))
    print("  " + res.stdout.strip().replace("\n", "\n  "), file=progress)
    if res.returncode != 0:
        raise RuntimeError("verify.py reported sync drift")


def shutil_rmtree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
