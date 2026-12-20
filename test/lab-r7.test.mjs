import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  check,
  calc,
  make,
  moduleFor,
  instruments,
  projectModels,
  paramsOk,
} from "../app/studios/lab/analysis.mjs";
import { comparisonIssue } from "../app/studios/lab/experiments.mjs";
import { commonCatalog, principles } from "../app/studios/lab/common.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { labCSV, splitCSV } from "../app/studios/lab/imports.mjs";

const read = (name) => readFileSync(new URL("../" + name, import.meta.url));
const courses = JSON.parse(read("app/studios/lab/courses.json"));
const run = (k, rows) => calc({ ...make(k), rows });
function invalid(k, rows) {
  const p = { ...make(k), rows };
  assert.equal(check(p).ok, false, k);
  assert.throws(() => calc(p), RangeError);
}
test("The engineering directory offers only active modules across all three campuses", () => {
  const all = findCourses(courses);
  assert.equal(all.length, 197);
  assert.equal(new Set(all.map((c) => c.topic)).size, 64);
  assert.ok(all.every((c) => c.tools.length));
  assert.deepEqual(new Set(all.flatMap((c) => c.tools)), new Set(Object.keys(instruments)));
  assert.equal(Object.keys(instruments).length, 66);
  for (const k of Object.keys(commonCatalog)) {
    assert.ok(!Object.hasOwn(instruments, k));
    assert.ok(moduleFor(make(k)).legacyOnly);
  }
  const retired = [
    "WI1101", "1000072", "UG234911", "WI2006", "1000082", "UG234913",
    "WI201X", "1000012", "UG23490X", "WI2003", "1000101", "1000111",
    "1000092", "1000143", "WI2004", "WI2005", "1000132", "1000122",
    "UG234912", "UG234914",
  ];
  for (const q of [
    ...retired, "Pancasila", "Kewarganegaraan", "Agama", "Bahasa", "Bela Negara",
    "Widya Mwat Yasa", "KKN", "Kuliah kerja nyata", "Olahraga", "Olah raga",
  ]) assert.deepEqual(findCourses(courses, q), [], q);
  assert.ok(findCourses(courses, "keragaman").some((c) => c.tools.includes("diversity")));
  assert.deepEqual(findCourses(courses, "1160252")[0].tools, ["glossary", "references", "figures"]);
});
test("R7 accepts the complete project set and retains owner policies and limits", () => {
  const sql = read("supabase/migrations/20261220111221_lab_r7_common.sql").toString();
  const keys = new Set(Object.keys(projectModels).map((k) => make(k).k));
  assert.equal(Object.keys(projectModels).length, 72);
  assert.equal(keys.size, 71);
  const list = sql.match(/payload->>'k' in \(([\s\S]+?)\)/)[1];
  assert.deepEqual(new Set([...list.matchAll(/'([a-z]+)'/g)].map((m) => m[1])), keys);
  assert.match(sql, /jsonb_array_length\(payload->'rows'\) <= 1000/);
  assert.match(sql, /octet_length\(payload::text\) <= 4194304/);
  assert.match(
    sql,
    /validate constraint thermoforge_lab_projects_r7_check;[\s\S]*drop constraint thermoforge_lab_projects_r6_check;/,
  );
  assert.doesNotMatch(sql, /drop policy|disable row level security|grant\s/i);
});
const examples = {
  values: [
    [2, 2, 1],
    [1, 1, 0],
  ],
  civic: [
    [3, 3, 2],
    [1, 1, 0],
  ],
  ethics: [
    [2, 1, 1],
    [1, 1, 0],
  ],
  stewardship: [
    [4, 2, 1],
    [3, 2, 1],
  ],
  outreach: [
    [2, 1, 1],
    [1, 2, 1],
  ],
  activity: [
    [95, 3, 4],
    [70, 3, 3],
  ],
};
const assets = new Set();
for (const k of Object.keys(commonCatalog)) {
  test(
    k +
      " · samples, assets, round trip, review states, chart, comparison, CSV and missing values",
    () => {
      const img = read("assets/visuals/lab/" + k + ".webp");
      assert.equal(img.toString("ascii", 8, 12), "WEBP");
      assert.ok(img.includes(Buffer.from("ALPH")));
      assert.ok(!assets.has(img.toString("base64")));
      assets.add(img.toString("base64"));
      assert.equal(comparisonIssue(make(k), make(k, true)), "");
      for (const ref of [false, true]) {
        const p = make(k, ref),
          before = JSON.stringify(p),
          m = moduleFor(p),
          d = calc(p);
        assert.equal(JSON.stringify(p), before);
        assert.equal(p.modelVersion, 1);
        assert.ok(paramsOk(p));
        assert.deepEqual(d.vals, examples[k][+ref]);
        assert.equal(d.traces.length, 3);
        assert.equal(d.pending.length, p.rows.length);
        assert.equal(d.pending.some(Boolean), !!d.notice);
        assert.ok(d.pts.length && d.pts.flat().every(Number.isFinite));
        assert.ok(d.rows.every((row) => row.length === d.head.length));
        assert.deepEqual(calc(JSON.parse(before)).rows, d.rows);
        const csv = labCSV([m.cols, ...p.rows]);
        assert.deepEqual(run(k, splitCSV(csv).slice(1)).rows, d.rows);
        invalid(k, []);
        invalid(k, [[]]);
        invalid(k, Array(1001).fill(p.rows[0]));
        for (let j = 0; j < m.cols.length; j++) {
          const rows = structuredClone(p.rows);
          rows[0][j] = " ";
          invalid(k, rows);
          rows[0][j] = "x".repeat(241);
          invalid(k, rows);
          if (!m.optional.includes(j)) {
            rows[0][j] = "-";
            invalid(k, rows);
          }
        }
      }
    },
  );
}
test("Pancasila maps principles one through five and only counts distinct numbers", () => {
  const row = (n) => [n, "Fakta", "Alasan", "-", "-"];
  const d = run("values", [1, 2, 3, 4, 5, 1].map(row));
  assert.deepEqual(d.vals, [6, 5, 6]);
  assert.deepEqual(
    d.rows.slice(0, 5).map((v) => v.at(-1)),
    principles,
  );
  for (const x of [0, 1.1, 6, -1]) invalid("values", [row(x)]);
});
test("Forum counts normalized roles and distinguishes a reply from consensus", () => {
  const r = make("civic").rows;
  r[1][0] = " WARGA ";
  const d = run("civic", r);
  assert.deepEqual(d.vals, [2, 3, 2]);
  assert.deepEqual(d.pending, [false, true, true]);
});
test("Ethics checks for references separately from reflection and does not grade text", () => {
  const r = make("ethics").rows;
  r[1][4] = "Perlu ditinjau.";
  const d = run("ethics", r);
  assert.deepEqual(d.vals, [2, 1, 0]);
  assert.deepEqual(d.pending, [false, true]);
  r[1][3] = "Bacaan A";
  const a = run("ethics", r);
  r[1][1] = "<i>Prinsip lain</i>";
  const b = run("ethics", r);
  assert.deepEqual(a.vals, b.vals);
  assert.ok(!b.method.includes("<i>"));
  assert.ok(!b.traces.join(" ").includes("<i>"));
  assert.equal(b.rows[1][1], r[1][1]);
});
test("Civil service orders by deadline while keeping source row indices and inclusive spans", () => {
  const task = (a, b) => [a, b, "Periksa daftar", "Tim A", "-"];
  const d = run("stewardship", [task(3, 5), task(1, 1), task(2, 5)]);
  assert.deepEqual(d.order, [1, 2, 0]);
  assert.deepEqual(d.vals, [5, 1, 3]);
  assert.deepEqual(d.pts, [
    [1, 3],
    [2, 1],
    [3, 4],
  ]);
  for (const row of [task(3, 2), task(0, 1), task(1, 53), task(1.5, 2)])
    invalid("stewardship", [row]);
});
test("KKN tracks evidence and targets independently and never adds incompatible quantities", () => {
  const d = calc(make("outreach"));
  assert.deepEqual(d.pts, [
    [1, 75],
    [2, 120],
    [3, 100],
  ]);
  assert.deepEqual(d.pending, [true, false, true]);
  assert.deepEqual(
    d.rows.map((v) => v[6]),
    [1, 0, 0],
  );
  const r = ["Sesi A", "sesi", 4, 0, "-"];
  assert.deepEqual(run("outreach", [r]).vals, [0, 1, 1]);
  invalid("outreach", [r, [" sesi   a ", "hari", 2, 1, "-"]]);
  invalid("outreach", [["A", "kg", 0, 5, "-"]]);
  invalid("outreach", [["A", "kg", 1, -1, "-"]]);
});
test("Weekly totals combine multiple sessions in one day without zero-filling unobserved dates", () => {
  const session = (day, t) => [day, "Jalan", t, "-"];
  const d = run("activity", [session(7, 15), session(1, 15), session(7, 10)]);
  assert.deepEqual(d.vals, [40, 2, 3]);
  assert.deepEqual(d.pts, [
    [1, 15],
    [7, 25],
  ]);
  assert.deepEqual(d.order, [1, 0, 2]);
  assert.deepEqual(d.additional.rows[1], [2, "Belum dicatat"]);
  for (const v of [session(0, 1), session(8, 30), session(1, 0), session(1, 1.5)])
    invalid("activity", [v]);
  invalid("activity", [session(2, 800), session(2, 700)]);
});
test("CSV keeps a missing entry exactly while neutralizing formula-like text", () => {
  const cells = ["-", "-1+2", " =1+2", "+A1", "@SUM(A1)", 'a;"b"', -1.25];
  assert.deepEqual(splitCSV(labCSV([cells])), [
    ["-", "'-1+2", "' =1+2", "'+A1", "'@SUM(A1)", 'a;"b"', "-1,25"],
  ]);
});
