# Capability: video — direction with project memory

A confirmed video item in, a consistent direction pack out; production itself belongs to the synced `vid-claude-motion-director` delegate. This office supplies the directing judgment, continuity memory, and UX/platform bar — it does not re-implement HyperFrames or the renderer.

## Input

`{key}` — a confirmed ux item whose card names a film, launch video, product reel, motion ad, social video, animated explainer, or video audit.
`{project-slug}` — an existing video project to resume or re-cut.

`{project-root}` is the project working directory. Resolve `{orchestration_dir}` from `{project-root}/_bmad/config.yaml` `cdo.orchestration_dir`, defaulting to `{project-root}/docs/orchestration`. Use `assets/direction-map.yaml` for route matching, memory location, quality gates, platform defaults, and the composition-profile path. Match the route before opening memory; `interface_motion` redirects to the motion/design route and never initializes video memory. `assets/direction-memory.template.yaml` is the memory schema source. `assets/composition-profile.yaml` is the spatial contract for every video platform matrix, scene layout, and direction spec.

For a key-only run, use the project slug named by the card when present. Otherwise use `slugify --from-key {key}` or `init --from-key {key} --title {title}`; never invent a separate spelling.

## Memory contract

Every run reads `{orchestration_dir}/direction-memory/{project-slug}.yaml` before directing and writes it before exit. Use `uv run scripts/direction_memory.py ... --project-root {project-root}` for memory operations — `show`, `init`, `validate`, `upsert`, `append`, and `link`; do not hand-edit the YAML. `upsert` owns changes to `locked_direction`, `platform_matrix`, `scene_directions`, and `exports`; `append` owns decisions, open questions, and notes; `link` owns artifact paths. Validate the memory before reporting done.

The memory is the per-project continuity layer: locked look, audience takeaway, emotional arc, platform matrix, scene directions, export versions, decisions, open questions, and links to the live artifacts. If the new request contradicts a locked decision, surface the conflict. An Operator override is appended as a new decision row — never rewrite history.

## Direction policy

Apply the cinema-direction chain as a system, not as shot decoration: purpose → emotional turn → point of view → audience takeaway → subject action → blocking → framing → lighting → continuity → platform version.

- **Shots control attention and emotion.** Shot size, angle, movement, lens/composition, and depth of field are chosen together because they change what the audience notices and feels.
- **Direct through playable action.** Use verbs, circumstances, physical action, subtext, and the moment before. Avoid result-only notes such as “be bigger,” “more premium,” or “make it cinematic.”
- **Continuity is part of direction.** Protect screen direction, eyelines, action overlap, props/hands/wardrobe, spatial logic, scene handoffs, and edit handles.
- **Platform versions are designed before production.** Specify aspect, duration, hook frame, safe zones, captions/text placement, sound-off legibility, CTA timing, and length variants for each target surface.
- **Real material only.** Product UI, numbers, logos, claims, integrations, and customer proof must come from real sources or be labeled illustrative. This is also a hard rule of the motion-director delegate.
- **AI or code-generated video still needs directing.** Prompts and scene code are production documents: subject anchors, action beats, camera movement, lighting recipe, palette, mood, duration, aspect, continuity references, and negative constraints. Iterate one variable at a time; use tighter detail for consistency and lighter detail only when exploration is the goal.

## Composition profile

Apply `assets/composition-profile.yaml` as a coordinate system, not as a mood cue. The export ratio is known, so placement is computable: record normalized `(fx, fy)` frame coordinates, then derive pixels per export surface. Never carry pixel x/y values across 9:16, 1:1, and 16:9.

- Choose **one** composition system per frame: thirds for open asymmetric text+visual frames, phi grid for tighter poster/product frames, optical center for single-subject/end/loop frames, golden triangle for diagonal motion or handoffs. Do not mix grids in one frame unless the tension is intentional and recorded.
- Every frame has one primary focal element. Balance it with one secondary element diagonally opposite in wide/square, or lower in the stack in vertical. Mirror horizontally when motion direction, continuity, or RTL reading requires it; keep the vertical anchors.
- Use the profile's named anchors and spacing tokens. `phi_*` lines sit at 38.2%/61.8%, `thirds_*` at 33.3%/66.7%, and `optical` at `(0.5, 0.46)`; spacing uses the short-side `u` scale (`inline` 2u, `related` 3u, `block` 5u, `separate` 8u, `section` 13u). Raw `u(n)` values need a geometric reason.
- Platform versions are complete only when each row names the composition recipe, critical-copy box, and safe-zone behavior. Important copy, logos, CTA, and product UI are clamped by their full rectangle, not just their center point. Vertical-social critical copy uses the conservative text inset.
- Scene directions carry `composition` plus `layout_coordinates` (`role`, `fx`, `fy`) for primary, secondary, support, text, and handoff shapes. Intentional grid breaks are allowed only for a named effect and are appended as memory decisions with the reason.

## Produce

- **Direction spec** — `{orchestration_dir}/specs/{key|project-slug}.video.md`: the directing chain, platform matrix, ratio-aware layout plan (composition system, recipe, normalized coordinates, spacing tokens, safe-box constraints), continuity risks, delegate handoff, and links to `BRIEF.md`, `LOOK.md`, `shotlist.md`, and `review_log.md` when those exist.
- **Project handoff** — invoke `vid-claude-motion-director` for production. Its shot-list, stills, and critique gates remain authoritative; do not re-implement them.
- **Memory update** — record what was locked, what changed, artifact paths, export versions, and unresolved questions before reporting done.

Missing `vid-claude-motion-director` means the direction spec may still be produced, but render/build/audit work is `blocked` with the missing delegate named. Do not hand-roll a fake render pass.

## Headless contract

With `--headless`, a confirmed card authorizes direction-spec production and handoff preparation. It does not by itself approve shot-list build or resolve a memory conflict; explicit approval in the card or a memory decision row may satisfy the shot-list gate. Stop before the gate and return a blocked result rather than waiting or guessing:

- `reason: "shot_list_approval_required"` when build approval is absent.
- `reason: "memory_conflict"` when the request contradicts locked direction; include `conflict: {locked_decision, requested_change}` and append an open question rather than overwriting the lock.
- `reason: "missing_delegate"` when `vid-claude-motion-director` is unavailable.

## Boundaries

`cdo-growth` owns publishing calendar, channel copy, and export filing after final renders exist. The quality gate `export_handoff_confirmed` means the direction spec or memory links final render paths, platform versions, export rows, and `cdo-growth` as receiver; it does not mean growth has filed or published them. Interface animation inside product UI stays with the `motion` lens unless the deliverable is itself a video.

## Output

`{status, key|project_slug, direction_spec, memory, delegates_used, artifacts, outcome}` for complete runs. Blocked runs return `{status: "blocked", reason, key|project_slug, memory, missing_delegate?, conflict?, direction_spec?}` — JSON for headless callers.
