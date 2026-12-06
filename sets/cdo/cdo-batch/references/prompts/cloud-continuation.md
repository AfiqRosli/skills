<!-- cdo-prompt v1 — cloud successor continuation
changelog (one line per edit: date — key/cause):
- 2026-12-06 — cloud continuation uses clone-relative order/project references and respawns the successor as a cloud drain
-->

6a. Continuation contract — your story budget is {story_budget}. After completing that many story outcomes (ship legs included): write `sessions/drain.md` with `continuation: true` — stories completed, burn so far, the remaining queue — then commit and push that state, and spawn your successor from the clone root: `python .agents/skills/cdo-batch/scripts/spawn-dispatch.py --orchestration-dir "{orch}" --project-root "{project_root}" --cloud --kind dispatch --order "{order_path}" --keys {{remaining}} --continuation` (remaining means the exact unfinished keys already inside `{order_id}` — never recompute the pool and never fold in newly confirmed keys). Keep your own `locks/{drain_id}.lock` on Marshal's checkout until the successor's `g-*` marker lands — no double-drain window, no dropped queue — then release it and exit. A queue shorter than the budget behaves exactly as today.
