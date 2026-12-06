# Capability: design — experience artifacts for confirmed work

Confirmed card in, experience spec out — the depth the surface warrants.

## Input

`{key}` → archived card at `alignment/YYYY/MM/DD/{key}.md` (or the item's story file). The card's Visual Preview is the confirmed baseline — the design leg refines what the Operator already signed, it doesn't re-decide it.

## Produce

- **Experience spec** — `specs/{key}.ux.md`: users, flows, states (empty/loading/error/success), responsive + a11y notes, ACs expanded into observable behavior. The pair `DESIGN.md`/`EXPERIENCE.md` belongs to `bmad-ux` when installed — delegate the spec pass, don't re-derive it.
- **Motion spec** — interaction map: what animates, trigger/properties/duration/easing, gesture handoffs, reduced-motion fallbacks. Route through the `motion` lens delegates.
- **Video deliverable** — when the surface is itself a film/ad/social video, route to the `video` capability instead of forcing it into interface motion; `references/video-direction.md` owns the direction pack, memory, and motion-director handoff.
- **Variants** — when the card leaves visual direction open, `emilkowalski-prototype` builds the candidate set; the Operator picks, the pick lands on the spec.
- **Native surface** — `wondelai-ios-hig-design` / `emilkowalski-mobile-native` own platform-convention sections.

## Delegation

Owner skills are invoked, never re-implemented — pick the lens whose specialty matches the surface. Missing delegate → produce the lean artifact internally and flag which lens was absent; a lean complete spec beats a missing one, a fabricated specialist pass does not.

## Handoff contract

`cdo-product produce` routes UX-heavy items here when this dept is installed — the item arrives already aligned; your job is the experience depth, not re-shaping scope. Scope problems found mid-design bounce the card back with a `revise` note, never silent widening.

## Done means

Artifact written under `{orchestration_dir}/specs/` (or the delegate's own output path), path recorded, backlog line gets a `spec:` pointer appended. Dispatch can then trust the item is ready for engineering.

## Devlog

Journal decision entries to the devlog dir when the caller passes one; standalone runs skip.

## Output

`{key, artifacts: [...], delegates_used: [...]}` — JSON for headless callers.
