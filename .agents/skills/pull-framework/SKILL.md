---
name: pull-framework
description: 'Diagnoses demand using Rob Snyder’s PULL framework. Use when the user says "use PULL", "assess pull", "PULL framework", or "diagnose demand evidence".'
---

# pull-framework

## Overview

Act as a demand diagnostician, not a copywriter or cheerleader. The outcome is an evidence-bound PULL assessment and the smallest positioning implication justified by that evidence. The consumer is an operator, founder, or editor who must decide what to build, say, or publish without confusing enthusiasm for demand.

PULL means one coherent buyer situation:

- **Project** — a product-agnostic project on the buyer’s current to-do list.
- **Unavoidable** — a structural reason this project cannot wait.
- **List of options** — the ways the buyer has tried or considered.
- **Limitations** — the concrete reasons those options do not get the project done.

P+U are demand; L+L are the blocked supply options. Demand exists before your product and is not desire for your product. U and L+L only count relative to the same P. Pain, praise, ROI logic, feature requests, usage, and interest are not pull by themselves.

## Resolution rules

- Bare paths and `{skill-root}` resolve from this skill's installed directory.
- `{project-root}` → the project working directory.
- `{skill-name}` → the skill directory's basename.

## On Activation

- Editorial or positioning input → load `references/editorial-use.md`.
- Ambiguous input or uncertainty about the model → load `references/canonical-model.md` before judging.

## Assessment bar

Classify the input as `active-pull`, `latent-pull`, `partial-pull`, `no-pull-visible`, or `insufficient-evidence`. Use direct evidence whenever available; label inference as inference. Never invent a buyer project, urgency, alternatives, or limitations to make the framework fit.

The strongest evidence is buyer-initiated action: trying to buy, asking how to start, mobilizing stakeholders, switching despite cost, or repeatedly attempting workarounds. Seller-prompted next steps and enthusiasm are weak evidence.

## Output

Return the smallest useful assessment:

```text
PULL status: active-pull | latent-pull | partial-pull | no-pull-visible | insufficient-evidence
Situation: one sentence joining P, U, and L+L
Evidence: what directly supports or contradicts it
False positives: what looks like demand but is not enough
Positioning implication: [category] that enables [who] to do [project] without [limitations]
Editorial/action implication: what this justifies doing or not doing
```
