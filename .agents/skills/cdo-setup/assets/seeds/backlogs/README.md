# Backlogs

One file per department — `cdo-setup` derives the `backlog_map` config from
which `cdo-*` department modules are installed.

Convention: `backlogs/{dept}.md` where `{dept}` is the module name minus the
`cdo-` prefix (`cdo-growth` → `content.md` is the exception — see the map below).
A department module's setup should place its queue here so `cdo-batch` can
move it through alignment → Operator review → pooling → explicit dispatch → produce → review machinery.

| Module | Backlog |
|---|---|
| code pipeline (`cdo-code-e2e`) | `code.md` |
| `cdo-growth` | `content.md` |
| `cdo-academy` | `curriculum.md` |
| other `cdo-{dept}` | `{dept}.md` |

## Item markers

| Marker | Meaning |
|---|---|
| `- [ ]` | unaligned — candidate for `cdo-align` to draft |
| `- [A]` | alignment draft filed — awaiting Operator decision in `alignment-checklist.md` |
| `- [x]` | confirmed — pool-eligible, never auto-dispatched; the card moved to `alignment/YYYY/MM/DD/` |
| `- [-]` | deferred/quarantined — reason recorded |

## Foldered program backlogs

Departments may also use a foldered hierarchy under their root, e.g.
`backlogs/ux/{theme}/{epic}.md`. In that layout the theme directory and
epic file provide grounding/metadata; only item lines are alignment/dispatch-candidate
stories (and even confirmed items wait for an explicit dispatch order). `README.md` and `THEME.md` are organizational documents and are
never scanned as story files. Epic filenames must remain unique across the
backlog tree. A `backlog_map` value may point at a directory (for example
`ux-programs: backlogs/ux`); directory values scan recursively, so new
epic files do not require config edits.
