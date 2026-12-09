# Capability: feed — shipped work lands in the content queue

Inbound-only intake: the delivery floor is the source material. Run:

```bash
uv run scripts/feed.py --orchestration-dir "{orchestration_dir}"
```

## Semantics

- Every `done`/`verified`/`shipped` story not already on `content.md` becomes `- [ ] CT{n} — {title} | source: {key} | kind: post | pull: unassessed`
- Idempotent — a story already represented isn't re-fed
- `pull: unassessed` is a placeholder, not an inference — feed stays deterministic. Before confirmation, `cdo-align` assesses the source story through `pull-framework` and filing writes back `active-pull`, `latent-pull`, `partial-pull`, `no-pull-visible`, or `insufficient-evidence`; produce re-validates as a fallback gate
- Not every shipped thing is content-worthy — the alignment pass on the CT item is where "is this worth a post?" gets decided; feed's job is to make sure it's *considered*

Inbound-only is a stance: this dept writes about real shipped work, it does not produce outbound spam. The source-story pointer keeps every piece honest — cite what actually shipped.

## Output

feed.py JSON verbatim — `{status: fed|no_new, items_added: [...]}`.

