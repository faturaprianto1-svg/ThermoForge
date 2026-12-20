import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  check,
  calc,
  make,
  moduleFor,
  instruments,
  paramsOk,
} from "../app/studios/lab/analysis.mjs";
import { comparisonIssue } from "../app/studios/lab/experiments.mjs";
import { supportCatalog, conversions, isSafeEntry } from "../app/studios/lab/support.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";

const read = (name) => readFileSync(new URL("../" + name, import.meta.url));
const courses = JSON.parse(read("app/studios/lab/courses.json"));
const near = (a, b) =>
  assert.ok(Math.abs(a - b) < 1e-9 * Math.max(1, Math.abs(b)), a + " vs " + b);
const sample = (k, rows, options = {}) => ({ ...make(k), rows, ...options });
const result = (...args) => calc(sample(...args));
function invalid(...args) {
  const p = sample(...args);
  assert.equal(check(p).ok, false, JSON.stringify(p.rows));
  assert.throws(() => calc(p), RangeError);
}
test("R6 links every supporting course with campus and semester preserved", () => {
  const all = findCourses(courses);
  assert.equal(all.length, 217);
  const r6 = all.filter((c) => courses.topics[c.topic][0] === "R6");
  assert.equal(r6.length, 32);
  assert.equal(all.filter((c) => !c.tools.length).length, 0);
  assert.equal(Object.keys(supportCatalog).length, 12);
  assert.deepEqual(
    new Set(r6.flatMap((x) => x.tools)),
    new Set([...Object.keys(supportCatalog), "compute"]),
  );
  for (const [topic, keys] of Object.entries({
    math: "MA1101 MA1201 MG2113 1100013 1160043 1160712 SM234101 SM234202 TL234309",
    physics: "FI1101 FI1201 1100023 1160052 SF234102 TL234310",
    essay: "WI2004 WI2005 1000132 1000122 1160252 UG234912 UG234914",
    intern: "MG3090 1160081 1160181 1160522 TL234737 TL234856 TL234857",
    drawing: "MG2115 1160722 TL234102",
  })) {
    const matches = r6.filter((t) => t.topic === topic);
    assert.deepEqual(new Set(matches.map((c) => c.code)), new Set(keys.split(" ")));
    for (const { school, semester, code, index, tools } of matches) {
      assert.ok(tools.length && tools.every((k) => instruments[k]));
      assert.ok(findCourses(courses, code, school, semester).some((x) => x.index === index));
    }
  }
  for (const [q, k] of Object.entries({
    integral: "calculus",
    residu: "regression",
    "gas ideal": "gas",
    kalorimetri: "calorimetry",
    sitasi: "references",
    "diagram alir": "symbols",
    magang: "fieldbook",
    glosarium: "glossary",
    "keterangan gambar": "figures",
    "konversi satuan": "convert",
    sketsa: "drawing",
    "usaha gaya": "work",
  }))
    assert.equal(findCourses(courses, q)[0].tools[0], k, q);
});
test("R6 migration retains owner policies and protects type and payload constraints", () => {
  const sql = read("supabase/migrations/20261220103807_lab_r6_support.sql").toString();
  const throughR6 = Object.keys(instruments).filter(k => !instruments[k].release || ["R5","R6"].includes(instruments[k].release));
  const keys = new Set(throughR6.map((k) => make(k).k));
  assert.equal(keys.size, 65);
  assert.equal(throughR6.length, 66);
  const list = sql.match(/payload->>'k' in \(([\s\S]+?)\)/)[1];
  assert.deepEqual(new Set([...list.matchAll(/'([a-z]+)'/g)].map((m) => m[1])), keys);
  assert.match(sql, /jsonb_array_length\(payload->'rows'\) <= 1000/);
  assert.match(sql, /octet_length\(payload::text\) <= 4194304/);
  assert.match(
    sql,
    /validate constraint thermoforge_lab_projects_r6_check;[\s\S]*drop constraint thermoforge_lab_projects_r5_check;/,
  );
  assert.doesNotMatch(sql, /drop policy|disable row level security|grant\s/i);
});
const expected = {
  convert: [373.15, 273.15, 373.15],
  calculus: [5.5, 0.25, -3],
  regression: [5.1, 2.2, 121 / 130],
  work: [2, 100, 20],
  gas: [1728.94389649, 124.71693927, 249.43387854],
  calorimetry: [-256, 3344, 3600],
  drawing: [23.625 * Math.PI, 156.25 * Math.PI, 50],
  symbols: [45, 55, 100],
  glossary: [3, 2, 1],
  references: [2, 1, 0],
  figures: [1, 1, 80],
  fieldbook: [2, 2, 0],
};
const art = new Set();
for (const k of Object.keys(supportCatalog)) {
  test(
    k + " · illustration, sample, reference, chart, table, project round-trip and import",
    () => {
      const img = read("assets/visuals/lab/" + k + ".webp");
      assert.equal(img.toString("ascii", 8, 12), "WEBP");
      assert.ok(img.includes(Buffer.from("ALPH")));
      assert.ok(!art.has(img.toString("base64")));
      art.add(img.toString("base64"));
      assert.equal(comparisonIssue(make(k), make(k, true)), "");
      expected[k].forEach((x, j) => near(calc(make(k)).vals[j], x));
      for (const ref of [true, false]) {
        const p = make(k, ref),
          m = moduleFor(p),
          before = JSON.stringify(p),
          d = calc(p);
        assert.equal(JSON.stringify(p), before);
        assert.ok(d.pts.length && d.pts.flat().every(Number.isFinite));
        assert.ok(d.rows.every((row) => row.length === d.head.length));
        assert.equal(d.traces.length, 3);
        assert.ok(d.vals.every(Number.isFinite));
        const csv = [m.cols, ...p.rows]
          .map((row) => row.map((x) => '"' + String(x).replaceAll('"', '""') + '"').join(";"))
          .join("\n");
        const body = splitCSV(csv, m.cols.length === 1).slice(1);
        assert.deepEqual(result(k, body).vals, d.vals);
        assert.deepEqual(calc(JSON.parse(before)).rows, d.rows);
        invalid(k, []);
        invalid(k, [[]]);
        invalid(k, Array(1001).fill(p.rows[0]));
        for (let j = 0; j < m.cols.length; j++) {
          const rows = structuredClone(p.rows);
          rows[0][j] = " ";
          invalid(k, rows);
          rows[0][j] = "x".repeat(241);
          invalid(k, rows);
        }
      }
    },
  );
}
test("Unit pairs round trip, absolute zero, unit-specific comparison and forged options", () => {
  const convert = (x, pair) => result("convert", [[x]], { context: { pair } }).vals[0];
  for (const [pair, [a, b]] of conversions) {
    near(convert(convert(42, pair), b + " → " + a), 42);
  }
  assert.equal(conversions.size, 32);
  near(convert(-273.15, "°C → K"), 0);
  near(convert(1, "atm → kPa"), 101.325);
  invalid("convert", [[20]], { imported: { units: ["kg"] } });
  near(convert(3.6, "MJ → kWh"), 1);
  invalid("convert", [[-273.16]]);
  invalid("convert", [[-1]], { context: { pair: "K → °C" } });
  const p = sample("convert", [[1]], { context: { pair: "mm → m" } });
  assert.equal(moduleFor(p).metrics[0][1], "m");
  assert.ok(comparisonIssue(p, make("convert")));
  p.context.pair = "m → kg";
  assert.ok(!paramsOk(p));
  invalid("convert", [[1]], { context: p.context });
});
test("Signed areas, unequal intervals, interpolation bounds, regression residuals and negative work", () => {
  near(
    result("calculus", [
      [-2, -2],
      [0, 0],
      [1, 1],
    ]).vals[0],
    -1.5,
  );
  near(
    result("work", [
      [0, 0],
      [200, -100],
    ]).vals[0],
    -10,
  );
  invalid("calculus", [
    [0, 1],
    [0, 2],
  ]);
  invalid("work", [
    [1, 3],
    [0, 2],
  ]);
  invalid("regression", [
    [1, 1],
    [2, 1],
    [3, 1],
  ]);
  invalid("regression", [
    [1, 1],
    [1, 2],
    [1, 3],
  ]);
  invalid(
    "regression",
    [
      [1, 3],
      [2, 5],
      [3, 7],
    ],
    { params: [4] },
  );
  const r = result("regression", [
    [3, 7],
    [2, 5],
    [1, 3],
  ]);
  assert.deepEqual(r.vals, [5, 2, 1]);
  assert.deepEqual(
    r.rows.map((x) => x.at(-1)),
    [0, 0, 0],
  );
});
test("Gas compression, domain checks, heat gain and loss", () => {
  const gas = result("gas", [[20], [10]]);
  near(gas.vals[0], -expected.gas[0]);
  near(gas.vals[1], expected.gas[2]);
  invalid("gas", [[0], [1]]);
  invalid("gas", [[1], [2], [1]]);
  invalid("gas", [[1], [2]], { params: [1, 0] });
  invalid("calorimetry", [[1, 0, 20, 40]]);
  invalid("calorimetry", [[1, 1, -274, 25]]);
  assert.deepEqual(
    result("calorimetry", [
      [1, 1, 0, 5],
      [2, 1, 5, 2.5],
    ]).vals,
    [0, 5, 5],
  );
});
test("Drawing scale never changes mass geometry and both splitter outlets conserve feed", () => {
  const v = result("drawing", [[10, 20]], { params: [3, 1] });
  near(v.vals[0], Math.PI);
  assert.equal(v.vals[2], 30);
  invalid("drawing", [[0, 20]]);
  invalid("drawing", [[20, 20]], { params: [1, 0] });
  for (const a of [0, 1, 50, 99.9, 100]) {
    const [x, y, z] = result("symbols", [[50, a]]).vals;
    near(x + y, z);
  }
  invalid("symbols", [[10, 101]]);
  invalid("symbols", [[0, 40]]);
});
test("Text tools flag duplicate translations, incomplete figures and duplicate sources", () => {
  const r = result("glossary", [
    [" BIJIH ", "ore", "X", "A"],
    ["bijih", "ore", "Y", "B"],
    ["kadar", "grade", "C", "B"],
  ]);
  assert.deepEqual(r.vals, [2, 1, 2]);
  invalid("glossary", [["a", "-", "b", "c"]]);
  invalid("references", [["Tim", 2025.5, "A", "-"]]);
  assert.deepEqual(
    result("references", [
      ["Tim", 2024, "Data A", "-"],
      ["tim", 2024, "data  A", "B"],
    ]).vals,
    [1, 1, 1],
  );
  assert.deepEqual(result("figures", [[2, "A", "B", "x (1)", "y"]]).vals, [0, 1, 60]);
  invalid("figures", [[0, "a", "b", "c", "d"]]);
});
test("Fieldbook checks aliases, contact patterns, day order and digest structure", () => {
  const row = [1, "A-01", "Pengukuran selesai", "-", "a".repeat(64)];
  assert.deepEqual(
    result("fieldbook", [row, [2, "a-01", "Data tambahan", "-", "-"]]).vals,
    [2, 1, 1],
  );
  for (const [i, x] of [
    [1, "Nama Pabrik"],
    [2, "a@example.org"],
    [2, "0812 3456 7890"],
    [3, "https://example.org"],
    [4, "private-file.csv"],
  ]) {
    const copy = [...row];
    copy[i] = x;
    invalid("fieldbook", [copy]);
  }
  invalid("fieldbook", [[2, ...row.slice(1)], row]);
  assert.ok(isSafeEntry("Periksa ulang massa 25 g."));
});
