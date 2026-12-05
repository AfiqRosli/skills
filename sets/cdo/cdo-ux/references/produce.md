# Capability: produce — the dispatch target

A confirmed `ux.md` item IS work: an audit to run, a spec to write, a research plan to execute. `cdo-batch` routes here via `backlog_map` — the card decides which leg runs.

## Input

`{key}` → confirmed ux item. Read its card (`alignment/YYYY/MM/DD/{key}.md`) — the card's scope names the leg: a surface to audit runs `audit`, an experience/interface spec runs `design`, a film/ad/social-video deliverable runs `video`, a research plan or synthesis runs `research`. A card naming several legs runs them in the card's order — research before design/video, design/video before audit on the same surface.

## Contract

- **Stay on the card.** The alignment card is the scope boundary; craft widening discovered mid-run is a finding, not a license. Drift-checkable work cites its card.
- **Artifacts, not merges.** This dept produces spec/research/findings files — it does not edit product code. A confirmed item that turns out to need code changes is a `blocked` outcome with the engineering handoff named, never a quiet pivot into `cdo-eng` work.
- **Outcome to the ledger.** `dispatch.py outcome --status verified` only when the card's ACs are met — a beautiful spec the card didn't ask for is still a miss.

## Devlog

Journal decision entries to the devlog dir when the caller passes one; standalone runs skip.

## Output

`{key, legs_run: [...], artifacts: [...], delegates_used: [...], outcome}` — JSON for headless callers.
