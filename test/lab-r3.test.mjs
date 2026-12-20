import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { make, calc, check, paramsOk, instruments } from "../app/studios/lab/analysis.mjs";
import { comparisonIssue } from "../app/studios/lab/experiments.mjs";
import { specialtyCatalog } from "../app/studios/lab/specialties.mjs";
import { processCatalog } from "../app/studios/lab/processCatalog.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";
import { gasState, oxidation } from "../app/studios/lab/engineering.mjs";

const near = (x, y, tol = 1e-7) =>
  assert.ok(Number.isFinite(x) && Math.abs(x - y) < tol, `${x} vs ${y}`);
function reject(k, rows, options = {}) {
  const p = { ...make(k), rows, ...options };
  assert.equal(check(p).ok, false, k);
  assert.throws(() => calc(p), RangeError);
}
const measured = (k, rows, options = {}) => calc({ ...make(k), rows, ...options });

test("Every R3 course has a real exercise, and each exercise has artwork, reference data and persistence", () => {
  const catalog = JSON.parse(
    readFileSync(new URL("../app/studios/lab/courses.json", import.meta.url)),
  );
  const courses = findCourses(catalog).filter((x) => catalog.topics[x.topic][0] === "R3");
  assert.equal(courses.length, 79);
  const legacy = Object.keys(instruments).filter((k) => !specialtyCatalog[k] && !processCatalog[k]?.release);
  assert.equal(legacy.filter((k) => processCatalog[k]).length, 20);
  assert.equal(legacy.length, 34);
  for (const hit of courses)
    assert.ok(hit.tools.length && hit.tools.every((k) => instruments[k]));
  const migration = readFileSync(
    new URL("../supabase/migrations/20261220054143_lab_r3_processes.sql", import.meta.url),
    "utf-8",
  );
  for (const k of legacy) {
    assert.ok(migration.includes(`'${make(k).k}'`));
    if (!processCatalog[k]) continue;
    assert.ok(
      courses.some((h) => h.tools.includes(k)),
      k,
    );
    const art = readFileSync(new URL(`../assets/visuals/lab/${k}.webp`, import.meta.url));
    assert.equal(art.toString("ascii", 8, 12), "WEBP");
    const p = make(k),
      q = make(k, true);
    assert.equal(comparisonIssue(p, q), "", k);
    for (const item of [p, q]) {
      const original = JSON.stringify(item);
      const d = calc(item);
      assert.deepEqual(calc(JSON.parse(original)).vals, d.vals);
      assert.equal(JSON.stringify(item), original);
      assert.ok(
        d.rows.every((r) => r.length === d.head.length),
        k,
      );
      assert.equal(d.vals.length, 3);
      assert.equal(d.traces.length, 3);
      assert.ok(d.pts.every((row) => row.every(Number.isFinite)));
      assert.ok(d.additional?.rows.every((r) => r.length === d.additional.head.length) ?? true);
      const bad = structuredClone(item);
      bad.rows[0][0] = "";
      assert.equal(check(bad).ok, false);
      for (const [field] of processCatalog[k].fields) {
        const copy = structuredClone(item);
        copy.context[field] = "   ";
        assert.equal(!!paramsOk(copy), false);
      }
    }
  }
  for (const [q, k] of Object.entries({
    "neraca pabrik": "plant",
    NPV: "finance",
    MG3111: "furnace",
    MG3215: "control",
    Biot: "thermal",
    Reynolds: "flow",
    K3: "safety",
    pengelasan: "welding",
    NDT: "inspection",
  }))
    assert.equal(findCourses(catalog, q)[0].tools[0], k, q);
});

test("Network conserves intermediate flows, catches cancelling errors and rejects disconnected islands", () => {
  const p = make("plant");
  assert.deepEqual(calc(p).vals, [50, 8, 0]);
  p.rows[1][2] = 49;
  const d = calc(p);
  assert.deepEqual(
    d.additional.rows.map((x) => x[3]),
    [1, -1],
  );
  assert.ok(d.notice);
  near(d.vals[2], 0.54);
  reject("plant", [...p.rows, [3, 4, 5, 20, 0, 0], [4, 3, 5, 20, 0, 0]]);
  reject("plant", [
    [0, 1, 2, 10, 0, 0],
    [1, 99, 2, 10, 0, 0],
  ]);
  const cycle = measured("plant", [
    [0, 1, 10, 20, 5, 0],
    [1, 2, 11, 20, 4, 0],
    [2, 1, 1, 20, 1, 0],
    [2, 0, 10, 20, 0, 0],
  ]);
  assert.deepEqual(cycle.vals, [1, 0, 0]);
});
test("CO furnace reports atom residuals and heat per tonne with correct kmol conversion", () => {
  const d = measured("furnace", [[2, 1, 2, 0, 0, 500, 2]]);
  near(d.vals[0], 1);
  near(d.vals[1], 565.9906);
  near(d.vals[2], 32.9953);
  assert.deepEqual(d.rows[0].slice(10, 12), [0, 0]);
  assert.ok(calc(make("furnace", true)).notice);
  reject("furnace", [[4, 1, 4, 0, 0, 100, 2]]);
});
test("Shomate uses common gas range, piecewise coefficients and one mol O2 for both reactions", () => {
  near(gasState("CO", 1000).s, 234.53483, 0.001);
  near(oxidation(1000, "CO", "CO2")[2], -391.22667, 0.001);
  near(oxidation(1000, "H2", "H2O")[2], -385.18103, 0.001);
  for (const t of [500, 700, 1000, 1200, 1300, 1700, 2000, 2500, 6000])
    assert.ok(Number.isFinite(oxidation(t, "H2", "H2O")[2]));
  reject("thermo", [[499], [600]]);
  reject("thermo", [[1000], [6001]]);
  assert.deepEqual(splitCSV("Suhu (K)\n500,5\n1000", true), [
    ["Suhu (K)"],
    ["500,5"],
    ["1000"],
  ]);
});
test("Proximate analysis distinguishes ar, dry and daf and rejects zero daf", () => {
  const d = measured("coal", [[10, 9, 27]]);
  near(d.vals[0], 54);
  near(d.vals[1], 60);
  near(d.vals[2], 200 / 3);
  reject("coal", [[10, 90, 0]]);
  reject("coal", [[35, 35, 35]]);
});
test("Pipe loss avoids transition and out-of-range values", () => {
  const p = { params: [1000, 10, 1, 1000] };
  const d = measured("flow", [[1000], [2300], [4000], [100000], [100001]], p);
  near(d.rows[0][3], 0.064);
  near(d.rows[0][4], 320000);
  assert.equal(d.rows[1][2], "Transisi");
  assert.deepEqual(d.rows[1].slice(3), ["Tidak dihitung", "Tidak dihitung"]);
  near(d.rows[2][3], 0.3164 / 4000 ** 0.25);
  assert.equal(d.vals[1], null);
  assert.equal(d.vals[2], null);
  assert.ok(d.notice);
  reject("flow", [[0]]);
});
test("Heat transfer withholds the lumped approximation at Bi ≥ 0.1", () => {
  const p = make("thermal");
  near(calc(p).vals[1], 25 + 775 * Math.exp(-240 / 195));
  p.params[7] = 900;
  const d = calc(p);
  near(d.vals[0], 0.1);
  assert.deepEqual(d.rows[0].slice(2), ["Tidak dihitung", "Tidak dihitung"]);
  assert.equal(d.vals[1], null);
  assert.equal(d.lines.length, 0);
  assert.ok(d.notice);
  reject("thermal", [
    [0, 20],
    [1, -274],
  ]);
});
test("Settling time uses the full tail, including a reverse step and late excursion", () => {
  assert.deepEqual(calc(make("control")).vals, [15, 4, 1]);
  const rows = [
    [0, 100],
    [1, 10],
    [2, 20],
    [3, 19],
    [4, 20],
  ];
  const p = { params: [100, 20, 2] };
  const d = measured("control", rows, p);
  assert.deepEqual(d.vals, [12.5, 2, 0]);
  assert.equal(measured("control", [...rows, [5, 35]], p).vals[1], null);
  reject("control", rows, { params: [20, 20, 1] });
});
test("Linear and quadratic interpolation reproduce tabulated and polynomial values", () => {
  const r = [
    [1, 1],
    [2, 4],
    [3, 9],
  ];
  assert.deepEqual(measured("compute", r, { params: [1.5, 2.25] }).vals, [2.5, 2.25, 0.25]);
  assert.deepEqual(measured("compute", r, { params: [3, 9] }).vals, [9, 9, 0]);
  reject("compute", r, { params: [4, 16] });
});
test("Chvorinov squared ratio and documented constant", () => {
  assert.deepEqual(calc(make("casting")).vals, [1, 4, 4]);
  reject("casting", [[10, 0]]);
});
test("Forming accumulates reductions without adding percentages and checks volume", () => {
  const d = calc(make("forming"));
  near(d.vals[0], 50);
  near(d.vals[1], Math.log(2));
  const q = calc(make("forming", true));
  assert.ok(q.notice);
  assert.equal(q.vals[1], null);
  reject("forming", [[120, 500]]);
});
test("Arc energy converts mm/min once, efficiency is a fraction", () => {
  const r = [[200, 25, 300, 240]];
  assert.deepEqual(measured("welding", r).vals, [0.8, 1, 240]);
  reject("welding", r, { params: [80, 10] });
});
test("Coating thickness weights the full coated area", () => {
  const d = measured(
    "coating",
    [
      [10, 10.1, 10],
      [10, 10.6, 30],
    ],
    { params: [10] },
  );
  near(d.vals[0], 17.5);
  near(d.vals[1], 175);
  reject("coating", [[20, 10, 5]]);
});
test("NDT marks missing image evidence, keeps readings separate from causal hypotheses", () => {
  const p = make("inspection"),
    d = calc(p);
  assert.ok(d.notice);
  assert.deepEqual(d.vals, [2, 2.4, 15]);
  assert.equal(calc({ ...p, evidence: { name: "original.jpg" } }).notice, "");
  reject("inspection", [[10, -2, 3]]);
});
test("Mode I uses half length, metres and the central crack geometry limit", () => {
  const d = measured("fracture", [[10, 100]]);
  near(d.vals[0], 100 * Math.sqrt((0.01 * Math.PI) / Math.cos(0.1 * Math.PI)));
  reject("fracture", [[31, 100]]);
});
test("Riffle splitter distinguishes deliberate rejection from unaccounted material", () => {
  assert.deepEqual(calc(make("sampling")).vals, [12.5, 4, 0]);
  reject("sampling", [[700, 301, 10]]);
  reject("sampling", [[500, 500, 30]]);
});
test("Point and grain counts are pooled, disjoint and integral", () => {
  const d = measured("mineralogy", [
    [0, 10, 2, 1, 1, 2],
    [10, 20, 2, 5, 2, 8],
  ]);
  assert.deepEqual(d.vals, [40, 30, 10]);
  reject("mineralogy", [[0, 10, 1.5, 2, 1, 3]]);
  reject("mineralogy", [
    [0, 10, 2, 1, 1, 2],
    [9, 20, 2, 5, 2, 8],
  ]);
});
test("Inventory uses one system boundary and a ratio of totals", () => {
  const p = make("footprint"),
    d = calc(p);
  near(d.vals[0], 100 / 30);
  near(d.vals[2], (2900 + 0.7 * 14600) / 30);
  near(d.additional.rows[4][2], 11900 / 30);
  assert.ok(comparisonIssue(p, { ...p, params: [0.4] }));
  assert.ok(comparisonIssue(p, { ...p, context: { ...p.context, boundary: "Other route" } }));
});
test("Scrap rejects a metal surplus and normalizes losses against product tonnage", () => {
  const d = measured("recycle", [[10, 90, 8, 100, 2400, 400]]);
  near(d.vals[0], 800 / 9);
  near(d.vals[1], 125);
  near(d.vals[2], 300);
  reject("recycle", [[10, 80, 9, 100, 2400, 400]]);
});
test("NPV includes year zero once, discounts end-year cash and shifts selling price only", () => {
  const rows = [
      [2026, 1, 110, 10, 5, -5],
      [2027, 2, 60, 10, 10, 0],
    ],
    p = { params: [100, 10, 10, 2025] };
  const d = measured("finance", rows, p);
  near(d.vals[0], -100 + 90 / 1.1 + 90 / 1.21);
  near(d.vals[1], -100 + 79 / 1.1 + 78 / 1.21);
  near(d.vals[2], -100 + 101 / 1.1 + 102 / 1.21);
  assert.equal(d.pts[0][1], -100);
  reject("finance", rows.slice(1), p);
  assert.ok(
    comparisonIssue(make("finance"), { ...make("finance"), params: [1, 11, 10, 2025] }),
  );
});
test("Safety records require a local SOP and stop short of authorizing work", () => {
  const p = make("safety"),
    d = calc(p);
  assert.deepEqual(d.vals, [20, 10, 2]);
  assert.match(d.notice, /pengawas/);
  reject("safety", [[5, 6, 2, 1]]);
  p.context.sop = "";
  assert.equal(check(p).ok, false);
});
