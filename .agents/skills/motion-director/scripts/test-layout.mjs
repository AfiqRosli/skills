#!/usr/bin/env node
// Verify the ratio-aware layout foundation in templates/project/src/layout.js.
// Usage: node scripts/test-layout.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
const source = readFileSync(join(here, "..", "templates", "project", "src", "layout.js"), "utf8");
vm.runInThisContext(source, { filename: "layout.js" });

assert.equal(typeof globalThis.MSLayout?.create, "function");

const wide = globalThis.MSLayout.create(1920, 1080, "wide");
assert.equal(wide.u, 10.8);
assert.equal(Math.round(wide.anchor("phi_tl").x), 733);
assert.equal(Math.round(wide.anchor("phi_tl").y), 413);
assert.equal(Math.round(wide.anchor("phi_br").x), 1187);
assert.equal(Math.round(wide.anchor("phi_br").y), 667);
assert.equal(wide.anchor("optical").fy, 0.46);
assert.equal(wide.recipe("hero_split").primary.key, "phi_tl");
assert.equal(wide.recipe("hero_split").secondary.key, "phi_br");

const vertical = globalThis.MSLayout.create(1080, 1920, "vertical");
assert.equal(vertical.u, 10.8);
assert.equal(Math.round(vertical.anchor("phi_bottom").y), 1187);
assert.equal(vertical.recipe("vertical_stack").hook.key, "thirds_top");
assert.equal(vertical.recipe("vertical_stack").hero.key, "optical");
assert.ok(Math.abs(vertical.platformSafe.x1 - 1080 * (1 - 0.278)) < 1e-9);
assert.ok(Math.abs(vertical.platformSafe.y1 - 1920 * (1 - 0.344)) < 1e-9);

assert.equal(wide.space.inline, 2 * wide.u);
assert.equal(wide.space.related, 3 * wide.u);
assert.equal(wide.space.block, 5 * wide.u);
assert.equal(wide.space.separate, 8 * wide.u);
assert.equal(wide.space.section, 13 * wide.u);

const clamped = vertical.fit(vertical.W / 2, vertical.H * 0.9, 500, 120, "platform");
assert.equal(clamped.moved, true);
assert.ok(clamped.y + 60 <= vertical.platformSafe.y1 + 1e-9);

const square = globalThis.MSLayout.create(1080, 1080, "square");
assert.equal(square.anchor("tri_diag_near").fx, 0.5);
assert.equal(square.anchor("tri_diag_far").fx, 0.5);
assert.ok(Math.abs(wide.anchor("tri_diag_near").fx + wide.anchor("tri_diag_far").fx - 1) < 1e-9);

console.log("layout foundation tests passed");
