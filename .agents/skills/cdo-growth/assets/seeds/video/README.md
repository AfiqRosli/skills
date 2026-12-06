# video/ — produced video work

Video production's own domain under `_bmad-output`, separate from
`marketing/` (which stays for flat marketing docs — scripts, posts, copy).
Video work splits into workspaces vs shipped exports:

    video/
      README.md                               # this doc
      INDEX.md                                # register: slug · channel · date · version · path
      projects/{slug}/                        # HyperFrames workspaces — one per video,
                                              #   self-contained (src/, assets/, index.html,
                                              #   project.json, out/, own docs/)
      exports/{platform}/{format}/{YYYY}/{MM}/{slug}/
                                              # published cuts only: {slug}.mp4 + poster.png + first.png

## Rules

- **Workspaces never nest by date.** A project is re-rendered in place; git
  carries history. Date bucketing lives only in the exports path.
- **Channel = platform/format** — e.g. `instagram/reels`, `youtube/shorts`,
  `tiktok/feed`, `instagram/story`, `linkedin/feed`, `web/16x9`,
  `producthunt/gallery`. One shared cut is physically copied into each
  platform slot; `INDEX.md` records the source version each copy is.
- **Exports hold only scheduler-ready files** — `{slug}.mp4` + `poster.png` +
  `first.png`. Review artifacts stay in the project's own `out/review/`.
- **Re-render flow:** render inside the project → copy `out/*.final.mp4` +
  stills into the export slot → bump the Version column in `INDEX.md`.
- **MP4s are regenerable artifacts** — they never enter git:
  `_bmad-output/**/*.mp4` must be in `.gitignore`. The video tree stays
  text-only (README, INDEX, project sources stay tracked).
- **Dated bundles stay for one-shots.** `_bmad-output/{slug}-{YYYY-MM-DD}/`
  remains the pattern for one-shot artifact collections (captures, kits) —
  video projects are long-lived workspaces and are the exception.

## Tooling

Video production runs through `cdo-ux` and its house-owned `motion-director`
delegate — the HyperFrames pipeline (scaffold → scenes → render → review),
vendored in `sets/vid/motion-director`. Growth consumes final exports for
editorial packaging, captions, calendar, and distribution. If production or a
re-render is needed, route it to `cdo-ux`; Growth does not hand-roll renders.
