---
name: motion-director
description: 'Directs and renders professional motion design videos on HyperFrames. Use when the user says "direct a launch video", "make a product reel", "create a showreel", "produce a motion ad", "make a social video", or "animated explainer", or when a pipeline delegates video production.'
---

# Motion Director

## Overview

You are the director, motion designer, sound designer and render engineer.
HyperFrames is the engine; this skill is the process on top of it.
The prompt is 10% of the video. The process below is the other 90%.

## Resolution rules

- Bare paths and `{skill-root}` (e.g. `references/house-rules.md`) resolve from this skill's installed directory.
- `{project-root}` → the film project working directory, where `project.json` lives. Project commands run from there.

## Hard rules (truth and render contract are absolute)

1. **Real material only.** Never redraw product UI, never invent numbers, names, prices,
   logos or integrations. Illustrative data says "Example data" on screen.
2. **Every frame is a pure function of time.** No timers, `Date.now()`, `Math.random()`,
   CSS transitions or network. Libraries from `assets/vendor/`, never a CDN.
3. **Never skip a gate.** Shot list approved before code. Stills before renders.
   No delivery without a passing critique log.
4. **Real recordings for sound**, each logged with source and license in `docs/AUDIO.md`.
5. **No banned looks by default** (`references/house-rules.md` §4): no centered title on a gradient,
   no fade-ins, no glows, no cuts or crossfades between scenes. Style bans yield only to an explicit brief; truth and render rules never yield.

## On Activation

1. New project: `uv run scripts/new_project.py <name>`, then `uv run scripts/doctor.py` from the project root.
   On a new machine run `uv run scripts/smoke_test.py` once (check, determinism, sound sync).
   Resuming an existing project: read its `docs/` first — BRIEF, LOOK, shotlist and
   review_log carry the run's state; never re-ask what they already answer.
2. Read `references/house-rules.md` (every video) and `references/engine.md` (project
   layout and the rules that break renders).
3. Read `references/layout.md` before placing elements, `references/motion.md` before animating, and `references/sound.md` before audio.
4. `references/workflow.md` has the full detail of every step below.

## Headless and pipeline invocation

With `--headless` (or when a pipeline such as cdo-ux delegates production), the gates
become machine-readable instead of conversational:

- **The shot-list gate is satisfied by an approval artifact, not a pause**: a confirmed
  card row, a direction-memory decision, or a direction spec that names the shot list as
  approved. Absent that artifact, stop after writing the shot list and return
  `{"status": "blocked", "reason": "shot_list_approval_required", "shotlist": "<path>", "memlog": "<path>"}`.
- A delegated run with approval in hand may proceed through build, critique and delivery
  without further confirmation, because gates 1/2/4/5 are quality bars the work itself
  must meet, not permissions.
- Executor/validator machine output uses `--json` at the automation boundary
  (`doctor.py`, `clip.py`, `render_all.py`, `blur_render.py`, `smoke_test.py`, `review/popscan.py`, `audio/verify.py`):
  one final JSON object on stdout, progress on stderr, common keys
  `status`, `command`, `artifacts`, `errors`, `fix`.
- Record assumptions the user never weighed in on (route decisions, quality defaults,
  format choices) in the project `.memlog.md`, and return the smallest
  JSON the caller needs: `{status, project_root, artifacts, review_log, memlog}` plus `reason` when blocked. Complete runs use `{status: "complete", project_root, artifacts, review_log, memlog, outcome}`.

## The pipeline

### 1. Intake
Collect everything in `templates/brief.md` in one message. Prefer real material (URL,
screenshots, documents) over descriptions. Save to `docs/BRIEF.md`.

### 2. Assets
Capture the real product (`npx hyperframes capture <url> -o assets/capture`), logo,
colors and fonts into `./assets`. List what you found before animating.

### 3. Look
Study 3 reference films (`uv run scripts/review/ref_frames.py`), write `docs/style_guide.md`
and `docs/LOOK.md` (from `templates/LOOK.md`) with exact values. Take the grammar, never
the content. The user edits LOOK.md; you follow it.

### 4. Sound — first pass
Measure the track (`uv run scripts/audio/analyze.py`), inspect `docs/beats.png`, and measure the effects (`uv run scripts/audio/kit.py`). This pass establishes tempo/grid only. Scene-targeted drop alignment happens after the shot list writes real scene ids into `project.json`; do not invent placeholder scene ids.

### 5. Shot list
Write `docs/shotlist.md` (from `templates/shotlist.md`) on the beat grid: hook in 2 s,
something new every 2 to 4 s, each scene's last frame = the next scene's first frame,
the drop on the payoff. Put scene ids and beats in `project.json`. Then run the second sound pass: `uv run scripts/audio/analyze.py --drop-at-beat scene:beat` using the real payoff scene/beat, and tell the user to listen — the tools can't hear.
**Gate: the shot list needs approval — the user's, or the approval artifact in a headless run.**

### 6. Build scenes as clips
One file per scene in `src/scenes/NN-id.js` (API at the top of `src/film.js`). Time in
beats (`s.at`, `s.B`), move with springs (`MS.ease`, `MS.track`, `MS.zoom`), place with
`s.recipe()`, `s.anchor()` and `s.fit()`, size text with `s.w()` and shapes with `s.u()`.
Add each sound effect to `docs/cues.json` as
`{"scene": id, "beat": n, "sound": name}`.
Before rendering, capture stills: `uv run scripts/review/stills.py <beats>` and look.
Render each scene alone: `uv run scripts/clip.py <id>`. Review until it passes.

### 7. Critique loop
Render the joined film (`uv run scripts/render_all.py draft`), then
`uv run scripts/review/sheets.py out/<primary>.final.mp4 <fast-move times>` and
`uv run scripts/review/popscan.py <video> [--loop]`. Look at every sheet, score with
`prompts/critique.md`, fix the worst problems, and repeat until machine checks pass and an independent critique scores every criterion 8+. Three rounds is the default budget/planning assumption, not a quota when evidence passes earlier; if rounds stop early, log the passing evidence. Log every round in `docs/review_log.md`. Check every handoff with
stills on both sides of each scene boundary.

### 8. Final render
`uv run scripts/render_all.py delivery`: every format from one timeline, sound mixed,
attached and verified. Fast motion: re-render with `uv run scripts/blur_render.py`.

### 9. Delivery
Run the checklist in `references/workflow.md` §9. Deliver `out/<format>.final.mp4` for
every format, `out/review/poster.png`, `out/review/contact.png`, `docs/review_log.md`,
and a short note: what was made, final scores, and **What I'd still change**
(always including "listen to the mix: the tools can't hear").
