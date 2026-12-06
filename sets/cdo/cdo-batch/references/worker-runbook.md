# Worker runbook detail

Operational detail carved from SKILL.md; load only while executing the matching leg.

`path` checks the sprint yamls first: a sprint story resolves to the same `Channel/date` folder cdo-code-e2e derives, so a code dispatch shares one devlog — pass `--pipeline` then so the index carries cdo-code-e2e's `pipeline.steps` (its resume contract) alongside your grafted `dispatch:` block. Keys not in any sprint yaml land under the **current sprint's** `Channel/date` — devlogs follow the sprint, not the app version (`CDO/<today>` only survives when the repo has no sprint yaml at all). Then append your opening entry (`append --title "Dispatch opened" --step 2 --of 8`): card, backlog, session, what the readiness gate saw.

---

- Look up the item's backlog in `{backlog_map}`, find the dept owning it in `capabilities.yaml` (`departments.{dept}.capabilities.produce.entry`) and invoke that capability with the story key. `check` reports `produce_entry`/`dept` and flags a missing `produce` — treat `ready: false` on that reason as a pre-claim stop.
- **Pass the devlog dir with the invocation** — the producing dept journals its own decision entries (literal Before/After per file per `references/devlog-conventions.md`) into `{dir}`; standalone invocations without a dir simply skip journaling. For `code` items the dir is already the cdo-code-e2e path — the dept's pipeline writes its journal there; you add dispatch-level entries only.
- **`code` backlog special case:** `cdo-eng` owns `produce` when registered. If `cdo-eng` is absent but `cdo-code-e2e` is installed, invoke `cdo-code-e2e --story {key}` directly — the direct path is the fallback, not the preference.
- Missing dept module or missing `cdo-code-e2e` → capability gap: record outcome `blocked` with a precise reason (`cdo-eng absent`, `cdo-code-e2e not installed`) and release the lock.

Let the pipeline run — your job during it is the **heartbeat**, not interference. At each step boundary (and at least every `{stall_timeout_minutes}` on long steps) refresh the liveness timestamps, or a legitimately-slow step reads as a stall and the janitor will break your live lock:

```bash
uv run scripts/dispatch.py --orchestration-dir "{orch}" heartbeat {key} --session "{session}" --step {current-step}
```

Each heartbeat boundary is also a devlog beat: `devlog.py set {dir} produce in-progress` when the produce leg starts, `append` a short entry when it returns (invoke → outcome — the dept's own decision entries carry the detail).

---

**You own this story's whole arc.** The lock is per-story, so holding it through the legs blocks nobody — keep it and drive the chain, heartbeating at each leg boundary:

Every leg is a journal beat — `devlog.py set {dir} {leg} in-progress` on entry, `append` the outcome + `set {leg} done` (or `skipped`/`blocked`) on exit:

- `done` → invoke `cdo-quality verify {key}` (contract audit against the card) → its verdict writes `verified`/`blocked`/`killed` via this same script
- `verified` → invoke `cdo-platform ship {key}` (preview lane only) → records `shipped` — `land.py` lands the commit on the local `cdo-lane` ref **FF-only** (the new tip must descend from the old — it rebases before CAS, never lands a stale tree) and advances the local `{ship_target}` branch to the lane tip ("shipped, pending deploy"); **never pushes** — the origin publish is the Operator's `## Pre-deploy Sign-offs` → `cdo-platform push`, not yours (pre-deploy gating: pushes batch at sign-off, remote builds stop running per story). The ship commit carries the story's WHOLE record — `ship-artifacts.py` sweeps devlog/card/sessions/review/knowledge into the commit tree before `git commit`, not just the code
- `shipped` → invoke `cdo-growth feed` and `cdo-docs feed` — shipped work becomes content and docs candidates (`cdo-docs`'s `feed.py` lands unaligned `DOC{n}` items on `backlogs/docs.md`; idempotent + attempt-aware — a re-attempted story re-feeds the doc refresh, so the docs queue never silently goes stale). Knowledge extraction is NOT yours — it's a manual leg: never spawn `a-{key}` sessions and never run `cdo-academy extract` inline. `delivery-note.py pending-extract` tracks the unextracted set (per-key `delivered` state: awaiting-review | review-filed | confirmed); the Operator/Marshal decides when extraction runs — a deliberate `spawn-dispatch.py --kind academy --key {key}` spawn or `cdo-academy extract` inline. The missing `extract` stamp IS the debt signal — journal nothing extra.
- `blocked`/`killed`/`deferred` → record and stop; triage is Marshal's/watch's job — the repair path is `cdo-eng repair` → `reconfirm` puts it back in the pool. Note in your terminal report whether `ready-set.py` now shows follow-ups freed by your outcome. Mark the unrunnable legs `skipped` in the dispatch block and journal the terminal reason — a failed dispatch still gets a readable arc, not a silent gap.

If a mid-chain leg leaves the story stuck (verify never recorded, ship refused), record what happened in findings and release — a story sitting `done` forever without `verify` is an integrity anomaly the digest surfaces for Marshal.

## 5. Release

**Devlog close-out first.** Before the lock goes, the devlog must stand on its own — a reader landing from the docs sidebar gets the whole arc without you:

```bash
uv run scripts/devlog.py sweep {dir}
uv run scripts/devlog.py lint {dir}
```

---

**Session ledger note:** append your terminal report to `sessions/{key}.md` next to your spawn record — what ran, status, burn, anything the next shift needs. It must carry a **Manual QA walkthrough (draft)** section: every path the story opens or changes as step-by-step human instructions — entry route/menu, each action in order, expected result per step — covering the happy path per user role, inline branches (propose-new, empty states, validation errors), moderation/admin flows, and guards (anonymous, wrong-role, direct-URL) with their expected refusals. Real routes, real labels, real data — never `test the feature`. For non-UI stories, paths are invocations/inputs (commands, API calls, config shapes) and guards are misuse shapes (bad flags, missing config, wrong environment) — the step-by-step bar is unchanged. For a non-done terminal state (blocked/killed/deferred), the walkthrough covers the paths built so far and marks unbuilt ones as such. The r-* reviewer corrects/expands the draft into the review doc; a missing or hollow draft is a finding. `handover.md` belongs to Marshal; your ledger line is `stories.{key}.findings` plus that file.

**Delivered-review trigger (last act, any terminal state):** whether your story `shipped`, `blocked`, got `killed` or `deferred` — trigger its independent review before you exit. Successes get audited, failures get a postmortem; the Operator should see either in minutes, not on the next wake:

```bash
uv run scripts/delivery-note.py --orchestration-dir "{orch}" spawn-review {key}
```

This launches a separate worker session (`r-{key}` — Devin Cloud under `dispatch_target: cloud`, detached `devin -p` under local) that audits the delivery fresh-eyed and files Marshal's verdict onto `## Delivered`. You spawn the reviewer — you do **not** do the review: your self-report would be the worker grading its own homework. A refusal (already reviewed, already spawned, devin missing) is not your problem — a later wake catches it.
