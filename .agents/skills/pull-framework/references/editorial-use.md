# Editorial use of PULL

PULL is an upstream truth filter for positioning and content. StoryBrand, Made to Stick, CRO, and copywriting craft can improve how a message is expressed; PULL first asks whether the message connects to demand the audience already has.

## What to extract from source material

For each shipped story, customer example, content brief, or positioning question, look for evidence of:

- who specifically had the project;
- what they were trying to accomplish before the product or shipped work existed;
- why it could not wait;
- what they had tried or considered;
- why those options failed;
- what behavior showed pull — purchase, adoption, repeated workaround, escalation, or urgent initiation.

Use exact evidence. If the source material only proves internal implementation value, say that. Do not upgrade it into market demand.

## Editorial verdicts

- `active-pull` — the piece can lead with the blocked project and the limitation removed.
- `latent-pull` — the piece can frame the removed constraint, but must show why people were already leaning against it.
- `partial-pull` — name which element is missing; the piece may still be useful, but not as proof of demand.
- `no-pull-visible` — do not position the work as customer demand; choose another honest angle or mark the positioning gap.
- `insufficient-evidence` — say what evidence would resolve it.

## Angle translation

Weak supply-led angle:

> We shipped an AI notetaker with CRM sync.

Demand-led PULL angle:

> Financial advisors have to document client meetings in CRM, but generic notetakers still leave manual transfer and compliance uncertainty. This removes that blockage.

The second angle earns attention only when the source evidence supports the project, unavoidability, alternatives, and limitations.

## Guardrails

- Never invent customer language, urgency, or market evidence.
- Do not convert internal productivity gains into customer PULL without a buyer chain.
- Do not use PULL to make outbound claims in an inbound-only workflow.
- If a piece cannot cite real pull evidence, it can still publish — but not as proof that the market demanded it.
- A strong PULL assessment is a positioning input, not a substitute for distribution, conversion, or retention data.

## Meta fields for produced content

When evidence exists, produced content may carry a compact block in `meta.md`. `status` is one of `active-pull`, `latent-pull`, or `partial-pull`:

```yaml
pull:
  status: active-pull
  who: ...
  project: ...
  unavoidable_because: ...
  failed_options: ...
  limitations_removed: ...
  evidence: source story / quote / artifact pointer
```

When evidence does not exist, use `status: no-pull-visible` or omit the block and state the gap in the piece brief rather than filling fields performatively.
