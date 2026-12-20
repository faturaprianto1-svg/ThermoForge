import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  instruments,
  make,
  check,
  calc,
  gradeComparison,
  compatible,
  isGold,
  moduleFor,
  percent,
  displayGrade,
  assayValid,
} from "../app/studios/lab/analysis.mjs";
import {
  bondEnergy,
  bondResult,
  sieveRevision,
  sourceChanged,
  bondValid,
} from "../app/studios/lab/analysis.mjs";
import { findCourses, findModules } from "../app/studios/lab/directory.mjs";
import { headerUnit, gradeImportError } from "../app/studios/lab/imports.mjs";
const catalog = JSON.parse(
  readFileSync(new URL("../app/studios/lab/courses.json", import.meta.url)),
);
const near = (x, y) => assert.ok(Math.abs(x - y) < 1e-8, `${x} vs ${y}`);
test("module search covers each name and the linked exercises for every course code", () => {
  const search = (query, members) => findModules(catalog, instruments, query, members);
  assert.deepEqual(search("  "), Object.keys(instruments));
  for (const [key, module] of Object.entries(instruments))
    assert.ok(search(module.name).includes(key), module.name);
  for (const { code, tools } of findCourses(catalog)) {
    const results = search(code);
    for (const key of tools) assert.ok(results.includes(key), `${code} / ${key}`);
  }
  assert.deepEqual(search(" Flotasi ", ["sieve", "gold", "grade"]), ["gold", "grade"]);
  assert.ok(search("flotasi").includes("selectivity"));
  assert.deepEqual(search("1160332", ["grade", "sieve"]), ["grade"]);
  assert.deepEqual(search("Vickers", ["sieve", "gold"]), []);
  assert.deepEqual(search("UJI  tarik"), ["tensile"]);
  assert.deepEqual(search("P80"), ["sieve"]);
  assert.deepEqual(search("magang"), ["fieldbook"]);
  assert.deepEqual(search("Au"), ["gold"]);
  assert.deepEqual(search("Cu"), ["grade"]);
  assert.deepEqual(search("agama"), []);
  assert.deepEqual(search("", []), []);
});

test("course catalog retains the campus, year, title and code, including UPN's repeated codes", () => {
  assert.equal(catalog.rows.length, 197);
  assert.equal(
    new Set(
      catalog.rows.map(([s, , code, name]) =>
        [s, catalog.campuses[s][1], code, name].join("|"),
      ),
    ).size,
    197,
  );
  assert.equal(new Set(catalog.rows.map((r) => r[4])).size, 64);
  assert.equal(findCourses(catalog, "1160732", "UPN").length, 2);
  assert.equal(findCourses(catalog, "MG2213", "ITB", "4")[0].tools[0], "sieve");
  assert.deepEqual(
    ["ITB", "UPN", "ITS"].map((k) => findCourses(catalog, "", k).length),
    [66, 67, 64],
  );
  assert.equal(findCourses(catalog, "", "ITS", "Pilihan").length, 19);
  for (const [query, tool] of [
    ["kominusi", "sieve"],
    ["energi bond", "sieve"],
    ["ayakan", "sieve"],
    ["sieve", "sieve"],
    ["flotasi", "gold"],
    ["Au", "gold"],
    ["Cu", "grade"],
    ["recovery", "gold"],
    ["corrosion", "corrosion"],
    ["tensile", "tensile"],
  ]) {
    assert.ok(
      findCourses(catalog, query).some((hit) => hit.tools.includes(tool)),
      query,
    );
  }
  assert.equal(findCourses(catalog, "MG2213", "ITS").length, 0);
  assert.deepEqual(findCourses(catalog, "TL234206")[0].tools, ["phase"]);
});
test("Au g/t is converted once, kept in legacy percent rows, and returned as grams", () => {
  const p = make("gold");
  assert.equal(p.k, "grade");
  assert.equal(percent("1", "g/t"), 0.0001);
  assert.equal(displayGrade(p, percent("0,000001", "g/t")), 0.000001);
  near(p.rows[0][2], 0.0005);
  const d = calc(JSON.parse(JSON.stringify(p)));
  assert.equal(d.head[2], "Kadar Au (g/t)");
  near(d.rows[2][1], 950);
  [5, 4, 1].forEach((v, i) => near(d.rows[i][3], v));
  [80, 5, 1 / 0.95].forEach((v, i) => near(d.vals[i], v));
  p.rows[1][2] = percent("62,5", "g/t");
  near(calc(p).vals[0], 62.5);
  p.rows[1][2] = percent(100, "g/t");
  near(calc(p).vals[0], 100);
  for (const bad of [101, 110, -1, "Infinity", 2000000]) {
    p.rows[1][2] = percent(bad, "g/t");
    assert.throws(() => calc(p), RangeError);
  }
  p.rows[1][2] = 0.008;
  for (const bad of [0, 1000, 2000]) {
    p.rows[1][1] = bad;
    assert.equal(check(p).ok, false);
  }
  p.rows[1][1] = 50;
  p.assay.basis = "wet";
  assert.equal(check(p).ok, false);
});
test("Legacy unlabelled data stays in percent, never becomes gold or a cross-element comparison", () => {
  const cu = make("grade"),
    au = make("gold"),
    old = structuredClone(cu);
  delete old.assay;
  assert.ok(!isGold(old) && assayValid(old));
  assert.equal(moduleFor(old).cols[2], "Kadar (%)");
  for (const p of [cu, old]) {
    [81.6, 12, 0.5227272727].forEach((v, i) => near(calc(p).vals[i], v));
    assert.equal(compatible(au, p), false);
    assert.throws(() => gradeComparison(au, p));
  }
  assert.equal(compatible(old, cu), false);
  assert.equal(compatible(old, structuredClone(old)), true);
});
test("flotation compares grade, recovery and mass yield in physical units or percentage points", () => {
  const a = make("gold"),
    b = make("gold", true);
  const delta = gradeComparison(a, b);
  assert.equal(delta.differentFeed, false);
  assert.deepEqual(
    delta.rows.slice(0, 3).map((r) => r.slice(1)),
    [
      [80, 90, 10, "g/t"],
      [80, 72, -8, "poin persentase"],
      [5, 4, -1, "poin persentase"],
    ],
  );
  b.rows[0][1] = 1200;
  assert.equal(gradeComparison(a, b).differentFeed, true);
});
test("unit detection, explicit confirmation and mixed-basis safeguards", () => {
  assert.equal(headerUnit("Kadar Au (g / t)", ["g/t", "%"]), "g/t");
  assert.equal(headerUnit("Mass (kg)", ["g", "kg"]), "kg");
  const cols = ["Produk", "Massa kering (kg)", "Kadar Au (g/t)"];
  assert.equal(gradeImportError(cols, "Au", "kg", "g/t"), "");
  for (const params of [
    ["Cu", "kg", "g/t"],
    ["Au", "g", "g/t"],
    ["Au", "kg", "%"],
    ["Au", "kg", ""],
  ])
    assert.ok(gradeImportError(cols, ...params));
  assert.ok(gradeImportError(["Produk", "Massa basah", "Kadar"], "Au", "kg", "g/t"));
});
test("Bond work index, manual source, valid curve, rejects reversed sizes and ambiguity", () => {
  const b = {
    version: 1,
    mode: "paired",
    wi: "12",
    mass: "10",
    same: true,
    source: "WI-01",
    manual: "",
    pSource: "",
  };
  assert.ok(bondValid(b));
  const v = bondResult(b, 1600, 100);
  near(v.energy, 9);
  near(v.total, 90);
  for (const args of [
    [0, 100, 12],
    [1600, null, 12],
    [1600, 1600, 12],
    [10, 20, 12],
    [1600, 100, 0],
    [1600, 100, Infinity],
    [1600, 100, 12, -1],
  ])
    assert.throws(() => bondEnergy(...args), RangeError);
  for (const field of ["same", "source"])
    assert.throws(() => bondResult({ ...b, [field]: "" }, 1600, 100));
  const p = make("sieve");
  p.rows = [
    [500, 100],
    [400, 0],
    [100, 250],
    ["Pan", 150],
  ];
  assert.throws(() => bondResult(b, 1600, calc(p).vals[2]));
  p.rows = [
    [500, 250],
    [100, 100],
    ["Pan", 150],
  ];
  assert.throws(() => bondResult(b, calc(p).vals[2], 100));
  const manual = { ...b, mode: "manual", manual: "100", mass: "" };
  assert.throws(() => bondResult(manual, 1600, 200));
  assert.equal(bondResult({ ...manual, pSource: "S02" }, 1600, null).total, null);
});
test("Bond snapshots detect stale or deleted sources, preserving measurements and warning notes", () => {
  const p = make("sieve"),
    q = make("sieve", true);
  const saved = {
    feed: sieveRevision(p),
    product: sieveRevision(q),
    at: new Date().toISOString(),
  };
  const b = { mode: "paired", saved };
  const archived = structuredClone(q);
  assert.equal(sourceChanged(b, p, archived, [q]), false);
  q.step = 5;
  q.metric = 2;
  assert.equal(sourceChanged(b, p, archived, [q]), false);
  q.rows[1][1] = 29;
  assert.equal(sourceChanged(b, p, archived, [q]), true);
  assert.equal(sourceChanged(b, p, archived, []), true);
  assert.equal(sourceChanged({ ...b, mode: "manual" }, p, archived, []), false);
  p.why = "Timbang ulang";
  assert.equal(sourceChanged(b, p, archived, [archived]), true);
});
