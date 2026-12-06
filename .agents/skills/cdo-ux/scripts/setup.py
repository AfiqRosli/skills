#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6.0"]
# ///
"""cdo-ux department installer — deterministic half.

  1. verifies the cdo core is installed (orchestration dir exists)
  2. seeds `backlogs/ux.md` plus the foldered `backlogs/ux/{theme}/{epic}.md`
     video-program structure (skip existing files)
  3. merges `assets/dept-manifest.yaml` into `{orchestration_dir}/capabilities.yaml`
  4. registers the dept help row and recursive ux backlog root in backlog_map
  5. probes delegate skills — the consultant roster spans the synced
     wondelai/emilkowalski/pbakaus/leonxlnx families plus bmad-ux and motion-director

Usage:
  uv run setup.py --project-root /path/to/project [--orchestration-dir PATH]
      [--assets-dir PATH] [-o result.json]

Exit codes: 0=installed, 1=prereq missing, 2=runtime error
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("error: pyyaml is required (PEP 723 dependency)", file=sys.stderr)
    sys.exit(2)

DEPT = "cdo-ux"
HELP_ROW = (
    'cdo-ux,cdo-ux,UX & Experience Design,UX,'
    '"Audit interfaces via delegated UX specialists, produce experience '
    'artifacts, direct video with project memory, co-sign UX-surface cards.",workflow,'
    '"audit|design|video|research|co-sign|setup",dispatch,cdo-batch,,false,'
    'docs/orchestration/capabilities.yaml,'
    '"UX findings, experience/video specs, direction memory, research artifacts, co-sign stamps"\n'
)

def portable_path(path: Path, root: Path) -> str:
    """Return a project-relative path when possible; otherwise an exact local path."""
    resolved = path.resolve()
    try:
        return "{project-root}/" + resolved.relative_to(root).as_posix()
    except ValueError:
        return str(resolved)


def resolve_capability_assets(manifest: dict, assets: Path, root: Path) -> None:
    """Resolve skill-local asset references before capabilities leave the skill."""
    video = (manifest.get("capabilities") or {}).get("video") or {}
    policy = video.get("policy-map")
    if not policy:
        return
    candidate = Path(str(policy))
    if not candidate.is_absolute():
        candidate = assets.parent / candidate
    if not candidate.is_file():
        raise FileNotFoundError(f"policy-map not found: {candidate}")
    video["policy-map"] = portable_path(candidate, root)


def collect_delegates(manifest: dict) -> list:
    """Ordered unique union of every capability's delegates-when-installed —
    the dept manifest is the canonical roster; this list is derived, not kept."""
    seen, out = set(), []
    for cap in (manifest.get("capabilities") or {}).values():
        for name in (cap or {}).get("delegates-when-installed") or []:
            if name not in seen:
                seen.add(name)
                out.append(name)
    return out


def parse_args():
    p = argparse.ArgumentParser(description="Install the cdo-ux department.")
    p.add_argument("--project-root", required=True)
    p.add_argument("--orchestration-dir",
                   help="default: {project-root}/docs/orchestration")
    p.add_argument("--assets-dir",
                   default=str(Path(__file__).parent.parent / "assets"))
    p.add_argument("--skill-dirs", default=".agents/skills,.devin/skills",
                   help="comma-separated dirs to probe for delegate skills")
    p.add_argument("--verbose", action="store_true",
                   help="print install progress details to stderr")
    p.add_argument("-o", "--output")
    return p.parse_args()


def emit(result: dict, code: int, out: str):
    blob = json.dumps(result, indent=2)
    if out:
        Path(out).write_text(blob, encoding="utf-8")
    else:
        print(blob)
    sys.exit(code)


def main():
    args = parse_args()
    root = Path(args.project_root).resolve()
    orch = Path(args.orchestration_dir).resolve() if args.orchestration_dir \
        else root / "docs" / "orchestration"
    assets = Path(args.assets_dir)

    if not orch.is_dir():
        emit({"status": "blocked",
              "errors": [f"cdo core not installed — no orchestration dir at {orch}. "
                         "Run cdo-setup first."]}, 1, args.output)

    manifest_path = assets / "dept-manifest.yaml"
    caps_path = orch / "capabilities.yaml"
    if not manifest_path.is_file():
        emit({"errors": [f"dept-manifest.yaml missing from {assets}"]}, 2, args.output)
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    resolve_capability_assets(manifest, assets, root)
    delegates = collect_delegates(manifest)

    seeded, skipped = [], []
    seed_root = assets / "seeds" / "backlogs"
    target_root = orch / "backlogs"
    target_root.mkdir(parents=True, exist_ok=True)
    if seed_root.is_dir():
        for seed in sorted(p for p in seed_root.rglob("*.md") if p.is_file()):
            rel = seed.relative_to(seed_root)
            target = target_root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            display = f"backlogs/{rel.as_posix()}"
            if target.is_file():
                skipped.append(display)
            else:
                shutil.copyfile(seed, target)
                seeded.append(display)

    # probe delegates first — results persist into capabilities.yaml so runtime
    # readers don't re-probe the filesystem on every activation
    found, missing = [], []
    for skill in delegates:
        hit = any((root / d / skill / "SKILL.md").is_file()
                  for d in args.skill_dirs.split(","))
        if skill == "motion-director" and hit:
            # The public folder name collides with the upstream project. Accept only
            # the house-owned copy: vendored house changelog plus layout-engine docs.
            hit = any((root / d / skill / "CHANGELOG.md").is_file()
                      and "-house" in (root / d / skill / "CHANGELOG.md").read_text(encoding="utf-8", errors="replace")
                      and (root / d / skill / "references" / "layout.md").is_file()
                      for d in args.skill_dirs.split(","))
        (found if hit else missing).append(skill)
    manifest["delegates_probe"] = {"available": found, "missing": missing}
    if args.verbose:
        print(f"delegates available={len(found)} missing={len(missing)}", file=sys.stderr)
    caps = yaml.safe_load(caps_path.read_text(encoding="utf-8")) or {} \
        if caps_path.is_file() else {}
    caps.setdefault("departments", {})[DEPT] = manifest
    caps_path.write_text(yaml.safe_dump(caps, sort_keys=False), encoding="utf-8")

    # make the dept's backlog visible to cdo-align — merge backlog_map
    cfg_path = root / "_bmad" / "config.yaml"
    if cfg_path.is_file():
        cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        bm = cfg.setdefault("cdo", {}).setdefault("backlog_map", {})
        stem = Path(str(manifest.get("backlog", DEPT.replace("cdo-", "")))).stem
        changed = False
        if bm.get(stem) != f"backlogs/{stem}.md":
            bm[stem] = f"backlogs/{stem}.md"  # legacy flat compatibility/index
            changed = True
        # The foldered program tree is a live recursive root — new theme/epic
        # files are discovered without another config edit.
        if bm.get(f"{stem}-programs") != f"backlogs/{stem}":
            bm[f"{stem}-programs"] = f"backlogs/{stem}"
            changed = True
        if changed:
            cfg_path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")

    help_csv = root / "_bmad" / "module-help.csv"
    help_registered = False
    if help_csv.is_file():
        lines = help_csv.read_text(encoding="utf-8").splitlines(keepends=True)
        for i, line in enumerate(lines):
            if line.startswith("cdo-ux,"):
                if line != HELP_ROW:
                    lines[i] = HELP_ROW
                    help_csv.write_text("".join(lines), encoding="utf-8")
                    help_registered = True
                break
        else:
            with open(help_csv, "a", encoding="utf-8", newline="") as f:
                f.write(HELP_ROW)
            help_registered = True

    emit({
        "status": "installed",
        "dept": DEPT,
        "seeded": seeded,
        "skipped_existing": skipped,
        "capabilities_registered": sorted(
            (manifest.get("capabilities") or {}).keys()
        ),
        "delegates": {"available": found, "missing": missing},
        "help_registered": help_registered,
        "design_ready": "bmad-ux" in found,
        "consultant_coverage": round(len(found) / len(delegates), 2)
            if delegates else 0,
    }, 0, args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
