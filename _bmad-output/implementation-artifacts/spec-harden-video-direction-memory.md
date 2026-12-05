---
title: 'Harden video-direction memory and operating contract'
type: 'bugfix'
created: '2026-12-05'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The cdo-ux video-direction integration has the right ownership split, but its memory contract is not deterministic or complete, runtime path/export ownership is ambiguous, headless approval behavior is undefined, scanner noise hides real signal, and several prompt lines add ceremony rather than behavior.

**Approach:** Fix the fourteen accepted analysis findings in place. Make the template the single memory schema source, give `direction_memory.py` canonical slugging, schema-derived validation, keyed updates for locked direction/platform/scene/export rows, and atomic writes; resolve the video policy map when setup registers capabilities; define export handoff and headless blocked/conflict behavior; trim the frontmatter, delegate-process duplication, and false sequence numbering; ignore generated `.analysis` content in path scans; add small routing/memory eval cases. Follow the workflow-builder canon, skill principles, and script standards without adding ceremony.

</frozen-after-approval>

## Implementation Notes

- Implemented `direction_memory.py` as the memory write surface: canonical `slugify`/`--from-key`, config-aware orchestration resolution, template-derived validation and artifact keys, keyed `upsert` rows, atomic memory writes, and slug/filename validation.
- Added structured `exports` memory rows, made the template the single schema source, removed the duplicated direction-map section list, and aligned memory placeholder spelling.
- Made setup resolve `policy-map` to `{project-root}/sets/cdo/cdo-ux/assets/direction-map.yaml`, validate the target exists, and re-register the project capabilities.
- Rewrote the video reference around the memory, headless, export-handoff, and boundary contracts; trimmed the frontmatter, delegate-process duplication, and false sequence numbering.
- Added `evals/cases.json`; taught `scan-path-standards.py` to ignore generated `.analysis` artifacts and added scanner tests.
- The blind-hunter review subagent could not launch because no API providers are available; review was performed inline instead. No commit was made because the user chose to proceed in-place without committing.

## Review Triage Log

- medium — the first policy-map fix was still root-ambiguous as a bare project-relative path; patched setup to write the explicit `{project-root}/...` form and test it.
- medium — `{project_slug}` and `{project-slug}` spellings diverged across the memory contract; patched the manifest and direction map to one spelling.
- medium — artifact keys were still duplicated in the script and template; patched `link` validation to derive available keys from the template.
- medium — malformed project config silently redirected memory to the default orchestration path; patched config parsing to fail instead of guessing.
- medium — the old quality-gate name implied any confirmed card satisfied shot-list approval; patched the gate to `explicit_shotlist_approval_present` and aligned the headless contract.
- low — the memory schema version remained stale after adding exports; patched the template to schema version 2.
- low — the memory contract named a locked look but had no field for it; patched `locked_direction.look`.
- low — memory validation did not catch a filename/slug mismatch; patched validation and tests.
- low — setup could register a missing policy-map asset; patched an existence check before registration.
