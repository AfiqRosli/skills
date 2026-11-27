# Capability: calendar — the editorial view

`content/calendar.md` — one line per piece: `- {date} → {key} → {title} → {status}` (drafted | published | queued).

- **Queued** items are produced + confirmed but not yet published (a lane decision, often waiting a ship date or an Operator pass)
- **Published** gets the date stamped; the ledger's findings carry the link/channel
- Keep it newest-first, one line per entry — the Operator's skim surface for "what's going out the door"

State counts are scripted, not hand-counted:

```bash
uv run scripts/calendar.py --orchestration-dir "{orchestration_dir}"
```

Publishing itself is a ship-decision — if the piece needs a deploy (docs site, blog), route through `cdo-platform ship`; marketing channels stay inbound per the dept's stance.

## Output

calendar.py JSON verbatim — `{counts: {queued, published, drafted}, next, entries}` (`next` = first queued key, or null).

