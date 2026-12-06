// Integration test for shells.mjs: run it against fixture projects in temp dirs
// and verify the generated index.html and the duration write-back.
// Usage: node scripts/tests/test_shells.mjs
import assert from "node:assert";
import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const shells = join(dirname(fileURLToPath(import.meta.url)), "..", "shells.mjs");

function fixture(projectJson) {
  const dir = mkdtempSync(join(tmpdir(), "shells-test-"));
  writeFileSync(join(dir, "project.json"), JSON.stringify(projectJson, null, 2));
  mkdirSync(join(dir, "src", "scenes"), { recursive: true });
  writeFileSync(join(dir, "src", "layout.js"), "// layout");
  writeFileSync(join(dir, "src", "scenes", "01-hook.js"), "// scene");
  return dir;
}

function run(dir, ...args) {
  return execFileSync("node", [shells, ...args], { cwd: dir, encoding: "utf8" });
}

const base = {
  fps: 30, bpm: 120, beatOffset: 0,
  formats: ["vertical", "wide"],
  scenes: [{ id: "hook", beats: 12 }, { id: "demo", beats: 20 }],
};

// Whole film, primary format: 32 beats at 120 bpm = 16 s
{
  const dir = fixture(structuredClone(base));
  run(dir);
  const html = readFileSync(join(dir, "index.html"), "utf8");
  const cfg = JSON.parse(readFileSync(join(dir, "project.json"), "utf8"));
  assert.equal(cfg.duration, 16, "duration written back: offset + 32 beats * 0.5s");
  assert.match(html, /1080/, "vertical width present");
  assert.match(html, /1920/, "vertical height present");
  assert.match(html, /scene-hook/, "hook section written");
  assert.match(html, /scene-demo/, "demo section written");
  assert.match(html, /src\/layout\.js/, "layout foundation script included");
  assert.match(html, /data-duration="6"/, "hook lasts 12 beats * 0.5s");
  console.log("ok - whole film primary format");
}

// A named format renders at that format's size
{
  const dir = fixture(structuredClone(base));
  run(dir, "wide");
  const html = readFileSync(join(dir, "index.html"), "utf8");
  assert.match(html, /1920/, "wide width present");
  console.log("ok - wide format");
}

// Solo mode: only the solo scene, timed from zero, duration = its own length
{
  const dir = fixture(structuredClone(base));
  run(dir, "vertical", "--solo", "demo");
  const html = readFileSync(join(dir, "index.html"), "utf8");
  assert.match(html, /scene-demo/, "solo scene present");
  assert.ok(!html.includes('id="scene-hook"'), "other scenes omitted in solo");
  assert.match(html, /data-start="0"/, "solo starts at zero");
  assert.match(html, /data-duration="10"/, "demo solo lasts 20 beats * 0.5s");
  console.log("ok - solo scene");
}

// Unknown format fails loud
{
  const dir = fixture(structuredClone(base));
  let failed = false;
  try {
    run(dir, "ultrawide");
  } catch {
    failed = true;
  }
  assert.ok(failed, "unknown format exits non-zero");
  console.log("ok - unknown format rejected");
}

console.log("shells.mjs integration tests passed");
