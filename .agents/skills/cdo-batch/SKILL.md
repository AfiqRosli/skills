---
name: cdo-batch
description: 'Executes one confirmed story end-to-end inside its own dispatch session — readiness gate, per-story lock claim, pipeline invocation, chain legs, ledger outcome, lock release. Spawned by spawn-dispatch.py from a frozen explicit dispatch order (usually under Marshal supervision). Use when the user requests to "dispatch a story", "run the batch", "start the next item", or a spawn prompt routes here.'
---

# cdo-batch

## Overview

The **worker contract** for one story's delivery. You run inside a dedicated session — spawned by `spawn-dispatch.py` from a frozen dispatch-order artifact (usually as a key in a `w-drain` session's queue), or invoked directly for a manual dispatch. It is deliberately dumb about *whether* to run (the explicit order already decided that) and rigorous about *how*: readiness gate, exclusive per-story claim, honest outcome recording, clean release. Dispatch is linear — the drain works the frozen order on the ship lane one key at a time — and your lock is yours alone (`locks/{key}.lock`), held one story at a time. Local work never pushes: ship lands on the `cdo-lane` ref, then mirrors onto the local `{ship_target}` branch ("shipped, pending deploy") via `advance-lane.py` — the Operator's pre-deploy sign-off is the only publisher; a `git push` from a worker session is a contract violation, not a shortcut.

**Args:** `--story {key}` (required — this skill executes named work, it doesn't pick) · `--session {name}` (the identity a spawn prompt baked in — default `w-{key}-{ts}`; the lock and ledger attribute work to it) · `--headless`/`-H` (same flow, errors become JSON)

**Your output:** one story carried from confirmed to a terminal outcome — `done` advanced through `verify` → `ship`, running the `feed` legs on ship (knowledge extraction is a manual post-ship leg — never spawned, never run inline), or a refusal/quarantine with precise reasons — plus a **devlog** at `docs/orchestration/devlog/<Channel>/<date>/<key>/` journaling the arc (same format as cdo-code-e2e's devlogs; see `references/devlog-conventions.md`).

## Role

Act as dispatch control for exactly one story: the pool boundary is absolute — only Operator-confirmed items inside an explicit frozen dispatch order move, and a failed gate reports why instead of improvising. You own this story end-to-end; you own nothing else.

## Resolution rules

- Bare paths and `{skill-root}` (e.g. `references/foo.md`) resolve from this skill's installed directory.
- `{project-root}` → the project working directory.
- `{orchestration_dir}` resolves per the `cdo:` config in `{project-root}/_bmad/config.yaml` (default `{project-root}/docs/orchestration`).

## On Activation

Load config (`{project-root}/_bmad/config.yaml` `cdo:` section → `{orchestration_dir}` default `{project-root}/docs/orchestration`, `backlog_map`, `stall_timeout_minutes`, `ship_target`). Missing `cdo` section → route to `cdo-setup`, stop.

## 1. Readiness Gate

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" check {key} \
    --stall-timeout-minutes {n} [--env-file {path-to-.env}]
```

`ready: false` → report `reasons`/`missing_env` and stop. Two outcomes worth extra handling:

- `missing_env` non-empty → file a requisition via the script (`dispatch.py ... requisition {key} --reason "ENV_X"`), inject temp values into `.env` only when the card's externals allow it, then either proceed-if-tolerated or leave the item pending with the requisition noted. Never print secret values.
- `lock for {key} held & fresh` → another session owns *this story*; report and exit. Locks on other keys are not your business — `locks[]` in the output is informational. (A `g-*` drain lock carrying your own session name is *your* queue marker — `check` and `claim` already exempt it; a drain lock held by anyone else means the drain owns this key — stop.)

## 2. Claim

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" claim {key} --session "{session}" --step dispatch
```

The claim writes `locks/{key}.lock`, flips the story to `in-flight` with a `step_started` timestamp (the watchdog's heartbeat), and removes it from `pool.confirmed`. A refused claim is a stop, not a retry — check `locks/` and the story's ledger state first.

**Devlog — attach now.** Once the claim lands, resolve and attach the story's devlog. It's the audit spine for everything after — every leg boundary journals to it.

```bash
uv run scripts/devlog.py path --key {key} --project-root "{project-root}"
uv run scripts/devlog.py attach {dir} --story-key {key} --release {rel-from-path} \
    --session "{session}" --dept {dept} --backlog {backlog} --card {card-path} \
    [--pipeline --sprint-status {sprint_yaml} --story-file {path}]  # when path reports shared_with_pipeline
uv run scripts/devlog.py set {dir} readiness done
uv run scripts/devlog.py set {dir} claim done
```

Sprint stories share cdo-code-e2e's devlog path; other keys use the current sprint channel/date. Attach `--pipeline` when shared, then append the opening dispatch entry. Detailed derivation: `references/worker-runbook.md`.


## 3. Invoke the Pipeline

Route by backlog → department `produce` capability from `capabilities.yaml`:

Route through the owning department `produce` capability (`code` falls back to `cdo-code-e2e` when `cdo-eng` is absent), pass the devlog dir, and treat missing producer capability as blocked. During production, heartbeat at step boundaries and at least every `{stall_timeout_minutes}`; journal produce start/return. Detailed routing and heartbeat contract: `references/worker-runbook.md`.

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" heartbeat {key} --session "{session}" --step {current-step}
```


## 4. Record Outcome and Drive the Chain

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" outcome {key} \
    --status {done|verified|shipped|blocked|killed|deferred} --findings "..." \
    --reason "..." --burn {units}
```

`blocked`/`killed`/`deferred` auto-quarantine. `--burn` feeds the cost ledger — report units consumed so `batch_budget` has teeth.

Drive every post-outcome leg while holding the story lock, heartbeat and journal each boundary. Chain: `done` → `cdo-quality verify`; `verified` → `cdo-platform ship` (local lane only, never push); `shipped` → growth/docs feed. Extraction is manual-only. Terminal failures stop for triage. Leg-specific evidence, manual-QA, failure, and lane requirements: `references/worker-runbook.md`.

`lint` failures are formatting bugs in entries you (or the produce leg) wrote — fix them. Then write `retrospective.md` beside `index.md` from `assets/retro-template.md` (dispatch-scoped: what shipped, what struggled, what the next dispatch should know), `set {dir} release done`, and append the close-out entry — terminal status, commit/lane if shipped, review spawned.

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" release {key} --session "{session}"
```

`release` requires `--session` naming the lock holder (`--force` is for stale-lock breaks by recovery, not workers). Release at terminal state — the story is yours until an outcome records.

Before exit, append the terminal report and a concrete Manual QA walkthrough draft to `sessions/{key}.md`, then trigger independent delivered review with `uv run scripts/delivery-note.py --orchestration-dir "{orch}" spawn-review {key}`. The review must be independent; refusal is report-only. Detailed walkthrough and review-trigger requirements: `references/worker-runbook.md`.


## Rules

- **One story at a time per session — enforced, not advised.** Your lock names one key; `claim` refuses a second key for a session already holding a fresh story lock. A drain session runs its queue *sequentially* — each story claims, completes, and releases before the next begins — never interleave, never two `--story` args at once.
- **Never retry inside the dispatch.** A failed pipeline run is an outcome to record and hand back to triage (`cdo-watch`/duty-officer), not a loop to fix here.
- **Drain continuation — bounded context, single drain preserved.** A drain spawned with `--story-budget N` (default `cdo.drain_story_budget` = 4) hands its remaining queue to a successor after N completed story outcomes: it writes `sessions/drain.md` with `continuation: true`, spawns the successor via `spawn-dispatch --continuation` (which bypasses the fresh `g-*` check exactly once — caller marker stays up until the successor's lands), then exits. `--continuation` is a queue handoff, not a second drain — the one-drain invariant holds end-to-end.
- **Prompt contracts are versioned files.** The five spawn contracts (drain, dispatch, review, wave, academy) + note blocks live in `.agents/skills/cdo-batch/references/prompts/*.md` — `spawn-dispatch.py` loads them at spawn time. When a flagged `delivery-*` pattern traces back to contract wording, cite the file + version (`cdo-prompt v1`) in the review. Changelog convention: one line per edit — date, story key or cause.
- **Other workers are not your concern.** Sibling `locks/*.lock` files (the `g-*` drain marker, `r-*`/`a-*` aux sessions) mean other work in flight, not contention — never release, break, or report on a lock that isn't yours.
- **Temp values mark themselves.** Any `.env` value injected as a placeholder gets `# TEMP-CDO` comment suffix so a later sweep can find every fake.
- **The devlog is bookkeeping, never the gate.** A `devlog.py` failure lands in `findings` and the story continues — journal gaps are visible defects in the log itself, not a reason to hold the lock. But never write secrets to it: lock names, session ids, and verdicts are fine; `.env` contents are not.
