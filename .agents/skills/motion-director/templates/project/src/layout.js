/*
 * Ratio-aware composition foundation.
 *
 * Coordinates are normalized fractions of the export frame, then converted to
 * pixels for the current format. Use named anchors/recipes instead of inventing
 * one-off x/y values; use L.space tokens instead of arbitrary gaps.
 *
 * Systems:
 *   thirds           lines at 1/3 and 2/3 — open asymmetric frames
 *   phi              lines at 1/φ² (.382) and 1/φ (.618) — tighter poster/product frames
 *   optical center   (0.5, 0.46) — single-subject, end-card and loop-seam frames
 *   golden triangle  aspect-derived diagonal points — movement and handoffs
 */
(function () {
  const PHI = (1 + Math.sqrt(5)) / 2;
  const INV_PHI = 1 / PHI;
  const INV_PHI2 = 1 / (PHI * PHI);
  const T1 = 1 / 3;
  const T2 = 2 / 3;
  const OPTICAL_Y = 0.46;

  const PROFILES = {
    vertical: {
      inset: { left: 0.08, right: 0.08, top: 0.07, bottom: 0.10 },
      platformInset: { left: 0.111, right: 0.278, top: 0.125, bottom: 0.344 },
      recipeSet: "vertical",
    },
    square: {
      inset: { left: 0.08, right: 0.08, top: 0.08, bottom: 0.09 },
      recipeSet: "landscape",
    },
    wide: {
      inset: { left: 0.07, right: 0.07, top: 0.07, bottom: 0.08 },
      recipeSet: "landscape",
    },
  };

  const SPACE_U = {
    hairline: 1,
    inline: 2,
    related: 3,
    block: 5,
    separate: 8,
    section: 13,
    canvas: 21,
  };

  const COMMON_RECIPES = {
    centerpiece: {
      system: "optical_center",
      use: "single-object hero or proof beat",
      roles: { primary: "optical", support: "phi_br", negative_space: "phi_tl" },
    },
    end_card: {
      system: "optical_center",
      use: "logo plus call to action, loop handoff, closing frame",
      roles: { primary: "optical", cta: "phi_bottom", negative_space: "thirds_top" },
    },
    diagonal_handoff: {
      system: "golden_triangle",
      use: "diagonal movement, morphing handoff, strong leading line",
      roles: { from: "tri_diag_near", to: "tri_diag_far", support: "tri_mirror_near" },
    },
  };

  const RECIPE_SETS = {
    landscape: {
      hero_split: {
        system: "phi_grid",
        use: "text/offer on one side, product/proof on the other",
        roles: { primary: "phi_tl", secondary: "phi_br", support: "thirds_bl", negative_space: "thirds_tr" },
      },
      ...COMMON_RECIPES,
    },
    vertical: {
      vertical_stack: {
        system: "phi_grid",
        use: "hook above, hero/product in the optical middle, support or CTA below",
        roles: { hook: "thirds_top", hero: "optical", support: "phi_bottom", negative_space: "phi_right" },
      },
      hero_split: {
        system: "phi_grid",
        use: "vertical text/product split when a stack is too rigid",
        roles: { primary: "phi_top", secondary: "optical", support: "phi_bottom", negative_space: "phi_tr" },
      },
      ...COMMON_RECIPES,
      // Vertical centerpiece stacks support below the hero instead of pushing it
      // into a lower corner; matches the cdo-ux composition profile.
      centerpiece: {
        system: "optical_center",
        use: COMMON_RECIPES.centerpiece.use,
        roles: { primary: "optical", support: "phi_bottom", negative_space: "phi_top" },
      },
    },
  };

  const clamp = (v, min, max) => {
    if (min > max) return (min + max) / 2;
    return Math.min(max, Math.max(min, v));
  };

  function boxFromInset(W, H, inset) {
    const x0 = W * inset.left;
    const y0 = H * inset.top;
    const x1 = W * (1 - inset.right);
    const y1 = H * (1 - inset.bottom);
    return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0, inset };
  }

  function create(W, H, name) {
    const profile = PROFILES[name] || PROFILES.wide;
    const u = Math.min(W, H) / 100;
    const x = (f) => f * W;
    const y = (f) => f * H;
    const pt = (fx, fy) => ({ fx, fy, x: x(fx), y: y(fy) });

    // Golden-triangle foot points for both diagonals. In normalized coordinates
    // they lie on fx=fy for TL→BR, and fx=1-fy for TR→BL.
    const q = (W * W) / (W * W + H * H);
    const r = (H * H) / (W * W + H * H);
    const near = Math.min(q, r);
    const far = Math.max(q, r);

    const anchorFractions = {
      center: [0.5, 0.5],
      optical: [0.5, OPTICAL_Y],
      thirds_tl: [T1, T1], thirds_tr: [T2, T1], thirds_bl: [T1, T2], thirds_br: [T2, T2],
      thirds_top: [0.5, T1], thirds_bottom: [0.5, T2], thirds_left: [T1, 0.5], thirds_right: [T2, 0.5],
      phi_tl: [INV_PHI2, INV_PHI2], phi_tr: [INV_PHI, INV_PHI2], phi_bl: [INV_PHI2, INV_PHI], phi_br: [INV_PHI, INV_PHI],
      phi_top: [0.5, INV_PHI2], phi_bottom: [0.5, INV_PHI], phi_left: [INV_PHI2, 0.5], phi_right: [INV_PHI, 0.5],
      tri_diag_near: [near, near], tri_diag_far: [far, far],
      tri_mirror_near: [far, near], tri_mirror_far: [near, far],
    };
    const anchors = Object.fromEntries(
      Object.entries(anchorFractions).map(([key, [fx, fy]]) => [key, pt(fx, fy)])
    );

    const safe = boxFromInset(W, H, profile.inset);
    const platformSafe = boxFromInset(W, H, profile.platformInset || profile.inset);
    const space = Object.fromEntries(Object.entries(SPACE_U).map(([key, n]) => [key, n * u]));

    function anchor(key) {
      const found = anchors[key];
      if (!found) throw new Error(`Unknown layout anchor "${key}". Available: ${Object.keys(anchors).join(", ")}`);
      return { ...found, key };
    }

    function fit(cx, cy, w = 0, h = 0, boxName = "safe") {
      const box = boxName === "platform" || boxName === "social" ? platformSafe : safe;
      const minX = box.x0 + w / 2;
      const maxX = box.x1 - w / 2;
      const minY = box.y0 + h / 2;
      const maxY = box.y1 - h / 2;
      const fx = clamp(cx, minX, maxX);
      const fy = clamp(cy, minY, maxY);
      return { x: fx, y: fy, moved: fx !== cx || fy !== cy, box };
    }

    function recipe(key) {
      const recipes = RECIPE_SETS[profile.recipeSet] || RECIPE_SETS.landscape;
      const found = recipes[key];
      if (!found) throw new Error(`Unknown layout recipe "${key}" for ${name}. Available: ${Object.keys(recipes).join(", ")}`);
      const out = { name: key, system: found.system, use: found.use };
      for (const [role, anchorKey] of Object.entries(found.roles)) out[role] = anchor(anchorKey);
      return out;
    }

    return {
      name, W, H, u,
      portrait: H > W,
      wide: W > H,
      square: W === H,
      pad: { x: safe.inset.left * W, y: safe.inset.top * H },
      safe, platformSafe,
      grid: {
        thirds: { x: [x(T1), x(T2)], y: [y(T1), y(T2)], fx: [T1, T2], fy: [T1, T2] },
        phi: { x: [x(INV_PHI2), x(INV_PHI)], y: [y(INV_PHI2), y(INV_PHI)], fx: [INV_PHI2, INV_PHI], fy: [INV_PHI2, INV_PHI] },
        optical: pt(0.5, OPTICAL_Y),
      },
      anchors,
      space,
      spaceU: { ...SPACE_U },
      x, y, pt, anchor, fit, recipe,
    };
  }

  globalThis.MSLayout = {
    create,
    PHI,
    INV_PHI,
    INV_PHI2,
    THIRDS: [T1, T2],
    OPTICAL_Y,
    SPACE_U: { ...SPACE_U },
  };
})();
