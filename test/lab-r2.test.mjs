import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  calc,
  check,
  make,
  moduleFor,
  instruments,
  paramsOk,
} from "../app/studios/lab/analysis.mjs";
import {
  comparisonIssue,
  experiments,
  tensileProperties,
  critical95,
} from "../app/studios/lab/experiments.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";

const near = (x, y, tol = 1e-8) => assert.ok(Math.abs(x - y) < tol, `${x} vs ${y}`);
function invalid(p) {
  assert.equal(check(p).ok, false, p.k);
  assert.throws(() => calc(p), RangeError);
}
test("R2 directory routes courses and Indonesian terms to real modules", () => {
  const catalog = JSON.parse(
    readFileSync(new URL("../app/studios/lab/courses.json", import.meta.url)),
  );
  for (const [query, key] of Object.entries({
    MG3214: "leach",
    1160341: "leach",
    TL234206: "phase",
    TL234420: "heat",
    MG3113: "heat",
    TL234527: "vickers",
    1160751: "vickers",
    1160491: "corrosion",
    MG4112: "stats",
    MG2214: "kinetics",
    Faraday: "electro",
    Arrhenius: "arrhenius",
    Vickers: "vickers",
    kalibrasi: "calibration",
    "uji tarik": "tensile",
  }))
    assert.equal(findCourses(catalog, query)[0].tools[0], key, query);
  for (const { topic, tools } of findCourses(catalog)) {
    if (catalog.topics[topic][0] === "R2") assert.ok(tools.length);
    for (const t of tools) assert.ok(Object.hasOwn(instruments, t));
  }
});
test("R2 sample and comparison projects survive serialization and retain raw data", () => {
  assert.equal(Object.keys(experiments).filter((k) => !experiments[k].fields).length, 9);
  for (const k of Object.keys(experiments)) {
    const art = readFileSync(new URL(`../assets/visuals/lab/${k}.webp`, import.meta.url));
    assert.equal(art.toString("ascii", 8, 12), "WEBP");
    for (const ref of [false, true]) {
      const p = make(k, ref),
        original = JSON.stringify(p),
        d = calc(JSON.parse(original));
      assert.ok(paramsOk(p));
      assert.equal(p.modelVersion, 1);
      assert.equal(d.vals.length, 3);
      assert.ok(
        d.rows.every((r) => r.length === d.head.length),
        k,
      );
      assert.ok(d.traces.every((x) => x.length > 0));
      assert.equal(JSON.stringify(p), original);
      assert.deepEqual(calc(p).vals, d.vals);
      assert.equal(moduleFor(p).cols.length, p.rows[0].length);
      assert.equal(comparisonIssue(p, make(k, !ref)), "");
      p.rows[0][0] = "";
      invalid(p);
    }
  }
});
test("Leaching accounts for prior aliquots exactly once, before the next withdrawal", () => {
  const p = make("leach");
  assert.deepEqual(calc(p).vals, [80, 0.8, 1]);
  p.params[2] = "0,01";
  p.rows = splitCSV("0;2;0,11;2;100\n5;1,9;0,21;2;50\n10;1,85;0,23;2;0");
  const d = calc(p);
  near(d.rows[0][6], 0);
  near(d.rows[1][6], 0.02);
  near(d.rows[2][6], 0.04);
  near(d.vals[1], 0.854);
  for (const [j, x] of [
    [0, 5],
    [1, 0],
    [2, 1],
    [2, 0.005],
    [3, 0.5],
    [4, 1851],
  ]) {
    const q = structuredClone(p);
    q.rows[2][j] = x;
    invalid(q);
  }
});
test("Faraday integrates interval charge, incremental deposit and cell energy", () => {
  const p = make("electro");
  p.rows = [
    [1, 1, 2, 0.01],
    [2, 2, 3, 0.03],
  ];
  const d = calc(p),
    m = (300 * 63.546) / (2 * 96485.33212);
  near(d.vals[0], m);
  near(d.vals[1], 4 / m);
  near(d.vals[2], 14 / 60 / 0.04);
  p.rows[0][3] = p.rows[1][3] = 0;
  assert.equal(calc(p).vals[2], null);
  p.params[1] = 2.1;
  invalid(p);
});
test("Lever rule requires a cited tie line and internal composition at the chosen temperature", () => {
  const p = make("phase");
  assert.deepEqual(calc(p).vals, [60, 40, 50]);
  for (const row of [
    [20, 20, 70],
    [20, 71, 70],
    [40, 40, 40],
    [-1, 0, 100],
    [10, 90, 120],
  ])
    invalid({ ...p, rows: [row] });
  invalid({ ...p, origin: " " });
  invalid({ ...p, params: [-273.15] });
  invalid({ ...p, rows: [...p.rows, ...p.rows] });
});
test("Heat history preserves gaps in measured hardness and never synthesizes HV", () => {
  const p = make("heat");
  p.rows = [
    [0, -12, 150],
    [1, 600, ""],
    [2, 20, 245],
  ];
  const d = calc(p);
  assert.deepEqual(d.vals, [600, 245, 95]);
  assert.equal(d.markers.length, 2);
  assert.equal(d.rows[1][2], "Belum diukur");
  p.rows[0][2] = "";
  invalid(p);
});
test("Vickers calculates per impression, sample standard deviation needs repetitions", () => {
  const p = make("vickers");
  p.rows = [[0.19, 0.21]];
  const d = calc(p);
  near(d.vals[0], 463.6);
  assert.equal(d.vals[1], null);
  p.rows.push([0.4, 0.4]);
  near(calc(p).vals[1], (463.6 - 115.9) / Math.sqrt(2));
  assert.ok(comparisonIssue(p, { ...p, params: [1] }));
  p.rows[0][0] = 0;
  invalid(p);
});
test("Tensile modulus uses fractional strain and yield interpolates the offset crossing", () => {
  const a = [
    [0, 0],
    [0.05, 100],
    [0.1, 200],
    [0.3, 350],
    [0.5, 350],
  ];
  const d = tensileProperties(a, 1, 3);
  near(d.modulus, 200);
  near(d.yieldStrain, 0.375);
  near(d.yieldStress, 350);
  assert.equal(tensileProperties(a, 1, 2).modulus, null);
  assert.equal(tensileProperties(a, 1, 5).modulus, null);
  assert.equal(tensileProperties(a.slice(0, 4), 1, 3).yieldStress, null);
  const p = make("tensile");
  delete p.elasticStart;
  delete p.elasticEnd;
  near(calc(p).vals[0], 570);
  near(calc(p).elastic.modulus, 200);
});
test("Coupon comparison requires a shared basis and duration even on older projects", () => {
  const p = make("corrosion"),
    q = make("corrosion", true);
  assert.equal(comparisonIssue(p, q), "");
  near(calc(p).vals[0], 0.4324203821656051);
  assert.ok(comparisonIssue({ ...p, conditions: undefined }, q));
  assert.ok(comparisonIssue({ ...p, conditions: "NaCl 1%" }, q));
  assert.ok(comparisonIssue({ ...p, params: [20, 8] }, q));
  q.rows.pop();
  assert.ok(comparisonIssue(p, q));
});
test("Student intervals are calculated separately by group, including negative readings", () => {
  const p = make("stats");
  p.rows = [
    [2, 1],
    [1, -2],
    [1, 2],
    [2, 3],
    [1, 0],
  ];
  const d = calc(p);
  near(d.vals[0], 0);
  near(d.vals[1], 2);
  near(d.vals[2], (4.302653 * 2) / Math.sqrt(3), 1e-6);
  near(critical95(100), 1.983972, 1e-6);
  assert.equal(d.additional.rows[1][2], 2);
  assert.ok(comparisonIssue(p, { ...p, unit: "kg" }));
  invalid({ ...p, unit: "" });
  invalid({
    ...p,
    rows: [
      [1, 5],
      [2, 6],
    ],
  });
});
test("Calibration back-calculates only inside the standard range and retains residuals", () => {
  const p = make("calibration");
  const d = calc(p);
  near(d.vals[0], 40);
  near(d.vals[1], 4);
  near(d.vals[2], 1);
  for (const row of d.rows) near(row.at(-1), 0);
  invalid({ ...p, params: [999, 1] });
  invalid({ ...p, params: [0.45, 0.1] });
  invalid({
    ...p,
    rows: [
      [0, 1],
      [1, 1],
      [2, 1],
    ],
  });
});
test("Kinetics compares model errors on the original conversion scale", () => {
  const p = make("kinetics");
  p.rows = [0, 1, 2, 3, 4].map((t) => [t, 100 * (1 - Math.exp(-0.15 * t))]);
  let d = calc(p);
  near(d.vals[0], 0.15);
  near(d.vals[2], 0);
  p.rows = [0, 1, 2, 3, 4].map((t) => [t, (100 * 0.2 * t) / (1 + 0.2 * t)]);
  d = calc(p);
  near(d.vals[1], 0.2);
  near(d.vals[2], 0);
  p.rows.at(-1)[1] = 100;
  invalid(p);
});
test("Arrhenius uses Kelvin and natural logs with three distinct temperatures", () => {
  const p = make("arrhenius");
  p.rows = [20, 40, 60, 80].map((t) => [
    t,
    1e6 * Math.exp(-48000 / 8.314462618 / (t + 273.15)),
  ]);
  const d = calc(p);
  near(d.vals[0], 48);
  near(d.vals[1], 1);
  near(d.vals[2], Math.log(1e6));
  invalid({ ...p, rateModel: "" });
  invalid({
    ...p,
    rows: [
      [20, 1],
      [20, 2],
      [40, 3],
    ],
  });
  p.rows[1][1] = 0;
  invalid(p);
});

test("Comparison requires consistent group, units and tie-line source", () => {
  const p = make("stats");
  assert.ok(
    comparisonIssue(p, {
      ...p,
      rows: [
        [2, 10],
        [2, 12],
      ],
    }),
  );
  assert.ok(comparisonIssue({ ...p, unit: "MPa" }, { ...p, unit: "mPa" }));
  const q = make("phase");
  assert.ok(comparisonIssue(q, { ...q, origin: "Different binary system" }));
  assert.ok(comparisonIssue(q, { ...q, params: [500] }));
});
