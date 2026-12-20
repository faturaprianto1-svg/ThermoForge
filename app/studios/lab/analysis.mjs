import {
  experiments,
  experimentParams,
  measureExperiment,
  tensileProperties,
} from "./experiments.mjs";
// Calculations use the original readings, never rounded display values.
const dateStr = () => {
  const x = new Date();
  return [
    x.getFullYear(),
    String(x.getMonth() + 1).padStart(2, "0"),
    String(x.getDate()).padStart(2, "0"),
  ].join("-");
};
const fmt = (v, d = 2) =>
  !Number.isFinite(v)
    ? "Tidak tersedia"
    : v !== 0 && Math.abs(v) < 10 ** -d
      ? v.toExponential(2).replace(".", ",")
      : v.toLocaleString("id-ID", { maximumFractionDigits: d });
function num(x) {
  const raw = String(x ?? "")
    .trim()
    .replace(",", ".");
  return /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(raw) ? Number(raw) : NaN;
}
const clone = (value) => structuredClone(value);
const mods = {
  sieve: {
    name: "Pengayakan",
    title: "Analisis pengayakan",
    cat: "Pengolahan mineral",
    desc: "Distribusi ukuran partikel, fraksi tertahan dan D10, D50, D80.",
    course: "Pengolahan Mineral",
    cols: ["Bukaan (µm)", "Massa tertahan (g)"],
    units: [
      ["µm", "mm"],
      ["g", "kg", "mg"],
    ],
    params: [["Massa awal (g)", 500]],
    base: "Bijih tembaga · 5 menit",
    other: "Bijih tembaga · 10 menit",
    rows: [
      [2000, 25],
      [1000, 50],
      [500, 100],
      [250, 150],
      [125, 115],
      [63, 40],
      ["Pan", 20],
    ],
    ref: [
      [2000, 10],
      [1000, 30],
      [500, 86],
      [250, 132],
      [125, 137],
      [63, 69],
      ["Pan", 36],
    ],
    metrics: [
      ["D10", "µm"],
      ["D50", "µm"],
      ["D80", "µm"],
    ],
    axis: ["Bukaan ayakan (µm)", "Lolos kumulatif (%)"],
    tip: "Susun bukaan dari terbesar ke terkecil. Gunakan Pan di baris terakhir untuk material yang lolos ayakan terbawah.",
    ask: "Bagaimana waktu penggerusan memengaruhi ukuran partikel?",
  },
  grade: {
    name: "Neraca tembaga",
    title: "Neraca tembaga",
    cat: "Pengolahan mineral",
    desc: "Hitung recovery, yield dan kadar logam pada tailing.",
    course: "Pengolahan Mineral",
    cols: ["Produk", "Massa kering (kg)", "Kadar Cu (%)"],
    units: [[], ["kg", "g", "t"], ["%", "g/t"]],
    params: [],
    base: "Flotasi tembaga · A",
    other: "Flotasi tembaga · B",
    rows: [
      ["Umpan", 100, 2.5],
      ["Konsentrat", 12, 17],
    ],
    ref: [
      ["Umpan", 100, 2.5],
      ["Konsentrat", 10, 19],
    ],
    metrics: [
      ["Recovery", "%"],
      ["Yield", "%"],
      ["Kadar tailing", "%"],
    ],
    axis: ["Aliran", "Massa logam (kg)"],
    tip: "Masukkan massa kering dan kadar unsur yang sama untuk dua aliran. Tailing dihitung dari selisih neraca.",
    ask: "Apa pengaruh perubahan kadar konsentrat terhadap recovery ketika massa umpan tetap?",
  },
  corrosion: {
    name: "Laju korosi",
    title: "Laju korosi",
    cat: "Korosi",
    desc: "Hitung laju kehilangan massa dan bandingkan kupon pada kondisi yang sepadan.",
    course: "Korosi dan Proteksi",
    cols: ["Waktu (jam)", "Kehilangan massa (mg)"],
    units: [
      ["jam", "menit"],
      ["mg", "g"],
    ],
    params: [
      ["Luas terpapar (cm²)", 20],
      ["Densitas (g/cm³)", 7.85],
    ],
    base: "Baja karbon · NaCl 3,5%",
    other: "Baja karbon · inhibitor",
    rows: [
      [24, 12],
      [48, 28],
      [72, 48],
      [96, 68],
      [120, 93],
    ],
    ref: [
      [24, 7],
      [48, 13],
      [72, 19],
      [96, 26],
      [120, 34],
    ],
    metrics: [
      ["Laju akhir", "mm/tahun"],
      ["Massa hilang", "mg"],
      ["Durasi", "jam"],
    ],
    axis: ["Waktu (jam)", "Laju korosi (mm/tahun)"],
    tip: "Gunakan kehilangan massa kumulatif setelah pembersihan. Masukkan waktu paparan positif dari yang paling singkat.",
    ask: "Apakah perubahan laju rata-rata dapat dijelaskan oleh kondisi permukaan spesimen?",
  },
  tensile: {
    name: "Uji tarik",
    title: "Uji tarik",
    cat: "Mekanika material",
    desc: "Kurva tegangan–regangan teknik, UTS, modulus Young dan tegangan luluh offset 0,2%.",
    course: "Metalurgi Mekanik",
    cols: ["Pertambahan panjang (mm)", "Beban (kN)"],
    units: [
      ["mm", "µm"],
      ["kN", "N"],
    ],
    params: [
      ["Panjang ukur awal (mm)", 50],
      ["Luas awal (mm²)", 40],
    ],
    base: "Baja AISI 1045 · A",
    other: "Baja AISI 1045 · B",
    rows: [
      [0, 0],
      [0.04, 6.4],
      [0.08, 12.8],
      [0.12, 15.2],
      [0.55, 15.5],
      [1.5, 17.4],
      [3, 19.5],
      [5, 21.4],
      [7, 22.8],
      [8, 22.6],
      [9, 21.9],
      [10, 20.5],
      [11, 18.2],
    ],
    ref: [
      [0, 0],
      [0.04, 6],
      [0.08, 12],
      [0.12, 13],
      [0.55, 13.3],
      [1.5, 15],
      [3, 17],
      [5, 19.4],
      [7, 21.1],
      [8, 21.6],
      [9, 21],
      [10, 19.5],
      [11, 17.5],
    ],
    metrics: [
      ["UTS", "MPa"],
      ["Beban puncak", "kN"],
      ["Regangan saat UTS", "%"],
    ],
    axis: ["Regangan teknik (%)", "Tegangan teknik (MPa)"],
    tip: "Gunakan pertambahan panjang pada panjang ukur awal. Urutkan data sesuai pembebanan sampai beban turun setelah puncak.",
    ask: "Di titik mana beban maksimum tercapai dan bagaimana kurva berubah setelahnya?",
  },
};

// Gold uses the same storage kind and mass-percent solver as copper. Convert
// at the input and presentation boundaries only. Old projects have no assay.
const goldModule = {
  ...mods.grade,
  name: "Neraca emas",
  title: "Neraca emas",
  desc: "Lacak emas dari umpan ke konsentrat dan tailing dalam g/t.",
  cols: ["Produk", "Massa kering (kg)", "Kadar Au (g/t)"],
  units: [[], ["kg", "g", "t"], ["g/t", "%"]],
  base: "Flotasi emas · A",
  other: "Flotasi emas · B",
  rows: [
    ["Umpan", 1000, 5],
    ["Konsentrat", 50, 80],
  ],
  ref: [
    ["Umpan", 1000, 5],
    ["Konsentrat", 40, 90],
  ],
  metrics: [
    ["Perolehan Au", "%"],
    ["Yield massa", "%"],
    ["Kadar tailing", "g/t"],
  ],
  axis: ["Aliran", "Massa Au (g)"],
  tip: "Gunakan massa kering dan kadar Au. Satu g/t setara dengan 1 mg/kg atau 0,0001% massa.",
  ask: "Apakah konsentrat yang lebih kaya juga membawa lebih banyak emas?",
};
// Keep older projects readable and exportable without offering their modules for new work.
const projectModels = {
  sieve: mods.sieve,
  gold: goldModule,
  grade: mods.grade,
  corrosion: mods.corrosion,
  tensile: mods.tensile,
  ...experiments,
};
const instruments = Object.fromEntries(
  Object.entries(projectModels).filter(([, m]) => !m.legacyOnly),
);
const isGold = (p) => p.k === "grade" && p.assay?.element === "Au";
const instrument = (p) => (isGold(p) ? "gold" : p.k);
const moduleFor = (p) => {
  if (p.k === "grade" && !p.assay)
    return {
      ...mods.grade,
      name: "Neraca logam",
      title: "Neraca logam",
      cols: ["Produk", "Massa kering (kg)", "Kadar (%)"],
    };
  const m = projectModels[instrument(p)];
  if (p.k === "convert" && m.fields[0][4].includes(p.context?.pair)) {
    const [a, b] = p.context.pair.split(" → ");
    return { ...m, metrics: m.metrics.map(([l]) => [l, b]),
      cols: ["Nilai asal (" + a + ")"], units: [[a]], axis: ["Baris", "Hasil (" + b + ")"] };
  }
  return m;
};
function assayValid(p) {
  if (p.assay === undefined) return true;
  const a = p.assay;
  return (
    p.k === "grade" &&
    a?.version === 1 &&
    a.basis === "dry" &&
    ((a.element === "Au" && a.unit === "g/t") || (a.element === "Cu" && a.unit === "%"))
  );
}
const percent = (v, unit) => (unit === "g/t" ? num(v) / 10000 : num(v));
const displayGrade = (p, v) => (isGold(p) ? +(v * 10000).toPrecision(15) : v);
function compatible(p, q) {
  return (
    p.k === q.k &&
    (p.k !== "grade" ||
      (assayValid(p) && assayValid(q) && p.assay?.element === q.assay?.element))
  );
}
function gradeComparison(p, q) {
  if (p.k !== "grade" || !compatible(p, q))
    throw new RangeError("Pilih unsur dan basis yang sama.");
  const a = calc(p),
    b = calc(q);
  return {
    differentFeed: a.c.r[0][1] !== b.c.r[0][1] || a.c.r[0][2] !== b.c.r[0][2],
    rows: [
      ["Kadar konsentrat", a.rows[1][2], b.rows[1][2], isGold(p) ? "g/t" : "%"],
      ...moduleFor(p).metrics.map(([label, unit], i) => [label, a.vals[i], b.vals[i], unit]),
    ].map(([label, v, w, u]) => [
      label + " (" + u + ")",
      v,
      w,
      w - v,
      u === "%" ? "poin persentase" : u,
    ]),
  };
}
const steps = ["Proyek", "Data", "Validasi", "Analisis", "Bandingkan", "Laporan"];
const id = () =>
  Array.from(crypto.getRandomValues(new Uint32Array(4)), (x) =>
    x.toString(16).padStart(8, "0"),
  ).join("");
function make(k, ref = false) {
  const m = projectModels[k];
  const rows = clone(ref ? m.ref : m.rows);
  if (k === "gold") for (const row of rows) row[2] = percent(row[2], "g/t");
  return {
    id: id(),
    ...(experiments[k] && { modelVersion: 1 }),
    ...(m.fields && { context: Object.fromEntries(m.fields.map(([k, , v]) => [k, v])) }),
    ...(k === "phase" && { origin: "Garis ikat simulasi α + β · data latihan" }),
    ...(k === "stats" && { unit: "g" }),
    ...(k === "arrhenius" && { rateModel: "Orde 1" }),
    ...(k === "corrosion" && { conditions: "Baja karbon · NaCl 3,5% · 25 °C" }),
    ...(k === "tensile" && { elasticStart: "1", elasticEnd: "3" }),
    k: k === "gold" ? "grade" : k,
    ...(["grade", "gold"].includes(k) && {
      assay: {
        version: 1,
        element: k === "gold" ? "Au" : "Cu",
        unit: k === "gold" ? "g/t" : "%",
        basis: "dry",
      },
    }),
    name: ref ? m.other : m.base,
    code: ref ? "B-02" : "A-01",
    date: dateStr(),
    course: m.course,
    params: m.params.map((p) => p[1]),
    rows,
    step: 0,
    metric: k === "sieve" ? 2 : 0,
    source: "Data contoh",
    note: "",
    why: "",
    log: true,
    chart: true,
    table: true,
    comparison: false,
    method: true,
    draft: true,
  };
}
function paramsOk(p) {
  return (
    p.name.trim() &&
    p.date &&
    p.code.trim() &&
    (experiments[p.k]
      ? !experimentParams(p, p.params.map(num))
      : p.params.every((x) => num(x) >= 1e-9 && num(x) <= 1e10))
  );
}
function check(p) {
  if (Object.hasOwn(experiments, p.k)) {
    const r = p.rows.map((row) =>
      row.map((x, j) => {
        if (experiments[p.k].textCols?.includes(j))
          return typeof x === "string" ? x.trim() : "";
        return p.k === "heat" && j === 2 && String(x).trim() === "" ? null : num(x);
      }),
    );
    try {
      const result = measureExperiment(p, r, p.params.map(num));
      return {
        ok: true,
        warn: false,
        r,
        result,
        list: [
          {
            ok: true,
            title: experiments[p.k].textCols ? "Struktur dokumen" : "Struktur dan satuan",
            txt: `${r.length} baris sesuai dengan format tabel.`,
          },
          { ok: true, title: "Batas metode", txt: experiments[p.k].tip },
          ...(result.notice
            ? [{ ok: true, warn: true, title: "Batas interpretasi", txt: result.notice }]
            : []),
        ],
      };
    } catch (e) {
      if (!(e instanceof RangeError)) throw e;
      return {
        ok: false,
        warn: false,
        r,
        list: [{ ok: false, title: "Periksa data dan parameter", txt: e.message }],
      };
    }
  }
  const m = mods[p.k],
    s = p.k === "sieve",
    g = p.k === "grade",
    t = p.k === "tensile";
  const r = p.rows.map((a) => a.map(num)),
    n = r.length,
    c = [],
    good = (x) => isFinite(x) && x >= 0 && x <= 1e10;
  const test = (ok, title, desc, err) => c.push({ ok, title, txt: ok ? desc : err });
  test(
    n >= 2 && n <= 1000 && (!g || n === 2),
    "Struktur tabel",
    n + " baris pengukuran.",
    "Gunakan 2–1.000 baris data.",
  );
  const invalid = [];
  r.forEach((a, i) => {
    if (
      a.length !== m.cols.length ||
      a.some((x, j) => !(j === 0 && (g || (s && i === n - 1))) && !good(x))
    )
      invalid.push(i + 1);
  });
  test(
    !invalid.length,
    "Nilai numerik",
    "Tidak ada angka negatif atau sel kosong.",
    "Periksa baris " + invalid.slice(0, 10).join(", ") + ". Gunakan angka 0–10¹⁰.",
  );
  let total = r.reduce((sum, x) => sum + x[1], 0),
    diff = 0;
  if (s) {
    test(
      r.slice(0, -1).every((x, i) => x[0] > 0 && (!i || x[0] < r[i - 1][0])) &&
        String(p.rows[n - 1]?.[0]).toLowerCase() === "pan",
      "Urutan ayakan",
      "Bukaan menurun dan diakhiri pan.",
      "Urutkan bukaan positif dari besar ke kecil, tanpa duplikat. Akhiri dengan Pan.",
    );
    test(
      total > 0,
      "Massa terkumpul",
      fmt(total, 4) + " g tertimbang.",
      "Total massa tertahan harus positif.",
    );
    diff = total - num(p.params[0]);
    if (isFinite(diff))
      c.push({
        ok: true,
        warn: Math.abs(diff) > 1e-7,
        title: "Neraca massa",
        txt:
          Math.abs(diff) > 1e-7
            ? `Selisih ${diff > 0 ? "+" : "−"}${fmt(Math.abs(diff), 6)} g (${fmt((100 * Math.abs(diff)) / num(p.params[0]), 4)}%). Periksa penimbangan dan pencatatan.`
            : "Massa awal dan massa terkumpul sama.",
      });
  } else if (g) {
    const [[, a, b] = [], [, x, y] = []] = r;
    const limit = isGold(p) ? "1.000.000 g/t" : "100%";
    test(
      assayValid(p) && /^umpan$/i.test(p.rows[0]?.[0]) && /^konsentrat$/i.test(p.rows[1]?.[0]),
      "Aliran dan basis",
      "Umpan dan konsentrat pada basis kering.",
      "Periksa urutan aliran, unsur, satuan dan basis kering.",
    );
    test(
      a > x && x > 0 && b > 0 && a * b > 0 && b <= 100 && y <= 100,
      "Umpan dan konsentrat",
      "Massa dan kadar berada dalam rentang.",
      `Massa konsentrat harus positif dan lebih kecil dari umpan. Kadar maksimal ${limit}, dengan kadar umpan positif.`,
    );
    test(
      a * b - x * y >= -Number.EPSILON * 4 * a * b &&
        a * b - x * y <= (a - x) * 100 + Number.EPSILON * 4 * a * b,
      "Konservasi logam",
      "Kadar tailing berada dalam 0–100%.",
      a * b < x * y
        ? isGold(p)
          ? `Emas di konsentrat melebihi ${fmt(a * b * 10, 6)} g yang tersedia. Periksa massa dan satuan kadar.`
          : "Perolehan logam melebihi 100%. Periksa massa dan satuan kadar."
        : `Kadar tailing melebihi ${limit}. Periksa massa dan satuan kadar.`,
    );
  } else {
    test(
      r.every(([x], i) => (i ? x > r[i - 1][0] : t ? x >= 0 : x > 0)),
      t ? "Pertambahan panjang" : "Waktu paparan",
      "Data terurut naik tanpa duplikasi.",
      t
        ? "Urutkan pertambahan panjang dari kecil ke besar."
        : "Waktu harus positif dan meningkat.",
    );
    if (t)
      test(
        r.some((x) => x[1] > 0),
        "Beban uji",
        "Ada beban positif.",
        "Sertakan setidaknya satu beban positif.",
      );
    else
      test(
        r.every((v, i) => !i || v[1] >= r[i - 1][1]),
        "Kehilangan kumulatif",
        "Massa yang hilang tidak menurun.",
        "Periksa penurunan kehilangan massa kumulatif.",
      );
  }
  return { list: c, ok: c.every((x) => x.ok), warn: c.some((x) => x.warn), total, diff, r };
}
function calc(p) {
  const c = check(p);
  if (!c.ok || !paramsOk(p)) throw new RangeError("Data belum valid");
  if (c.result) {
    const { result, ...status } = c;
    return { ...result, c: status };
  }
  const r = c.r,
    [a, b] = p.params.map(num),
    end = r.at(-1);
  let pts = [],
    vals = [],
    traces = [],
    head = [],
    rows = [],
    method = "",
    insight = "";
  if (p.k === "sieve") {
    let cum = 0;
    head = ["Bukaan (µm)", "Massa (g)", "Tertahan (%)", "Lolos (%)"];
    rows = r.map(([x, y], i) => {
      cum += y;
      let pass = Math.max(0, ((c.total - cum) * 100) / c.total);
      if (i < r.length - 1) pts.push([x, pass]);
      return [
        i === r.length - 1 ? "Pan" : x,
        y,
        (100 * y) / c.total,
        i === r.length - 1 ? "Tidak berlaku" : pass,
      ];
    });
    pts.reverse();
    [10, 50, 80].forEach((k) => {
      let exact = pts.filter((v) => Math.abs(v[1] - k) < 1e-8),
        j = pts.findIndex((v) => v[1] > k),
        value = null,
        trace = "";
      if (exact.length === 1) {
        value = exact[0][0];
        trace = `Lolos ${k}% tepat pada bukaan ${fmt(value)} µm.`;
      } else if (exact.length > 1)
        trace = `Lolos ${k}% pada beberapa bukaan, dari ${fmt(exact[0][0])} hingga ${fmt(exact.at(-1)[0])} µm. Tidak ada satu nilai unik.`;
      else if (j > 0) {
        let [x0, y0] = pts[j - 1],
          [x1, y1] = pts[j];
        value = x0 * (x1 / x0) ** ((k - y0) / (y1 - y0));
        trace = `${fmt(x0)} µm → ${fmt(y0, 4)}%<br>${fmt(x1)} µm → ${fmt(y1, 4)}%<br><br>D${k} = ${fmt(x0)} × (${fmt(x1)} / ${fmt(x0)})<sup>(${k} − ${fmt(y0, 4)}) / (${fmt(y1, 4)} − ${fmt(y0, 4)})</sup>`;
      } else
        trace = `Lolos ${k}% berada di luar rentang terukur. Tambahkan ayakan yang sesuai untuk mendapatkan D${k}.`;
      vals.push(value);
      traces.push(trace);
    });
    method =
      "Interpolasi semi-log pada bukaan ayakan. Persen lolos = 100 × (1 − massa tertahan kumulatif / " +
      fmt(c.total, 5) +
      " g). Pan tidak diplot.";
    insight = (v) =>
      vals[v] === null
        ? "Data belum menghasilkan persentil tunggal."
        : `Sekitar ${[10, 50, 80][v]}% massa terkumpul lolos pada bukaan ${fmt(vals[v])} µm.`;
  } else if (p.k === "grade") {
    const [[, F, feed], [, C, concentrate]] = r,
      T = F - C,
      f = displayGrade(p, feed),
      k = displayGrade(p, concentrate),
      t = displayGrade(p, Math.min(100, Math.max(0, (F * feed - C * concentrate) / T))),
      factor = isGold(p) ? 10 : 0.01;
    vals = [Math.min(100, (100 * C * concentrate) / (F * feed)), (100 * C) / F, t];
    head = [...moduleFor(p).cols, isGold(p) ? "Au (g)" : "Logam (kg)"];
    rows = [
      ["Umpan", F, f, F * feed * factor],
      ["Konsentrat", C, k, C * concentrate * factor],
      ["Tailing", T, t, Math.max(0, F * feed - C * concentrate) * factor],
    ];
    pts = rows.map((r, i) => [i, r[3]]);
    traces = [
      `100 × (${fmt(C)} × ${fmt(k, 8)}) / (${fmt(F)} × ${fmt(f, 8)})`,
      `100 × ${fmt(C)} / ${fmt(F)}`,
      `(${fmt(F)} × ${fmt(f, 8)} − ${fmt(C)} × ${fmt(k, 8)}) / ${fmt(T)}`,
    ];
    method =
      "Neraca dua produk dengan basis massa kering, tanpa kehilangan logam. Recovery = 100 × Cc / Ff dan yield = 100 × C / F. " +
      (isGold(p)
        ? "Emas (g) = massa kering (kg) × kadar (g/t) / 1.000."
        : "Logam (kg) = massa kering (kg) × kadar (%) / 100.");
    insight = (v) =>
      [
        "Persentase logam umpan yang masuk ke konsentrat.",
        "Persentase massa umpan yang menjadi konsentrat.",
        "Kadar logam tersisa dalam tailing menurut neraca.",
      ][v];
  } else if (p.k === "corrosion") {
    head = ["Waktu (jam)", "Massa hilang (mg)", "Laju (mm/tahun)"];
    rows = r.map(([h, w]) => [h, w, (87.6 * w) / (a * b * h)]);
    pts = rows.map((r) => [r[0], r[2]]);
    vals = [pts.at(-1)[1], end[1], end[0]];
    traces = [
      `87,6 × ${fmt(end[1])} / (${fmt(b)} × ${fmt(a)} × ${fmt(end[0])})`,
      "Kehilangan massa pada titik waktu terakhir.",
      "Waktu paparan terakhir.",
    ];
    method =
      "Korosi seragam rata-rata = 87,6 × kehilangan massa (mg) / [densitas (g/cm³) × luas (cm²) × waktu (jam)].";
    insight = () =>
      `Laju rata-rata selama ${fmt(end[0])} jam adalah ${fmt(vals[0], 4)} mm/tahun. Nilai ini tidak menunjukkan kedalaman sumuran maksimum.`;
  } else {
    head = ["ΔL (mm)", "Beban (kN)", "Regangan (%)", "Tegangan (MPa)"];
    rows = r.map(([x, y]) => [x, y, (x * 100) / a, (y * 1000) / b]);
    pts = rows.map((r) => [r[2], r[3]]);
    const peak = rows.reduce((x, y) => (x[3] >= y[3] ? x : y));
    vals = [peak[3], peak[1], peak[2]];
    traces = [
      `${fmt(peak[1])} × 1.000 / ${fmt(b)}`,
      "Beban tertinggi dari semua titik terukur.",
      `100 × ${fmt(peak[0], 5)} / ${fmt(a)}`,
    ];
    method =
      "Tegangan teknik = beban (N) / luas awal (mm²). Regangan teknik = 100 × ΔL / panjang ukur awal. UTS diambil dari puncak kurva terukur.";
    insight = () =>
      `Tegangan maksimum terukur pada regangan ${fmt(peak[2])}%. Regangan di puncak berbeda dari regangan putus.`;
  }
  const elastic =
    p.k === "tensile"
      ? tensileProperties(pts, num(p.elasticStart ?? 1), num(p.elasticEnd ?? 3))
      : null;
  return {
    pts,
    vals,
    traces,
    rows,
    head,
    method,
    insight,
    c,
    elastic,
    lines: elastic?.offset ? [{ label: "Offset 0,2%", pts: elastic.offset }] : [],
    markers: elastic?.offset ? [[elastic.yieldStrain, elastic.yieldStress, "Rp0,2"]] : [],
  };
}
const val = (k, x, i) =>
  fmt(
    x,
    k === "finance"
      ? 2
      : experiments[k]?.fields && Math.abs(x) >= 10
        ? 3
        : experiments[k]
          ? 5
          : k === "corrosion" && i === 0
            ? 4
            : k === "grade" && i === 2
              ? 6
              : 2,
  );

export {
  isGold,
  projectModels,
  instruments,
  instrument,
  moduleFor,
  assayValid,
  percent,
  displayGrade,
  compatible,
  gradeComparison,
  make,
  mods,
  num,
  paramsOk,
  check,
  calc,
};
// The project stores a copy of the compared curve, not a live dependency.
// Only changes to measurements and their provenance invalidate an estimate.
function sieveRevision(p) {
  return JSON.stringify([
    p.id,
    p.name,
    p.code,
    p.date,
    p.source,
    p.origin,
    p.params,
    p.rows,
    p.why,
  ]);
}
function bondEnergy(f, p, wi, mass = "") {
  const [F, P, W] = [f, p, wi].map(num);
  if (!Number.isFinite(F) || F <= 0)
    throw new RangeError("D80 umpan tidak tersedia atau ambigu. Periksa kurva ayakan.");
  if (!Number.isFinite(P) || P <= 0 || P >= F)
    throw new RangeError("P80 harus positif dan lebih kecil dari F80. Periksa urutan sampel.");
  if (!Number.isFinite(W) || W <= 0)
    throw new RangeError("Masukkan Wi positif dalam kWh/t metrik.");
  const energy = 10 * W * (1 / Math.sqrt(P) - 1 / Math.sqrt(F));
  const total = String(mass).trim() === "" ? null : energy * num(mass);
  if (
    !Number.isFinite(energy) ||
    energy <= 0 ||
    (total !== null && (!Number.isFinite(total) || total <= 0))
  )
    throw new RangeError("Periksa rentang angka dan tonase positif.");
  return { f: F, p: P, wi: W, energy, total };
}
function bondResult(settings, f, p) {
  const manual = settings.mode === "manual";
  if (!manual && p === null)
    throw new RangeError("D80 produk tidak unik atau di luar rentang. Periksa ayakan produk.");
  const result = bondEnergy(f, manual ? settings.manual : p, settings.wi, settings.mass);
  if (!settings.source.trim()) throw new RangeError("Catat sumber indeks kerja Wi.");
  if (manual && !settings.pSource.trim()) throw new RangeError("Catat sumber P80 manual.");
  if (!settings.same)
    throw new RangeError("Pastikan umpan dan produk berasal dari operasi yang sama.");
  return result;
}
function bondValid(b) {
  return (
    b === undefined ||
    (b?.version === 1 &&
      ["manual", "paired"].includes(b.mode) &&
      typeof b.same === "boolean" &&
      ["wi", "source", "mass", "manual", "pSource"].every(
        (k) => typeof b[k] === "string" && b[k].length <= 180,
      ) &&
      (!b.saved || ["feed", "product", "at"].every((k) => typeof b.saved[k] === "string")))
  );
}
function sourceChanged(b, feed, product, projects) {
  if (!b.saved) return false;
  if (b.saved.feed !== sieveRevision(feed)) return true;
  if (b.mode === "manual") return false;
  if (product.demo) return b.saved.product !== sieveRevision(product);
  const current = projects.find((p) => p.id === product.id);
  return (
    !current ||
    b.saved.product !== sieveRevision(product) ||
    b.saved.product !== sieveRevision(current)
  );
}
export { bondEnergy, bondResult, bondValid, sieveRevision, sourceChanged };
