# Motion Director (house copy)

Operational entrypoint for the house-owned `motion-director` skill. This copy is vendored in `sets/vid/motion-director` and installed through the house `vid` installer (`node bin/vid.js` from the skills repository); do not install it by cloning the upstream project into `~/.claude/skills`.

House provenance markers: root `CHANGELOG.md` carries `-house` versions and `references/layout.md` documents the house layout engine. `docs/README-upstream.md` is attribution history only.

## Runtime contract

- Activate through the installed skill's `SKILL.md`.
- Create a project with `uv run scripts/new_project.py <name>`.
- Run `uv run scripts/doctor.py`; on a new machine run `uv run scripts/smoke_test.py` once.
- Python scripts use PEP 723 metadata through `uv run`; there is no requirements install step.
- The authoritative workflow is `references/workflow.md`; operational detail is carved by relevance.

## Binary example payload

`docs/actova-*.gif` and `examples/actova/review/*.png` are retained in source as provenance/case-study evidence. They are intentionally documentation/examples, not activation inputs; excluding them from installed runtime copies is a future installer optimization, not part of the production contract.

## Machine-result boundary

Executor/validator entrypoints expose `--json` where automation consumes them: `scripts/doctor.py`, `scripts/clip.py`, `scripts/render_all.py`, `scripts/blur_render.py`, `scripts/smoke_test.py`, `scripts/review/popscan.py`, and `scripts/audio/verify.py`. The minimal shared keys are `status`, `command`, `artifacts`, `errors`, and `fix`; validators may add structured `checks`. In `--json` mode stdout is reserved for the final JSON object and progress/subprocess noise goes to stderr. Small internal helpers (`hf.py`, audio mixing primitives, sheet/still generators) deliberately do not grow JSON modes: they are implementation steps or artifact producers, not the automation boundary.

## Vendored topology decision

The noncanonical `prompts/` and root-level `templates/` directories are an accepted vendored-layout exception. They preserve upstream paths used by the workflow and generated-project copies; moving them into the house-canonical `references/prompts/` or `assets/templates/` shape would be high-churn documentation/runtime-path churn with no behavioral gain. `docs/README-upstream.md` remains attribution history, while this README plus the `-house` changelog are the operational provenance markers. This exception is deliberate, not pending migration.

## Customization decision

No `customize.toml` is used. The intended variation mechanism is project-local copies: `new_project.py` copies the house templates into `docs/BRIEF.md`, `docs/LOOK.md`, `docs/shotlist.md`, and `docs/review_log.md`, where each film may diverge without changing the skill. Add a customization manifest only if a future need requires shared, machine-merged overrides across projects; per-project editing is the current deliberate contract.

