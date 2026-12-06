# Capability: co-sign — the UX second signature

Cards with a visual surface need two stamps: P&D signs the product intent, this office signs the experience. `cdo-align` invokes this on drafted cards whose Visual Preview isn't `n/a`, beside the P&D pass — a card can earn one signature and fail the other.

## Input

Two call shapes — pipeline co-sign happens *before* filing (cdo-align passes the drafted card body in memory, gets your verdict, stamps it). Standalone re-sign: `{key}` → read `alignment/drafts/{key}.md`.

## Skip rule

Card's Visual Preview reads `n/a — no UI surface` → return `{"verdict": "not-applicable"}` — the office doesn't stamp surfaces that don't exist. A card that *claims* `n/a` but whose body shows UI work is not a skip — it's a `revise` with the miscategorized surface named.

## Review — experience judgment, not re-editing

Ask, in order:

1. **Is the surface actually specified?** Wire + mock present and consistent with the card's claims — not just placeholders satisfying a gate. `unavailable` claims on genuinely producible previews = flag on the card, not a block.
2. **Do the ACs test observable experience?** "modal opens" is mechanics; "user sees X, can do Y" is experience. ACs that can't be watched happening = revise.
3. **Are the states named?** A UI card silent on empty/loading/error/mobile is an unsigned contract for the worst parts = revise.
4. **Does it ride the design system or invent one?** New patterns are allowed — unflagged ones aren't. Undeclared pattern invention = flag; "use existing tokens" written plainly = sign.
5. **Is sizing honest for craft?** A `lite` card hiding a redesign, a reworked flow, or a new component family = revise — same smuggle P&D hunts, different costume.
6. **If the deliverable is video, is continuity anchored?** The card names target platforms/aspect variants and either cites the project's direction memory or states that a new one will be initialized. A video card with no platform/version surface or no memory anchor = revise.

## Verdict

- **sign** — experience-ready; note caveats the Operator should see
- **revise** — list the specific changes; the drafter re-files via `cdo-align` (idempotent by key)
- **reject** — the UX framing is wrong (solves the wrong surface, mocks a flow users won't take) — say why. Rejected cards bounce to Marshal's duty-officer.

## Output

Verdict + one-line rationale per failed criterion. Pipeline callers get `{"key": "...", "verdict": "sign|revise|reject|not-applicable", "notes": [...]}` — the stamp `- **UX co-sign:** {verdict} — {rationale}` lands in the card's header beside P&D's so `cdo-review` sees both signatures. A second `revise` on the same card files `UX disputed` for the Operator to adjudicate — disputed isn't unsigned.
