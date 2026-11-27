# Capability: produce — author content

Confirmed content item in, publishable artifact out.

## Produce

For a confirmed `CT{n}` item, write `content/{key}/`:

- the piece — post/guide/announcement shaped for its audience (technical readers get devlog-grade honesty, not marketing gloss)
- `meta.md` — title, kind, target channel, source story, publish status

When `bmad-agent-tech-writer` is installed, delegate drafting to it — owner skills invoked, not re-implemented.

## Filing

Where produced material lands:

- Flat marketing docs (scripts, posts, copy) stay in `marketing/` under the output folder.
- **Produced video → `{output_folder}/video/`** — one HyperFrames workspace per video at `video/projects/{slug}/` (self-contained, re-rendered in place, never date-nested); scheduler-ready cuts at `video/exports/{platform}/{format}/{YYYY}/{MM}/{slug}/` (`{slug}.mp4` + `poster.png` + `first.png`); every export copy registered in `video/INDEX.md` (slug · channel · date · version · path). The copy + register step is a script: `uv run scripts/video-export.py --video-dir "{output_folder}/video" --project {slug} --platform {platform} --format {format} --version {v}` — scaffolds the slot, copies the artifacts, upserts the INDEX row. Convention doc: `{output_folder}/video/README.md`.
- Never `marketing/`, never a `{slug}-{YYYY-MM-DD}/` dated bundle — dated bundles stay for one-shot captures/kits; video projects are long-lived workspaces.
- MP4s are regenerable — `_bmad-output/**/*.mp4` stays gitignored; only text (README, INDEX, project sources) is tracked.

Video produce requires `vid-claude-motion-director` (the HyperFrames pipeline — srm source `abdullatif06/claude-motion-director`). If it's not installed, stop and run `srm-sync` first — do not hand-roll renders.

## Standards

- **Source-story honesty** — the `source:` pointer means every claim traces to something that actually shipped. No vapor.
- **Kind fit** — `post` ≠ `guide`: posts are timely + narrative ("we shipped X, here's what surprised us"), guides are durable + teachable ("how to do Y").
- Calendar writes happen via `calendar` after the piece exists.

## Devlog

When invoked under `cdo-batch`, the caller hands you a devlog dir — journal the piece's decision entries to it as you work:

```bash
uv run {project-root}/.agents/skills/cdo-batch/scripts/devlog.py append {dir} --title "..." --step 3 --of 8
```

(body via stdin). Entry shape per `cdo-batch/references/devlog-conventions.md` — `devlog.py lint {dir}` enforces it. Standalone invocations (no devlog dir passed) skip this — the ledger findings remain the record.

## Output

`{key, artifact: content/{key}/, kind, source_story}`.

