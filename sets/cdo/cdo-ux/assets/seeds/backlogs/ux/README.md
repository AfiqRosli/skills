# UX video-program backlogs

This folder holds foldered UX programs using the org's hierarchy:

```text
theme → epic → story
```

- a **theme directory** (`365-daily-content/`, `meme-content/`) carries `THEME.md` — audience, promise, cadence, tone, constraints;
- an **epic file** (`365-ig-reels.md`) carries platform/format defaults plus dispatchable story lines;
- a **story line** is the only dispatchable unit. Keys remain flat and globally unique because the execution pool is flat.

`README.md` and `THEME.md` are organizational documents, not story backlogs. Epic filenames must stay unique across the whole `backlogs/` tree even though they live in separate folders.

Recurring video programs should use weekly batch stories rather than hundreds of daily cards. Example key shape:

```text
UX365-IGR-W01 — Produce week 1 Instagram reels batch, 7 daily vertical shorts
```

The worker may produce seven artifact slugs (`ux365-igr-w01-d01` … `d07`) inside that one story; those slugs are production units, not separate alignment cards.
