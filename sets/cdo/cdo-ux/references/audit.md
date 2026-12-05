# Capability: audit — delegated to the specialist surface

An interface audit is a specialist domain. This office never re-implements taste — it routes the surface to the synced skill that owns it, collects findings, and lands them in the org's machinery.

## Input

`{key}` — audit the story's UX surface: read its card (`alignment/**/{key}.md`) → `touches:`/scope derive the surface → pick the delegate.
`{surface}` — a literal surface name from the table's left column — audit a system area without a story.

## Delegate table

Pick the audit skill that matches the surface — two lenses max per audit; broader coverage is a backlog item, not one pass:

| Surface | Delegate |
|---|---|
| general usability / heuristics | `wondelai-ux-heuristics` |
| confusing interactions, affordance gaps | `wondelai-design-everyday-things` |
| worst-case data / edge states | `emilkowalski-break-ui` |
| motion / animation quality | `emilkowalski-review-animations` · codebase-wide: `emilkowalski-improve-animations` |
| video / film direction, continuity, platform cutdowns | `vid-claude-motion-director` critique loop, checked against the project direction memory |
| visual craft — hierarchy, spacing, color | `wondelai-refactoring-ui` · type: `wondelai-web-typography` |
| iOS / native conventions | `wondelai-ios-hig-design` · feel: `emilkowalski-mobile-native` |
| holistic craft + accessibility | `pbakaus-impeccable` |
| landing page / site-level | `leonxlnx-taste-skill` |
| focus & simplicity verdict | `wondelai-steve-jobs-design-review` |
| perceived performance | `wondelai-high-perf-browser` · motion budget: `emilkowalski-animation-performance` |
| onboarding / retention friction | `wondelai-improve-retention` · loop design: `wondelai-hooked-ux` |
| conversion funnel | `wondelai-cro-methodology` |

Capabilities manifest lists `delegates-when-installed` — check `capabilities.yaml` (`departments.cdo-ux.delegates_probe`) for what setup probed. Missing delegate for the surface → report the audit can't run and name the skill needed; a hand-rolled design review is a fake audit — worse than none.

## Findings intake

Audit findings land on the story/item's ledger record (`--findings`). **Critical-severity findings are LINE_STOP-class** — an unusable core flow (checkout dead, signup broken, data-loss UX) additionally drops `signals/line-stop-{key}.md` so `cdo-watch intake` folds it into Marshal's queue. Polish findings are findings, not fires — don't escalate craft notes.

## Verdict shape

`{key, surface, delegates_used, findings: [{sev, summary, ref}], verdict: clean|findings|blocked}` — JSON for headless callers.
