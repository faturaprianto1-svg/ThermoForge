import test from "node:test";
import assert from "node:assert/strict";
import { make, mods, check, calc, num, paramsOk } from "../app/studios/lab/analysis.mjs";
import { splitCSV } from "../app/studios/lab/imports.mjs";

function near(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 1e-8, `${actual} != ${expected}`);
}

test("sieving uses log interpolation on recovered mass, including the pan", () => {
  const sample = make("sieve");
  const result = calc(sample);
  near(result.vals[2], 500 * 2 ** 0.75);
  assert.equal(result.rows.at(-1)[3], "Tidak berlaku");
  assert.deepEqual(result.pts, [
    [63, 4],
    [125, 12],
    [250, 35],
    [500, 65],
    [1000, 85],
    [2000, 95],
  ]);
  sample.rows[1][1] = "40";
  assert.equal(check(sample).diff, -10);
  assert.equal(check(sample).warn, true);
  near(calc(sample).rows[0][3], (100 * 465) / 490);
  assert.equal(sample.rows[1][1], "40");
});

test("percentiles distinguish exact hits, plateaus and unmeasured sizes", () => {
  const sample = make("sieve");
  sample.rows = [
    [500, 100],
    [250, 250],
    ["Pan", 150],
  ];
  assert.deepEqual(calc(sample).vals, [null, 250 * 2 ** 0.4, 500]);
  sample.rows.splice(1, 0, [400, 0]);
  assert.equal(calc(sample).vals[2], null);
  sample.rows[1][0] = 500;
  assert.equal(check(sample).ok, false);
  sample.rows = [
    [250, 0],
    ["Pan", 0],
  ];
  assert.throws(() => calc(sample), RangeError);
});

test("two-product balance conserves the metal in concentrate and tailings", () => {
  const sample = make("grade");
  const { rows, vals } = calc(sample);
  near(rows[0][3], rows[1][3] + rows[2][3]);
  near(vals[0], 81.6);
  near(vals[1], 12);
  sample.rows[1][2] = 80;
  assert.equal(check(sample).ok, false);
});

test("corrosion uses mg, square cm, hours and density in g/cm³", () => {
  const sample = make("corrosion");
  near(calc(sample).vals[0], (87.6 * 93) / (20 * 7.85 * 120));
  sample.rows[1][1] = 1;
  assert.equal(check(sample).ok, false);
  sample.params[0] = "0";
  assert.equal(Boolean(paramsOk(sample)), false);
});

test("engineering stress and strain refer to original dimensions", () => {
  const sample = make("tensile");
  assert.deepEqual(calc(sample).vals, [570, 22.8, 14]);
  sample.rows[1][0] = 0;
  assert.equal(check(sample).ok, false);
});

test("each module rejects negative and missing measurements, accepts reference samples", () => {
  for (const k of Object.keys(mods)) {
    const sample = make(k, true);
    assert.ok(calc(sample).vals.every(Number.isFinite));
    for (const bad of [-1, "", "NaN", "Infinity", "0x10"]) {
      sample.rows[0][1] = bad;
      assert.equal(check(sample).ok, false, k);
    }
  }
});

test("CSV and pasted tables accept decimal commas but catch shifted columns", () => {
  assert.equal(num("7,85"), 7.85);
  assert.deepEqual(splitCSV('a;b\n"1,5";2'), [
    ["a", "b"],
    ["1,5", "2"],
  ]);
  assert.deepEqual(splitCSV("x\ty\n2\t3"), [
    ["x", "y"],
    ["2", "3"],
  ]);
  assert.throws(() => splitCSV("x,y\n3,5,1"));
  assert.throws(() => splitCSV('x;y\n"1;3'));
});
