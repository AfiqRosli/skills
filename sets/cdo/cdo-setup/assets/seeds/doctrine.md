# Doctrine — Operator Decision Memory

The CDO's record of how the Operator actually decides. Every review outcome that
corrected or clarified a draft lands here automatically with its reason, so
future alignment drafts can cite precedent instead of guessing. The Operator may
edit this file directly — it is a tracked working artifact, not private agent
memory.

## Standing Policies

<!-- Inferred rules, confirmed once and reusable.
     Format: - [confirmed YYYY-MM-DD] policy statement (source item) -->

- [confirmed 2026-11-28] `video/` is an official `_bmad-output` domain
  alongside `marketing/`, `sales/`, `research/` — produced video files to
  `_bmad-output/video/`, never `marketing/` or a dated `{slug}-{YYYY-MM-DD}/`
  bundle (dated bundles stay for one-shot captures/kits). Layout:

      _bmad-output/video/
        README.md                                     # convention doc
        INDEX.md                                      # register: slug · channel · date · version · path
        projects/{slug}/                              # HyperFrames workspaces — self-contained, re-rendered in place (no date nesting)
        exports/{platform}/{format}/{YYYY}/{MM}/{slug}/  # published cuts only: {slug}.mp4 + poster.png + first.png

  Channel = platform/format (instagram/reels, youtube/shorts, tiktok/feed,
  web/16x9, …); one shared cut is copied per slot and INDEX.md records its
  source version. MP4s are regenerable — `_bmad-output/**/*.mp4` is
  gitignored; the tree stays text-only. Video work requires
  `vid-claude-motion-director` (srm: abdullatif06/claude-motion-director).
  (source: Operator directive 2026-11-28)

## Decision Log

<!-- Newest first. Every correction is a calibration signal.
     Format:
     ### YYYY-MM-DD — item
     - decision: approved | approved-with-edits | rejected | deferred
     - reason: what the Operator said
     - lesson: what the CDO should do differently next time -->
