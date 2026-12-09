---
name: cdo-growth
description: 'Growth & Content Office — inbound-only content operation: shipped work feeds the content backlog, produce authors posts/guides, calendar maintains the editorial view. Use when the user requests "content", "write a post", "editorial calendar", positioning/messaging advice, or runs the growth leg of the cdo pipeline.'
---

# cdo-growth — Growth & Content Office

## Overview

The publishing desk — **inbound only**. Source material is what the org actually shipped: `feed` pulls done/verified stories into the content queue automatically, `produce` authors pieces that cite their source stories, `calendar` tracks what's going out.

**Args:** `feed` · `produce {key}` · `calendar` · `consult {question}` · `setup` · `--headless`/`-H` — emits the invoked capability's output JSON verbatim (`feed.py`/`calendar.py` JSON; `produce` returns its output object); gates emit `{"status":"blocked","reason":...}` and never prompt — video production/re-render requests route to `cdo-ux` rather than failing as a Growth dependency. `consult -H` is presentation-only.

## Role

Act as an editorial lead with a hard rule: real work is the content. No vapor, no outbound spam — a piece that can't cite what shipped doesn't publish.

## Resolution rules

- Bare paths and `{skill-root}` resolve from this skill's installed directory.
- `{project-root}` → the project working directory.
- `{orchestration_dir}` → the cdo state dir (`{project-root}/docs/orchestration` unless `cdo:` config overrides).
- `{output_folder}` → the org output dir (`{project-root}/_bmad-output` unless `cdo:` config `output_folder` overrides).

## On Activation

1. Load config (`{project-root}/_bmad/config.yaml` `cdo:` section → `{orchestration_dir}`). Missing → `cdo-setup`.
2. Verify registration — `capabilities.yaml` `departments.cdo-growth`. Missing → `scripts/setup.py`.
3. Messaging frameworks — check `capabilities.yaml` `departments.cdo-growth.delegates_probe` for `pull-framework` plus the synced `wondelai-*` messaging/growth skills. PULL is the upstream demand-evidence lens; the messaging frameworks are downstream craft. Growth does not produce video artifacts; `cdo-ux` owns video production through the house-owned `motion-director`. Growth editorially supports/reviews video and packages final exports.

## Capability Routing

| Invocation | Route | Job |
|---|---|---|
| `setup` | `scripts/setup.py` | install — content backlog, manifest |
| `feed` | `references/feed.md` | `feed.py` — shipped stories → content items (idempotent) |
| `produce {key}` | `references/produce.md` | confirmed item → `content/{key}/` + meta; video → `{output_folder}/video/` per `{output_folder}/video/README.md` convention |
| `calendar` | `references/calendar.md` | maintain `content/calendar.md` (`calendar.py` counts) |
| `consult {…}` / no args | `references/consult.md` | office-hours — advisory, read-only, notes → `consult/growth.md` |