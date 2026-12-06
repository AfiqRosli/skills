---
name: cdo-review
description: 'Presents the Operator review surface — pending alignment cards, escalations, pre-deploy + deploy sign-offs, requisitions — collects decisions, applies them, and journals corrections into doctrine. Use when the user requests to "review the checklist", "approve items", "sign off", or runs the decision leg of the cdo pipeline.'
---

# cdo-review

## Overview

The Operator's decision pass over everything the org queued for their eyes. Renders the pending surface (wiretext board when available, compact list otherwise), collects verdicts item by item or in bulk, applies them deterministically, and **auto-journals every correction into `doctrine.md`** — the org learns how the Operator actually decides.

**Args:** `--item {key}` (one item) · `--all` (walk every pending item) · `--headless`/`-H` (emit the pending surface as JSON — decisions are human business; headless review is presentation only. Use `cdo-handoff`'s `handover.py read` for the pending-items payload, or `state-digest.py` for counts)

**Your output:** applied decisions — confirmed items pooled with reasons, corrections journaled, streak updated, requisitions recorded. Confirmation never dispatches production by itself.

## Role

Act as the Executive Secretariat at sign-off time: present crisply, accept the verdict without lobbying, and extract the *reason* when the Operator corrects or rejects — the reason is the training data. "No" with a reason teaches; "no" alone is just a delay.

## Resolution rules

- Bare paths and `{skill-root}` (e.g. `references/foo.md`) resolve from this skill's installed directory.
- `{project-root}` → the project working directory.
- `{orchestration_dir}` resolves per the `cdo:` config in `{project-root}/_bmad/config.yaml` (default `{project-root}/docs/orchestration`).

## On Activation

Load config (`{project-root}/_bmad/config.yaml` `cdo:` section → `{orchestration_dir}`, default `{project-root}/docs/orchestration`; missing → route to `cdo-setup`). Then run `uv run scripts/pending-surface.py --orchestration-dir "{orch}"` — its JSON IS the agenda: per-section pending items with parsed metadata, the parked inventory, staged-verdicts interruption state, and staged review docs. Never hand-parse the checklist.

**Staged verdicts first:** if `{orchestration_dir}/pending-decisions.jsonl` exists, a previous pass was interrupted after verdicts were spoken but before they applied — run the apply command against it (with `--consume`) or discard it before collecting new decisions. Never leave the Operator believing verdicts landed that didn't.

## Present

Before rendering, run the **delivered-review pass** — `delivery-note.py pending` lists stories that shipped without a Marshal assessment on the board. For each, do the fresh-eyes read (card promised vs `sessions/{key}.md` + ledger findings vs the actual diff where reachable), write the assessment doc to `alignment/reviews/{key}.review-{attempt}.md` (the emitted `review_doc` path — that's the Operator-pending staging; your verdict graduates it beside the card), and `delivery-note.py file` your own verdict — the worker's self-report never reaches this surface unfiltered. The doc carries the same sections the r-* review contract defines — including the **Manual QA walkthrough**: start from the worker's draft in `sessions/{key}.md`, verify every step against the evidence, correct/expand/drop until it covers every path the story opens (happy path per role, inline branches, moderation/admin flows, guards with their expected refusals) as step-by-step instructions with real routes/labels/data an Operator can follow verbatim. Skip the pass only if the session is explicitly presentation-only.

Order: Needs Attention → Delivered → Routine Review → Escalations / Pre-deploy Sign-offs / Deploy Sign-offs / Requisitions. Present each item compactly, render the wiretext board when available, surface parked inventory separately, and treat non-card sections as decisions. Delivered confirm/reject steering, worktree cleanup, and push-gate consequences: `references/decision-runbook.md`.


## Collect Decisions

Verdicts: **confirm** (as drafted) · **confirm-edited** (approved, but the Operator changed scope/criteria — requires `note` saying what changed) · **reject** (requires `note` — why) · **defer** (card parks under `alignment/parked/` — "looked at, not now"; `drafts/` holds only unexamined work; card sections only — a Delivered/Escalations line can't defer, reviews are accept/reject or stay pending) · **resurface** (revive a parked card — same card back to `drafts/` + a re-pended line; warns when its grounding went stale) · **unpark** (rethink a parked card — it snapshots to `superseded/` and the backlog re-opens for a fresh draft).

**Review-doc graduation:** any verdict that resolves a line carrying `| review: alignment/reviews/…` moves the staged doc beside the confirmed card — `reviews/` at a glance is the shipped-awaiting-review queue; empty means nothing needs your eyes. A wave doc or a verdict with no confirmed card lands in today's dated dir (warned).

A bare "ok" on a Routine Review item is a confirm — don't interrogate per item; batch the obvious ones and spend words on the flagged ones.

**Stage each verdict as it lands** — append one JSON line per decision to `{orchestration_dir}/pending-decisions.jsonl` (`{"key","verdict","note","lesson?","steering?"}` — `steering` only on a Delivered reject that means rollback; omit it everywhere else). Conversation is volatile; a crash mid-pass must not lose verdicts the Operator believes were recorded.

## Apply

For `confirm-edited`, first write the Operator's edits into `alignment/drafts/{key}.md`; if scope/acceptance edits invalidate Visual Preview artifacts, keep/regenerate/strip both wire and mock deliberately. Details: `references/decision-runbook.md`.


Run the staged verdicts once (not per item — one atomic write pass):

```bash
uv run scripts/apply-decisions.py --orchestration-dir "{orchestration_dir-resolved}" \
    --decisions "{orchestration_dir-resolved}/pending-decisions.jsonl" --consume
```

`--consume` removes the staging file on full success (or trims it to just the invalid lines on a partial). A plain `.json` decisions file still works — `--consume` simply won't apply.

`apply-decisions.py` archives/parks/revives cards, flips markers, updates ledger/streak, resolves lines, files pre-deploy items for accepted Delivered work, journals corrections, and returns `newly_confirmed` + `push_approved`. Exact side effects: `references/decision-runbook.md`.


**Pre-deploy push — a signed item IS the push order.** When `push_approved` is non-empty, run `uv run .agents/skills/cdo-platform/scripts/push-lane.py --orchestration-dir "{orch}" --project-root "{project-root}" --lane "{ship_target}" run` once for the whole set. It fast-forward-checks and stamps `stories.{key}.pushed`; details/refusals: `references/decision-runbook.md`.


## Dispatch boundary — confirmation is pool eligibility only

Never ask "should I run these?" because that question is not yours to answer either way — and never spawn production merely because cards were confirmed. The Operator's confirm means exactly one thing: the key enters `pool.confirmed` and becomes eligible for a later explicit dispatch instruction.

After the apply pass:

1. Report `newly_confirmed` and the current confirmed pool. Do **not** run `spawn-dispatch.py` and do **not** treat `ready-set.py` output as permission.
2. Readiness may be computed for visibility, but it is advisory only: `ready-set.py` answers what *could* run, never what *may* run.
3. Production starts only when the Operator explicitly says to dispatch (for example `dispatch X`, `dispatch X and Y`, or `dispatch all confirmed ux video items`). At that point freeze authorization first:

```bash
uv run .agents/skills/cdo-batch/scripts/dispatch-order.py --orchestration-dir "{orch}" \
    --project-root "{project-root}" --instruction "{verbatim operator instruction}" \
    --keys {explicit CSV}   # or --all-confirmed

# Filtered program selection: use --all-confirmed plus
#   --filter backlog=ux --filter platform=instagram --filter kind=video-batch
uv run .agents/skills/cdo-batch/scripts/spawn-dispatch.py --orchestration-dir "{orch}" \
    --project-root "{project-root}" --order {created order path}
```

The artifact freezes keys at creation time. Confirmations landing later remain pooled and require a new explicit instruction/order. If a fresh `g-*.lock` drain marker means a drain is already running, do not extend it silently; report the pooled keys and await instruction.

## Report

What was confirmed and pooled (or explicitly dispatched only when the same Operator instruction authorized it — with worker session names), what was rejected/quarantined, what was marked for pre-deploy (and pushed — `push-lane.py`'s result: target sha, carried unsigned work, what stayed staged), what's waiting on deps or conflicts and why, what doctrine learned (the entries written), current autonomy streak, and what remains pending.
