# Changelog

## 1.3.0-house (unreleased)

- Executor machine-result contract: `--json` at doctor/clip/render-all/blur/smoke/popscan automation boundaries, common `status/command/artifacts/errors/fix` keys, final JSON on stdout with progress on stderr; audio verification schema aligned additively
- Vendored `prompts/` + root `templates/` topology documented as an accepted upstream-layout exception rather than an accidental canon violation
- Project-local template copies documented as the deliberate customization mechanism; no `customize.toml` layer

## 1.2.0-house (2026-12-06)

Rename/migration hardening after the folder cutover from `vid-claude-motion-director` to `motion-director`:

- House operational README added; upstream readme quarantined as attribution-only
- Provenance is machine-distinguishable through `-house` changelog versions plus the layout-engine reference
- Project memlog created by `new_project.py`; blocked/complete headless schemas carry `memlog`
- Sound drop alignment documented as a two-pass contract after real scene ids exist
- Audio verification failures propagate through clip/full-render pipelines
- Critique loop is outcome-based; three rounds remains only the default planning budget
- Voiceover intake narrowed to none/user-supplied audio because synthesis/alignment is not implemented
- Actova example product path corrected

## 1.1.0-house (2026-12-06)

Quality fix pass against the BMad prompt-quality canon, after the vendored analysis
(.analysis/2026-12-06-1728). Scan findings dropped 231 -> 12, the remainder being
scanner heuristics misapplied to pipeline executors (accepted, documented).

- SKILL.md conforms to the BMad shape: ## Overview, ## On Activation, canonical
  Resolution rules, frontmatter description in the two-part quoted-trigger format
- Headless/pipeline contract documented: the shot-list gate is satisfied by an approval
  artifact (card row, memory decision, direction spec); blocked runs return machine-readable
  JSON instead of stalling — mirrors the cdo-ux contract that delegates production here
- All bash tooling ported to native Python (script-standards): doctor, clip, render_all,
  blur_render, new_project, smoke_test, review/stills, review/sheets, review/ref_frames,
  audio/mux. No git-bash dependency anywhere; npx version pins centralized in scripts/hf.py;
  Windows batch-shim execution handled in one place
- PEP 723 metadata on every Python script — requirements.txt eliminated; uv run resolves
  numpy/scipy/matplotlib per script. argparse --help on kit/mix/verify/popscan (upstream
  parsed sys.argv raw and crashed on --help)
- Failure-safety contracts made explicit and tested: clip.py/render_all.py always restore
  the project's primary format even when a render fails halfway
- Tests: scripts/tests/ — 24 unittest cases plus node integration tests for shells.mjs
  (duration write-back, format substitution, solo mode, unknown-format failure)
- review/stills.py uses an ffmpeg concat list instead of a glob pattern (glob support is
  inconsistent across platforms)
- references/layout.md: recipes documented as per-format (centerpiece vertical variant)
- README/CONTRIBUTING moved to docs/ (LICENSE + CHANGELOG stay at root); upstream readme
  carries a provenance note

## 1.0.0-house (2026-12-06)

Vendored into the house skills repo (`sets/vid/`) from the MIT-licensed
`abdullatif06/claude-motion-director` @ 07c162e — upstream copyright and license
retained in LICENSE. House changes since the fork point:

- Ratio-aware composition foundation (`src/layout.js` + `references/layout.md`):
  normalized fx/fy coordinates, named anchors for thirds / phi-grid / optical-center /
  golden-triangle systems, per-format composition recipes, Fibonacci spacing scale in
  short-side units, ratio safe insets plus conservative vertical-social text box,
  `fit()` clamping of measured element rectangles into safe boxes
- Scene API carries `s.recipe()` / `s.anchor()` / `s.fit()`; demo scenes and shotlist
  template are written against recipes instead of one-off coordinates
- Critique prompt and house rules score composition against the layout system
- Mirrors the cdo-ux composition profile (`sets/cdo/cdo-ux/assets/composition-profile.yaml`)

## 0.1.0 (2026-09-29)

First release.

- Director workflow on HyperFrames: intake, assets, LOOK, sound, shot list gate, scenes as
  clips, critique loop, multi-format render, delivery checklist
- Motion toolkit: closed-form springs (4 presets), multi-target tracks, stretching
  indicators, log-space camera zoom, morphing boxes, clip-path word rises, motion blur render
- Sound toolkit: tempo and beat grid, drop detection from bass energy, effect hit measuring,
  mixing to -14 LUFS with a latency-compensated peak limiter, sync verification
- Review toolkit: stills preview, contact / phone / strip sheets, pop scan, loop check,
  reference-film study, 8-criterion critique prompt
- Worked example: the Actova launch film

### Known limitations

- `npx hyperframes capture` (website capture) is documented but was not exercised in our test
  runs: our build environment could not reach external sites. Please report issues.
- The beat analyzer assumes a steady tempo. Override with `--bpm` / `--drop` for live music.
- English only. Right-to-left scripts (Arabic, Hebrew) are not handled yet.
- Motion blur rendering is slow on CPUs without a GPU (about 25 s of rendering per second of film).
- The Actova example ships with generated placeholder audio.
