import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { make, calc, instruments, check, paramsOk } from "../app/studios/lab/analysis.mjs";
import { comparisonIssue } from "../app/studios/lab/experiments.mjs";
import { supportCatalog } from "../app/studios/lab/support.mjs";
import { evidenceCatalog } from "../app/studios/lab/evidence.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";

const read = (name) => readFileSync(new URL("../" + name, import.meta.url));
const catalog = JSON.parse(read("app/studios/lab/courses.json"));
const near = (x, y, tol = 1e-9) =>
  assert.ok(Number.isFinite(x) && Math.abs(x - y) < tol, `${x} vs ${y}`);
const project = (k, rows, o = {}) => ({ ...make(k), rows, ...o });
const result = (...args) => calc(project(...args));
function invalid(k, rows, options) {
  const p = project(k, rows, options);
  assert.equal(check(p).ok, false, k);
  assert.throws(() => calc(p), RangeError);
}
const samples = {
  water: [
    [30, 1000, 700],
    [40, 1000, 600],
  ],
  pitting: [
    [4, 60, 15],
    [3, 45, 15],
  ],
  fractions: [
    [60, 98.8, 3],
    [56, 100, 0],
  ],
  selectivity: [
    [70, 84, 14],
    [60, 78, 18],
  ],
  sharing: [
    [60, 600, 400],
    [300 / 7, 3000 / 7, 4000 / 7],
  ],
  diversity: [
    [Math.log(4), 4, 1],
    [0.940447988655, 4, 0.678389824724],
  ],
  wear: [
    [0.5, 0.0001, 2.25],
    [1, 0.0002, 4.5],
  ],
  marine: [
    [8.9, 0.9, 1100 / 12],
    [9, 0.6, 1100 / 12],
  ],
};
test("R5 makes all eight previous research course entries searchable without changing other phases", () => {
  const hits = findCourses(catalog);
  const count = (stage) => hits.filter((x) => catalog.topics[x.topic][0] === stage).length;
  assert.deepEqual(
    ["R1", "R2", "R3", "R4", "R5", "R6", "Riset", "Pendukung", "Di luar cakupan"].map(count),
    [15, 50, 79, 19, 8, 32, 0, 0, 14],
  );
  for (const [code, modules] of Object.entries({
    MG4025: ["water"],
    MG4037: ["pitting"],
    1160513: ["fractions"],
    1160523: ["selectivity"],
    1160863: ["sharing", "wear"],
    TL234312: ["diversity"],
    TL234419: ["sharing", "wear"],
    TL234854: ["marine"],
  })) {
    const result = findCourses(catalog, code);
    assert.equal(result.length, 1);
    assert.equal(catalog.topics[result[0].topic][0], "R5");
    assert.deepEqual(result[0].tools, modules);
  }
  for (const [term, k] of Object.entries({
    "beban air": "water",
    sumuran: "pitting",
    "distribusi unsur": "fractions",
    bioflotasi: "selectivity",
    wear: "wear",
    "pelat kapal": "marine",
    Shannon: "diversity",
    "pembagian beban": "sharing",
  }))
    assert.equal(findCourses(catalog, term)[0].tools[0], k, term);
  assert.equal(findCourses(catalog, "keausan", "ITS")[0].code, "TL234419");
  assert.equal(findCourses(catalog, "1160732", "UPN").length, 2);
});
test("R5 database constraint preserves existing kinds and size caps", () => {
  const migration = read("supabase/migrations/20261220101041_lab_r5_evidence.sql").toString();
  const throughR5 = Object.keys(instruments).filter(k => !supportCatalog[k]);
  const kinds = new Set(throughR5.map((k) => make(k).k));
  assert.equal(throughR5.length, 54);
  assert.equal(kinds.size, 53);
  const allowed = migration.match(/payload->>'k' in \(([\s\S]+?)\)/)[1];
  assert.deepEqual(new Set(Array.from(allowed.matchAll(/'([a-z]+)'/g), (m) => m[1])), kinds);
  assert.match(migration, /jsonb_array_length\(payload->'rows'\) <= 1000/);
  assert.match(migration, /octet_length\(payload::text\) <= 4194304/);
  assert.match(
    migration,
    /validate constraint thermoforge_lab_projects_r5_check;[\s\S]*drop constraint thermoforge_lab_projects_r4_check;/,
  );
  assert.doesNotMatch(migration, /drop policy|disable row level security|grant\s/i);
});
for (const [k, results] of Object.entries(samples)) {
  test(k + " · both reference projects, import, provenance, plot and save/read", () => {
    const m = evidenceCatalog[k];
    const art = read("assets/visuals/lab/" + k + ".webp");
    assert.equal(art.toString("ascii", 8, 12), "WEBP");
    assert.ok(art.includes(Buffer.from("ALPH")));
    assert.equal(comparisonIssue(make(k), make(k, true)), "");
    for (const [i, values] of results.entries()) {
      const p = make(k, !!i),
        json = JSON.stringify(p),
        d = calc(p);
      assert.equal(p.modelVersion, 1);
      assert.equal(JSON.stringify(p), json);
      assert.equal(d.vals.length, 3);
      values.forEach((v, j) => near(d.vals[j], v));
      assert.equal(d.traces.length, 3);
      assert.equal(d.pts.length, p.rows.length);
      assert.ok(d.pts.flat().every(Number.isFinite));
      assert.ok(d.rows.every((row) => row.length === d.head.length));
      assert.deepEqual(calc(JSON.parse(json)).rows, d.rows);
      for (const sep of [";", "\t"]) {
        const csv = [
          m.cols.join(sep),
          ...p.rows.map((row) => row.join(sep).replaceAll(".", ",")),
        ].join("\n");
        assert.deepEqual(calc({ ...p, rows: splitCSV(csv).slice(1) }).vals, d.vals);
      }
      for (const [key, , , lock] of m.fields) {
        const copy = structuredClone(p);
        copy.context[key] = " ";
        assert.ok(!paramsOk(copy));
        if (lock) assert.ok(comparisonIssue(p, copy));
      }
      for (const j of m.lockParams || []) {
        const altered = structuredClone(p);
        altered.params[j] += 1;
        assert.ok(comparisonIssue(p, altered));
      }
      for (let j = 0; j < m.cols.length; j++) {
        const rows = structuredClone(p.rows);
        for (const bad of ["", -1, NaN, Infinity]) {
          rows[0][j] = bad;
          invalid(k, rows);
        }
      }
    }
  });
}
test("A diluted concentration alone cannot demonstrate net removal", () => {
  const d = result("water", [[1, 10, 2, 5]]);
  assert.deepEqual(d.vals, [0, 10, 10]);
  assert.match(d.notice, /tanpa penurunan/);
  assert.equal(result("water", [[2, 5, 4, 5]]).vals[0], -100);
  assert.equal(
    result("water", [
      [1, 0, 1, 1],
      [1, 1, 2, 0],
    ]).rows[0][7],
    null,
  );
  invalid("water", [[1, 0, 1, 0]]);
  invalid("water", [[0, 10, 1, 1]]);
});
test("The deepest pit and highest factor can refer to different coupons", () => {
  const d = result("pitting", [
    [78, 10, 50],
    [156, 10, 60],
  ]);
  assert.deepEqual(d.vals, [5, 60, 10]);
  assert.match(d.traces[0], /Kupon 1/);
  assert.match(d.traces[1], /kupon 2/);
  invalid("pitting", [[0, 10, 5]]);
  invalid("pitting", [[78, 10, 9]]);
});
test("Compensating mass gaps are retained at each row", () => {
  const d = result("fractions", [
    [100, 60, 30, 0],
    [100, 60, 50, 0],
  ]);
  assert.deepEqual(d.vals, [60, 100, 0]);
  assert.deepEqual(
    d.rows.map((r) => r[6]),
    [10, -10],
  );
  assert.match(d.notice, /2 baris/);
  invalid("fractions", [[0, 0, 0, 0]]);
});
test("Two-component recovery checks the mass of each constituent", () => {
  invalid("selectivity", [[25, 90]]);
  invalid("selectivity", [[90, 0]]);
  invalid("selectivity", [[1, 10]], { params: [100, 100] });
  const d = result("selectivity", [[10, 0]]);
  assert.deepEqual(d.vals, [-12.5, 0, 12.5]);
  assert.ok(d.notice);
  assert.deepEqual(result("selectivity", [[20, 100]]).vals, [100, 100, 0]);
});
test("Equal EA gives equal axial load and forces close per row", () => {
  const d = result("sharing", [
    [100, 20],
    [10, 200],
    [200, 10],
  ]);
  for (const row of d.rows) {
    near(row[3] + row[4], 1000);
    near(row[2], 50);
    near(row[5], 0.00025);
  }
  invalid("sharing", [[0, 20]]);
});
test("NIST Dataplot Shannon reference and degenerate inventory", () => {
  const d = result("diversity", [
    [1, 25],
    [2, 15],
    [3, 40],
    [4, 20],
  ]);
  near(d.vals[0], 1.319545, 0.0000005);
  near(d.vals[2], 0.9518508, 0.00000005);
  const one = result("diversity", [
    [1, 0],
    [2, 6],
  ]);
  assert.deepEqual(one.vals, [0, 1, null]);
  assert.ok(one.notice);
  invalid("diversity", [
    [1, 2],
    [1, 3],
  ]);
  invalid("diversity", [[1, 1.5]]);
  invalid("diversity", [[1, 0]]);
});
test("Wear uses cumulative distance with no zero-distance wear coefficient", () => {
  const d = result("wear", [
    [0, 100],
    [100, 95.5],
    [200, 96],
  ]);
  assert.equal(d.rows[0][4], null);
  near(d.rows[1][3], 1);
  near(d.rows[1][4], 0.001);
  assert.ok(d.notice);
  invalid("wear", [
    [0, 2],
    [0, 1],
  ]);
  invalid("wear", [
    [0, 100],
    [110, 101],
  ]);
  const q = make("wear", true);
  q.rows.at(-1)[0] = 501;
  assert.ok(comparisonIssue(make("wear"), q));
});
test("Thickness map preserves holes, original order, uncertainty bounds and signed readings", () => {
  const d = calc(make("marine"));
  assert.equal(d.pts.length, 11);
  assert.ok(!d.pts.some(([n]) => n === 11));
  assert.equal(d.rows[0][7], "Dalam batas galat");
  const boundary = result("marine", [[1, 1, 10.3, 10.2]]);
  assert.equal(boundary.rows[0][7], "Dalam batas galat");
  assert.match(d.notice, /1 titik/);
  assert.match(d.traces[0], /baris 3, kolom 2/i);
  assert.match(d.traces[1], /baris 2, kolom 2/i);
  const q = make("marine", true);
  q.rows.reverse();
  assert.equal(comparisonIssue(make("marine"), q), "");
  q.rows.pop();
  assert.match(comparisonIssue(make("marine"), q), /lokasi/);
  const larger = result("marine", [[1, 1, 10, 11]], { params: [1, 1, 6, 0] });
  assert.deepEqual(larger.vals, [11, 0, 100]);
  assert.equal(larger.rows[0][6], -2);
  assert.ok(larger.notice);
  invalid("marine", [
    [1, 1, 10, 9],
    [1, 1, 10, 8],
  ]);
  invalid("marine", [[4, 1, 10, 9]]);
  invalid("marine", [[1, 1, 10, 0]]);
  invalid("marine", [[1, 1, 10, 9]], { params: [1.5, 1, 6, 0] });
});
