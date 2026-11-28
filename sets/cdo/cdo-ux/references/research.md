# Capability: research — the evidence leg

Design claims need user evidence the way code claims need tests. This leg produces research artifacts: plans, scripts, syntheses — not code.

## Input

`{key}` → confirmed research item's card (`alignment/**/{key}.md`).
`{question}` → standalone research framing for a question the org needs answered — produces a plan, not a verdict.

## Produce

Pick the instrument by what's unknown:

| Unknown | Instrument | Delegate |
|---|---|---|
| whether users actually do the thing | non-leading interview script | `wondelai-mom-test` |
| what job the product is hired for | JTBD read — functional/emotional/social | `wondelai-jobs-to-be-done` |
| where to point next | opportunity tree + weekly touchpoint cadence | `wondelai-continuous-discovery` |
| what users say elsewhere | user-voice research prompt or report synthesis | `bmad-deep-recon` |

Artifact → `{orchestration_dir}/research/{key|slug}.md` — script, plan, or synthesis with the claims it supports and the ones it can't. Missing delegate → run the leg on office doctrine and flag the gap; interview scripts written from vibes fail the moment a real user sits down — say which framework was absent.

## Feeds

Research artifacts are grounding sources: `cdo-align` drafters cite them (`file:` anchors), `design` reads them before speccing flows, and a synthesis that flips a prior assumption is a doctrine candidate — flag it for Marshal's correction journal, don't quietly absorb it.

## Done means

Artifact written, path recorded, backlog line gets a `research:` pointer appended. Open questions keep their `outcome:` note on the consult/ledger line.

## Output

`{key|slug, artifact: research/{...}.md, instrument, delegates_used: [...]}` — JSON for headless callers.
