# Layout and composition

Motion Director exports known frame sizes, so composition is a coordinate system, not a matter of taste. Write positions as normalized frame fractions `(fx, fy)` or named anchors; the layout foundation converts them to pixels for the current format. Never reuse pixel x/y values across vertical, square, and wide.

## Choose one system per frame

| System | Coordinates | Use when |
|---|---|---|
| Rule of thirds | lines at `1/3` and `2/3`; anchors `thirds_tl/tr/bl/br` | open asymmetric frames, text+visual splits, lateral movement |
| Phi grid | lines at `0.382` and `0.618`; anchors `phi_tl/tr/bl/br` | tighter poster/product frames that should feel designed but not pushed outward |
| Optical center | `optical = (0.5, 0.46)` | single-object heroes, end cards, loop-seam marks; type centered at 50% height looks low |
| Golden triangle | `tri_diag_near/far`, `tri_mirror_near/far` | diagonal motion, morphing handoffs, strong leading lines |

The grid is not a menu to mix. One frame uses one system. Put one primary focal element on an anchor; balance it with one secondary element diagonally opposite in wide/square or lower in the stack in vertical. Mirror horizontally for motion direction, continuity, or RTL reading; keep the vertical anchors.

## The foundation API

`src/layout.js` creates `s.L` in `src/film.js`:

```js
const r = s.recipe("hero_split");
const primary = r.primary;       // { fx, fy, x, y, key }
const gap = s.L.space.block;     // px number: 5u
const p = s.fit(primary.x, primary.y, cardW, cardH, "platform");
```

- `s.L.anchors` / `s.anchor(name)` — pixel + fraction coordinates for `center`, `optical`, `thirds_*`, `phi_*`, `tri_*`.
- `s.recipe(name)` — a named composition recipe with concrete role points.
- `s.fit(cx, cy, w, h, box)` — clamps a center point so the whole `w × h` rectangle stays inside `safe` or `platformSafe`.
- `s.L.space` — the spacing scale in px: `hairline` 1u, `inline` 2u, `related` 3u, `block` 5u, `separate` 8u, `section` 13u, `canvas` 21u (`u = min(W,H)/100`).
- `s.L.grid` — exact thirds/phi line positions if a line or horizon must align to the grid.

Use spacing tokens before raw `u(n)`. Text width still scales with `s.w()`; shapes, strokes, radii, and gaps scale with `s.u()` or `L.space`.

## Recipes

Recipes adapt per format — the descriptions below give the landscape/square values; the vertical variants stack vertically first.


`hero_split` (wide/square default): primary text/offer at `phi_tl`, secondary product/proof at `phi_br`, support at `thirds_bl`, negative space toward `thirds_tr`.

`vertical_stack` (vertical default): hook at `thirds_top`, hero/product at `optical`, support/CTA at `phi_bottom`. Vertical composition is a stack first; do not force landscape side-by-side layouts into 9:16.

`centerpiece`: primary at `optical`, support at `phi_br` (vertical: `phi_bottom` — support stacks below the hero rather than pushing into a corner). Use for one hero object or proof beat, not as the default answer to every frame.

`end_card`: logo/primary at `optical`, CTA at `phi_bottom`.

`diagonal_handoff`: movement travels from `tri_diag_near` to `tri_diag_far`; use when the morph or camera already has diagonal energy.

## Safe boxes

`L.safe` is the ratio's aesthetic safe box. `L.platformSafe` is the conservative critical-copy box; on vertical social it accounts for the bottom caption zone and right action rail. Put critical copy, logos, CTA, and product UI through `s.fit(..., "platform")` after measuring their full rectangle. Hero imagery may bleed outside safe boxes when the brief wants bleed, but readable content may not.

## Shot-list contract

Every shot row names its recipe/system and anchor movement, for example:

```text
hero_split: text phi_tl → product phi_br; support thirds_bl; handoff dot optical
```

This makes review concrete: a frame is wrong because the primary is off its anchor, the full rectangle leaves the safe box, the spacing token is inconsistent, or the frame mixes grids — not because someone "feels it should move a bit".
