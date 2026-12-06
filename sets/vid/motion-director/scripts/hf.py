#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Shared plumbing for Motion Director pipeline scripts.

One place owns the HyperFrames version pin, the Windows-safe subprocess shim
(npx/npm are .cmd batch files and cannot exec directly on Windows), project.json
reading, and sibling-script invocation through uv so PEP 723 deps resolve.
Not a CLI — imported by the pipeline scripts.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HF_VERSION = os.environ.get("HF_VERSION", "0.8.86")
SKILL_DIR = Path(__file__).resolve().parent.parent


def hf_cmd(*args):
    """The pinned hyperframes npx invocation."""
    return ["npx", "--yes", f"hyperframes@{HF_VERSION}", *[str(a) for a in args]]


def run(cmd, check=True, capture=False, stdout=None, stderr=None):
    """Run a command list. On Windows, batch shims (.cmd/.bat) need the cmd shell.
    stdout/stderr may be redirected by executor machine-result modes."""
    args = [str(c) for c in cmd]
    shell = False
    if os.name == "nt":
        exe = shutil.which(args[0])
        shell = bool(exe) and exe.lower().endswith((".cmd", ".bat"))
    kw = {"check": check, "shell": shell}
    if capture:
        kw.update(capture_output=True, text=True)
    else:
        if stdout is not None:
            kw["stdout"] = stdout
        if stderr is not None:
            kw["stderr"] = stderr
    return subprocess.run(args, **kw)


def project():
    return json.loads(Path("project.json").read_text(encoding="utf-8"))


def has_music():
    return bool(project().get("music"))


def has_cues():
    try:
        return len(json.loads(Path("docs/cues.json").read_text(encoding="utf-8"))) > 0
    except (OSError, json.JSONDecodeError):
        return False


def sibling(script, *args):
    """Invoke a sibling pipeline script through uv, so its PEP 723 deps resolve.

    script is the path relative to scripts/, e.g. "audio/mix.py".
    """
    return ["uv", "run", str(SKILL_DIR / "scripts" / script), *[str(a) for a in args]]


def shells(*args, stdout=None):
    """Regenerate index.html from project.json for a format (and optional --solo scene)."""
    run(["node", str(SKILL_DIR / "scripts" / "shells.mjs"), *[str(a) for a in args]], stdout=stdout)


def ffprobe(entry, video, stream=None):
    cmd = ["ffprobe", "-v", "error"]
    if stream:
        cmd += ["-select_streams", stream]
    cmd += ["-show_entries", entry, "-of", "csv=p=0", str(video)]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)
