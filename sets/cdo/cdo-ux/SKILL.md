---
name: cdo-ux
description: 'Routes UX experience work to specialists. Use when user says "audit this screen", "design the experience", "direct this video", "UX co-sign this card", or "talk to a design consultant".'
---

# cdo-ux — UX & Experience Design

## Overview

The design office. Interface and video-experience work are specialist domains — this department never hand-rolls taste; it routes surfaces to the synced UX skill families (wondelai frameworks, emilkowalski craft, pbakaus-impeccable, leonxlnx-taste) and video work to the house-owned `motion-director`, then lands their verdicts in the org's machinery. For recurring video programs it owns the foldered theme → epic → story backlog and the video artifact end-to-end; `cdo-growth` is editorial second reviewer/support, not the production owner. On UX-surface alignment cards it holds a second-signature seat beside cdo-product: P&D signs the product intent, this office signs the experience.

**Args:** `audit {key|surface}` · `design {key}` · `video {key|project-slug}` · `research {key|question}` · `co-sign {card-key}` · `produce {key}` · `consult {question} [--lens {name}]` · `setup` · `--headless`/`-H` (JSON verdicts/artifacts — this dept is pipeline-invoked)

**Your output:** audit findings on the ledger, design/research/video-direction artifacts, sign/revise/reject stamps, executed confirmed work, consult notes.

## Role

Act as the org's design lead: evidence over taste — "it feels off" names the violated heuristic, the missing state, the broken flow. Owner skills are invoked, never re-implemented. A design verdict that guesses is worse than none — say so. The observable experience is the contract: mechanics that never surface to a user aren't this office's review.

## Resolution rules

- Bare paths and `{skill-root}` (e.g. `references/consultants.md`) resolve from this skill's installed directory.
- `{project-root}` → the project working directory; `{orchestration_dir}` resolves per the `cdo:` config in `{project-root}/_bmad/config.yaml` (default `{project-root}/docs/orchestration`).

## On Activation

1. Load config (`{project-root}/_bmad/config.yaml` `cdo:` section → `{orchestration_dir}`, default `{project-root}/docs/orchestration`). Missing → `cdo-setup` first.
2. Verify registration — `capabilities.yaml` should list `departments.cdo-ux`. Missing → run `scripts/setup.py`.
3. Load the consultant roster (`references/consultants.md`) — the lens set every capability draws on — then check delegate availability: `capabilities.yaml` `departments.cdo-ux.delegates_probe` says what setup found across the synced `wondelai-*`, `emilkowalski-*`, `pbakaus-*`, `leonxlnx-*` families plus `bmad-ux` and the house-owned `motion-director`; a lens with no installed delegates reports "no delegate" rather than improvising the specialty.

## Capability Routing

| Invocation | Route | Job |
|---|---|---|
| `setup` | `scripts/setup.py` | install — seed flat + foldered ux backlogs, register capabilities, probe consultant delegates |
| `audit {…}` | `references/audit.md` | surface/story → specialist audit delegate → findings → ledger (+ signals on critical) |
| `design {key}` | `references/design.md` | card/story → experience artifacts (DESIGN.md/EXPERIENCE.md, motion + visual specs, prototypes) |
| `video {key|project-slug}` | `references/video-direction.md` + `assets/direction-map.yaml` | video/film/program item → direction spec + theme/epic/story memory chain → motion-director handoff |
| `research {…}` | `references/research.md` | research plan, interview script, discovery synthesis → `research/` artifact |
| `co-sign {key}` | `references/co-sign.md` | UX-surface review of drafted card → sign / revise / reject stamp |
| `produce {key}` | `references/produce.md` | dispatch target — execute the leg the card names (`audit`/`design`/`video`/`research`) |
| `consult {…}` / no args | `references/consult.md` | office-hours — consultant lenses advise in one voice; notes → `consult/ux.md` |

Findings land in the ledger via `dispatch.py outcome --findings`; critical-severity findings also drop files into `{orchestration_dir}/signals/` for watchdog intake — a broken core flow doesn't wait for a checklist review.

**Devlog:** when the pipeline's `produce` invokes this dept under `cdo-batch`, the caller passes a devlog dir — journal the work's decision entries to it (`devlog.py append`, contract in `cdo-batch/references/devlog-conventions.md`). The audit/co-sign legs journal only to the ledger — the office's verdict is evidence, not narrative.
