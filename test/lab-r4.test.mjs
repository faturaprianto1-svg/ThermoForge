import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { check, calc, instruments, make, paramsOk } from "../app/studios/lab/analysis.mjs";
import { supportCatalog } from "../app/studios/lab/support.mjs";
import { evidenceCatalog } from "../app/studios/lab/evidence.mjs";
import { specialtyCatalog } from "../app/studios/lab/specialties.mjs";
import { comparisonIssue } from "../app/studios/lab/experiments.mjs";
import { findCourses } from "../app/studios/lab/directory.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";
const read = (name) => readFileSync(new URL("../" + name, import.meta.url));
const entries = JSON.parse(read("app/studios/lab/courses.json"));
const close = (a, b) =>
  assert.ok(Number.isFinite(a) && Math.abs(a - b) < 1e-8, `${a} vs ${b}`);
const observed = (k, rows, patch = {}) => ({ ...make(k), rows, ...patch });
const reject = (k, rows, patch) => {
  const p = observed(k, rows, patch);
  assert.equal(check(p).ok, false, k);
  assert.throws(() => calc(p), RangeError);
};

// Independent worked values for sample A and its comparison B.
const cases = {
  alloy: [
    [2, 50, 460],
    [1, 25, 430],
  ],
  critical: [
    [70, 1.4, 7],
    [65, 1.3, 6.5],
  ],
  powder: [
    [95.3813424327, 4.6186575673, 22.1312],
    [86.6275629406, 13.3724370594, 14.2625],
  ],
  scale: [
    [1.8, 2, 1],
    [2, 2, 0],
  ],
  battery: [
    [162, 98.1818181818, 90],
    [171, 98.8439306358, 95],
  ],
  engine: [
    [40, 40, 50],
    [32, 32, 50],
  ],
  resistivity: [
    [16.8, 59.5238095238, 0],
    [18.2, 54.9450549451, 0.4],
  ],
  magnetic: [
    [129.313391262, 400, 65],
    [107.429586587, 400, 54],
  ],
  composite: [
    [75, 173.25, 11.5481171548],
    [60, 139.2, 7.3560767591],
  ],
  ceramic: [
    [20, 10.0160064026, 2],
    [16, 8.0154728558, 2],
  ],
  creep: [
    [1.5, 1, 666.6666666667],
    [1, 0.5, 1000],
  ],
  xbar: [
    [1, 19.85, 20.15],
    [0, 19.85, 20.15],
  ],
};
test("R4 keeps the 217 original identities, separates two energy tasks and scopes special topics", () => {
  const all = findCourses(entries);
  const active = all.filter((x) => entries.topics[x.topic][0] === "R4");
  assert.equal(active.length, 19);
  assert.equal(all.filter((x) => entries.topics[x.topic][0] === "R5").length, 8);
  assert.equal(Object.keys(instruments).filter(k => !evidenceCatalog[k] && !supportCatalog[k]).length, 46);
  assert.deepEqual(new Set(active.flatMap((x) => x.tools)), new Set(Object.keys(cases)));
  for (const [q, tool] of Object.entries({
    MG5048: "battery",
    TL234208: "engine",
    MG4033: "powder",
    MG4038: "alloy",
    MG4022: "critical",
    TL234541: "scale",
    TL234858: "xbar",
    TL234545: "creep",
    toroid: "magnetic",
    konduktivitas: "resistivity",
    voigt: "composite",
    archimedes: "ceramic",
    coulombic: "battery",
  }))
    assert.ok(findCourses(entries, q)[0].tools.includes(tool), q);
  assert.ok(active.every((x) => x.tools.length > 0));
});
test("R4 extends the project allowlist and retains row, size and ownership checks", () => {
  const sql = read("supabase/migrations/20261220094750_lab_r4_specialties.sql").toString();
  const types = new Set(Object.keys(instruments).filter(k => !evidenceCatalog[k] && !supportCatalog[k]).map((k) => make(k).k));
  assert.equal(types.size, 45);
  for (const kind of types) assert.ok(sql.includes("'" + kind + "'"), kind);
  assert.match(sql, /jsonb_array_length\(payload->'rows'\) <= 1000/);
  assert.match(sql, /octet_length\(payload::text\) <= 4194304/);
  assert.match(
    sql,
    /validate constraint thermoforge_lab_projects_r4_check;[\s\S]*drop constraint thermoforge_lab_projects_r3_check;/,
  );
  assert.doesNotMatch(sql, /disable row level security|drop policy|grant\s/i);
});
for (const [k, expected] of Object.entries(cases)) {
  test(k + " · reference calculations, units, source, chart and round trip", () => {
    const m = specialtyCatalog[k];
    const artwork = read("assets/visuals/lab/" + k + ".webp");
    assert.equal(artwork.toString("ascii", 8, 12), "WEBP");
    assert.ok(artwork.includes(Buffer.from("ALPH")));
    assert.equal(comparisonIssue(make(k), make(k, true)), "");
    for (const [i, values] of expected.entries()) {
      const p = make(k, !!i);
      const before = JSON.stringify(p),
        d = calc(p);
      assert.equal(d.vals.length, 3);
      values.forEach((v, j) => close(d.vals[j], v));
      assert.equal(d.head.length, d.rows[0].length);
      assert.equal(d.pts.length, p.rows.length);
      assert.equal(d.traces.length, 3);
      assert.ok(d.pts.flat().every(Number.isFinite));
      assert.equal(JSON.stringify(p), before);
      assert.deepEqual(calc(JSON.parse(before)).rows, d.rows);
      const csv = [
        m.cols.join(";"),
        ...p.rows.map((row) => row.join(";").replaceAll(".", ",")),
      ].join("\n");
      assert.deepEqual(calc({ ...p, rows: splitCSV(csv).slice(1) }).vals, d.vals);
      for (const [key, , , lock] of m.fields) {
        const copy = structuredClone(p);
        copy.context[key] = "";
        assert.ok(!paramsOk(copy));
        if (lock) assert.ok(comparisonIssue(p, copy));
      }
      for (const j of m.lockParams || []) {
        const changed = structuredClone(p);
        changed.params[j] += 1;
        assert.ok(comparisonIssue(p, changed));
      }
      for (let j = 0; j < m.cols.length; j++) {
        const rows = structuredClone(p.rows);
        rows[0][j] = "";
        reject(k, rows);
        rows[0][j] = -0.01;
        reject(k, rows);
      }
    }
  });
}
test("Alloy screen uses inclusive limits and withholds maximum when all fail", () => {
  assert.deepEqual(calc(observed("alloy", [[0.2, 12, 400, 15]])).vals, [1, 100, 400]);
  const failed = calc(
    observed("alloy", [
      [0.21, 12, 510, 15],
      [0.1, 10, 480, 20],
    ]),
  );
  assert.deepEqual(failed.vals, [0, 0, null]);
  assert.match(failed.rows[0][4], /C/);
  assert.match(failed.notice, /Tidak ada/);
  reject("alloy", [[30, 70, 500, 12]]);
});
test("Critical element explicitly carries the previous product and reports unclosed stages", () => {
  const d = calc(make("critical"));
  assert.deepEqual(
    d.rows.map((row) => row.slice(5, 7)),
    [
      [0, 0],
      [0, 0],
    ],
  );
  close(d.rows[1][7], 87.5);
  const open = calc(observed("critical", [[40, 4, 58, 1]]));
  close(open.rows[0][5], 2);
  close(open.rows[0][6], -0.18);
  assert.ok(open.notice);
  const none = calc(
    observed("critical", [
      [50, 0, 50, 4],
      [20, 0, 30, 0],
    ]),
  );
  assert.equal(none.rows[1][7], null);
  reject("critical", [
    [40, 4, 60, 0],
    [20, 9, 20, 0],
  ]);
  reject("critical", [[30, 101, 70, 0]]);
});
test("Sintering uses the bore, permits expansion and rejects impossible density", () => {
  const d = calc(
    observed("powder", [
      [Math.PI, 10, 0, 10],
      [Math.PI, 20, 0, 10],
    ]),
  );
  close(d.rows[0][6], 50);
  close(d.vals[2], -300);
  assert.match(d.notice, /Volume/);
  reject("powder", [
    [1, 10, 10, 10],
    [1, 10, 0, 10],
  ]);
  reject("powder", [
    [10, 10, 0, 10],
    [10, 10, 0, 10],
  ]);
});
test("Oxidation preserves signed changes without inferring cause", () => {
  const d = calc(
    observed("scale", [
      [0, 12],
      [1, 11.95],
    ]),
  );
  close(d.vals[0], -5);
  assert.match(d.notice, /pengelupasan/);
  reject("scale", [
    [1, 2],
    [2, 3],
  ]);
  reject("scale", [
    [0, 1],
    [0, 2],
  ]);
});
test("Aging, coulombic efficiency and capacity can diverge", () => {
  const d = calc(
    observed("battery", [
      [1, 2, 1.5],
      [3, 1, 1.2],
    ]),
  );
  assert.deepEqual(d.vals, [120, 120, 80]);
  assert.match(d.notice, /100%/);
  reject("battery", [
    [1, 2, 0],
    [2, 2, 1],
  ]);
  reject("battery", [
    [1, 1, 1],
    [1.5, 1, 1],
  ]);
  const q = make("battery", true);
  q.rows.at(-1)[0] = 60;
  assert.ok(comparisonIssue(make("battery"), q));
});
test("Reject impossible engines, accept the reversible bound", () => {
  reject("engine", [[10, 4]]);
  reject("engine", [[10, 6]], { params: [300, 300] });
  assert.deepEqual(calc(observed("engine", [[10, 5]])).vals, [50, 5, 50]);
});
test("Conductor geometry, toroid permeability and matched fields", () => {
  reject("resistivity", [[0, 0.5]]);
  close(calc(observed("resistivity", [[1, 1]], { params: [10, 2] })).vals[0], 200);
  reject("magnetic", [
    [0, 0],
    [1, 1],
  ]);
  reject(
    "magnetic",
    [
      [1, 2],
      [2, 3],
    ],
    { params: [1.5, 100] },
  );
  const b = make("magnetic", true);
  b.params[1] = 200;
  assert.ok(comparisonIssue(make("magnetic"), b));
});
test("Constituent and zero-open-pore limits are finite", () => {
  for (const [f, m, g] of [
    [0, 10, 3],
    [10, 0, 230],
  ]) {
    const [, v, l] = calc(observed("composite", [[f, m]])).vals;
    close(v, g);
    close(l, g);
  }
  reject("composite", [[0, 0]]);
  reject("ceramic", [[50, 49, 10]]);
  assert.deepEqual(calc(observed("ceramic", [[80, 80, 40]])).vals, [0, 0, 2]);
});
test("Polymer strain is measured from unloaded length with an instantaneous baseline", () => {
  reject("creep", [
    [0, 50],
    [2, 52],
  ]);
  const d = calc(
    observed("creep", [
      [0, 51],
      [2, 50.5],
    ]),
  );
  close(d.vals[1], -1);
  assert.ok(d.notice);
});
test("X-bar uses sigma of individual readings and strictly outside limits", () => {
  const d = calc(
    observed("xbar", [
      [19.85, 19.85, 19.85, 19.85],
      [20.15, 20.15, 20.15, 20.15],
    ]),
  );
  assert.equal(d.vals[0], 0);
  assert.ok(!d.notice);
  assert.equal(calc(make("xbar")).rows[2].at(-1), "Selidiki");
  reject("xbar", [
    [20, 20, 20],
    [20, 20, 20],
  ]);
});
