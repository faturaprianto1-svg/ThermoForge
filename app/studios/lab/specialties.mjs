import {
  atRow,
  requireData,
  compact,
  pairsOf,
  byIndex,
  increasing,
} from "./engineering.mjs";

// Original teaching datasets. The benchmark notes give independent reference
// calculations. Never present these readings as experimental material records.
const specialtyCatalog = {
  alloy: {
    name: "Seleksi paduan",
    short: "Paduan",
    course: "Desain Paduan Logam",
    base: "Kandidat baja Cr",
    ask: "Kandidat mana yang memenuhi batas komposisi dan sifat mekanik sekaligus?",
    tip: "Satu baris per kandidat, dalam kondisi perlakuan dan uji yang sama. Pakai data berizin. Isi kadar massa C dan Cr, tegangan luluh dan perpanjangan setelah putus.",
    fields: [
      ["state", "Kondisi bahan dan pengujian", "Normalisasi · tarik 20 °C", true],
      ["rights", "Sumber dan izin data", "TF-A · simulasi terbuka CC0"],
    ],
    params: [
      ["C maksimum (%)", 0.2, 0, 100],
      ["Cr minimum (%)", 12, 0, 100],
      ["Luluh minimum (MPa)", 400],
      ["Perpanjangan minimum (%)", 15, 0],
    ],
    lockParams: [0, 1, 2, 3],
    cols: ["C (%)", "Cr (%)", "Luluh (MPa)", "Perpanjangan (%)"],
    rows: [
      [0.15, 13, 420, 18],
      [0.3, 14, 580, 10],
      [0.1, 11, 480, 16],
      [0.18, 12, 460, 15],
    ],
    ref: [
      [0.12, 13, 390, 24],
      [0.22, 14, 510, 13],
      [0.1, 11, 450, 16],
      [0.16, 12, 430, 17],
    ],
    metrics: [
      ["Lolos", "kandidat"],
      ["Fraksi lolos", "%"],
      ["Luluh tertinggi yang lolos", "MPa"],
    ],
    discrete: true,
    axis: ["Kandidat", "Luluh (MPa)"],
    scatter: true,
    solve: screenAlloys,
  },
  critical: {
    name: "Pemisahan logam kritis",
    short: "Pemisahan",
    course: "Metalurgi Logam Tanah Jarang",
    base: "Pemekatan Nd",
    ask: "Berapa unsur yang masih terbawa setelah beberapa tahap pemisahan?",
    tip: "Ikuti satu unsur pada basis kering. Seluruh produk menjadi umpan tahap berikutnya. Timbang pula residu tiap tahap agar selisih neraca tetap terlihat. Gunakan kadar unsur, bukan kadar oksida.",
    fields: [["metal", "Unsur dan basis kadar", "Nd · massa unsur kering", true]],
    params: [
      ["Massa umpan (kg)", 100],
      ["Kadar awal (%)", 2, 1e-9, 100],
    ],
    lockParams: [0, 1],
    cols: ["Produk (kg)", "Kadar produk (%)", "Residu (kg)", "Kadar residu (%)"],
    rows: [
      [40, 4, 60, 0.6666666666666666],
      [10, 14, 30, 0.6666666666666666],
    ],
    ref: [
      [50, 3, 50, 1],
      [10, 13, 40, 0.5],
    ],
    metrics: [
      ["Perolehan total", "%"],
      ["Unsur di produk", "kg"],
      ["Pengayaan", "×"],
    ],
    discrete: true,
    axis: ["Tahap", "Perolehan total (%)"],
    solve: separation,
  },
  powder: {
    name: "Densitas serbuk",
    short: "Serbuk",
    course: "Metalurgi Serbuk",
    base: "Cincin hasil sinter",
    ask: "Berapa porositas dan penyusutan setelah sinter?",
    tip: "Ukur benda silinder yang sama sebelum dan setelah sinter, sesuai urutan. Isi diameter dalam 0 untuk silinder pejal. Gunakan densitas padat tanpa pori untuk komposisi yang sama.",
    fields: [
      ["material", "Komposisi dan sumber densitas padat", "Paduan simulasi · TF-P", true],
    ],
    params: [["Densitas padat (g/cm³)", 8]],
    lockParams: [0],
    min: 2,
    cols: ["Massa (g)", "Diameter luar (mm)", "Diameter dalam (mm)", "Tinggi (mm)"],
    rows: [
      [14, 20, 10, 10],
      [14, 19, 9.5, 9.5],
      [14, 18.4, 9.2, 9.2],
    ],
    ref: [
      [14, 20, 10, 10],
      [14, 19.6, 9.8, 9.8],
      [14, 19, 9.5, 9.5],
    ],
    metrics: [
      ["Densitas relatif", "%"],
      ["Porositas", "%"],
      ["Susut volume", "%"],
    ],
    discrete: true,
    axis: ["Pengukuran", "Densitas relatif (%)"],
    solve: sintering,
  },
  scale: {
    name: "Oksidasi suhu tinggi",
    short: "Oksidasi",
    course: "Korosi Temperatur Tinggi",
    base: "Kupon setelah pemanasan",
    ask: "Kapan pertambahan massa kupon mulai berbalik arah?",
    tip: "Mulai saat 0 jam. Timbang kupon yang sama tanpa serpihan terlepas. Gunakan luas total awal yang terpapar, termasuk sisi tepi. Catat kondisi penimbangan yang tetap.",
    fields: [
      ["exposure", "Suhu, atmosfer dan siklus", "900 °C · udara · siklus 2 jam", true],
    ],
    params: [["Luas terpapar (cm²)", 10]],
    min: 2,
    alignTime: true,
    cols: ["Waktu (h)", "Massa (g)"],
    rows: [
      [0, 10],
      [2, 10.014],
      [4, 10.02],
      [6, 10.016],
      [8, 10.018],
    ],
    ref: [
      [0, 10],
      [2, 10.01],
      [4, 10.014],
      [6, 10.017],
      [8, 10.02],
    ],
    metrics: [
      ["Perubahan akhir", "mg/cm²"],
      ["Kenaikan puncak", "mg/cm²"],
      ["Interval turun", "interval"],
    ],
    axis: ["Waktu (h)", "Δm/A (mg/cm²)"],
    solve: oxideScale,
  },
  battery: {
    name: "Siklus baterai",
    short: "Baterai",
    course: "Penyimpanan Energi",
    base: "Kapasitas sel uji",
    ask: "Apakah kapasitas masih bertahan meski efisiensi coulombic tinggi?",
    tip: "Satu baris untuk setiap pasangan pengisian dan pengosongan lengkap. Masukkan muatan terintegrasi sebagai besar positif. Gunakan basis massa aktif yang sama untuk seluruh siklus.",
    fields: [
      [
        "protocol",
        "Basis massa, rentang tegangan, laju dan suhu",
        "Katode · 3,0–4,2 V · C/5 · 25 °C",
        true,
      ],
    ],
    params: [["Massa aktif (mg)", 10]],
    min: 2,
    alignTime: true,
    cols: ["Siklus", "Isi (mAh)", "Keluar (mAh)"],
    rows: [
      [1, 2, 1.8],
      [10, 1.78, 1.74],
      [25, 1.7, 1.68],
      [50, 1.65, 1.62],
    ],
    ref: [
      [1, 2, 1.8],
      [10, 1.8, 1.77],
      [25, 1.76, 1.74],
      [50, 1.73, 1.71],
    ],
    metrics: [
      ["Kapasitas akhir", "mAh/g"],
      ["Efisiensi coulombic", "%"],
      ["Retensi", "%"],
    ],
    discrete: true,
    axis: ["Siklus", "Kapasitas (mAh/g)"],
    solve: cellCycles,
  },
  engine: {
    name: "Efisiensi mesin kalor",
    short: "Mesin kalor",
    course: "Mesin Konversi Energi",
    base: "Mesin dua reservoir",
    ask: "Apakah hasil mesin konsisten dengan batas Carnot?",
    tip: "Untuk mesin siklik dengan dua reservoir bersuhu tetap. Catat besar panas masuk dan panas terbuang per siklus sebagai nilai positif. Gunakan suhu mutlak.",
    fields: [["basis", "Batas sistem dan periode", "Mesin kalor · satu siklus", true]],
    params: [
      ["Suhu panas (K)", 600],
      ["Suhu dingin (K)", 300],
    ],
    lockParams: [0, 1],
    cols: ["Panas masuk (kJ)", "Panas keluar (kJ)"],
    rows: [
      [100, 70],
      [100, 65],
      [100, 60],
    ],
    ref: [
      [100, 75],
      [100, 70],
      [100, 68],
    ],
    metrics: [
      ["Efisiensi akhir", "%"],
      ["Kerja bersih", "kJ"],
      ["Batas Carnot", "%"],
    ],
    discrete: true,
    axis: ["Siklus", "Efisiensi (%)"],
    solve: heatEngine,
  },
  resistivity: {
    name: "Resistivitas listrik",
    short: "Resistivitas",
    course: "Material Elektronik",
    base: "Batang penghantar",
    ask: "Apakah hambatan jenis tetap ketika arus berubah?",
    tip: "Gunakan batang seragam dengan kontak arus di luar kedua kontak tegangan. Ukur panjang di antara kontak tegangan. Masukkan besar arus dan tegangan pada suhu tetap.",
    fields: [["state", "Suhu dan metode ukur", "20 °C · empat terminal", true]],
    params: [
      ["Jarak kontak (mm)", 100],
      ["Luas penampang (mm²)", 1],
    ],
    cols: ["Arus (A)", "Tegangan (mV)"],
    rows: [
      [0.5, 0.84],
      [1, 1.68],
      [1.5, 2.52],
    ],
    ref: [
      [0.5, 0.9],
      [1, 1.82],
      [1.5, 2.76],
    ],
    metrics: [
      ["Rerata ρ", "nΩ·m"],
      ["Konduktivitas dari ρ", "MS/m"],
      ["Rentang ρ", "nΩ·m"],
    ],
    axis: ["Arus (A)", "Resistivitas (nΩ·m)"],
    scatter: true,
    solve: resistance,
  },
  magnetic: {
    name: "Kurva magnetisasi",
    short: "Magnetisasi",
    course: "Material Magnetik",
    base: "Inti toroid",
    ask: "Bagaimana permeabilitas sekan berubah sepanjang kurva B–H?",
    tip: "Toroid tipis tanpa celah, lintasan medan rata-rata. Masukkan arus positif meningkat dan B terukur pada satu cabang magnetisasi awal. Perbandingan memakai rentang H yang sama.",
    fields: [["test", "Kondisi inti dan pembacaan", "Magnetisasi awal · DC · 25 °C", true]],
    params: [
      ["Jumlah lilitan", 100, 1, 1e7],
      ["Panjang lintasan (mm)", 100],
    ],
    min: 2,
    cols: ["Arus (mA)", "Induksi (mT)"],
    rows: [
      [50, 10],
      [100, 30],
      [200, 50],
      [400, 65],
    ],
    ref: [
      [50, 9],
      [100, 26],
      [200, 40],
      [400, 54],
    ],
    metrics: [
      ["μᵣ sekan akhir", ""],
      ["Medan akhir", "A/m"],
      ["Induksi akhir", "mT"],
    ],
    axis: ["H (A/m)", "B (mT)"],
    solve: magnetization,
  },
  composite: {
    name: "Modulus komposit",
    short: "Komposit",
    course: "Mekanika Komposit",
    base: "Lamina searah",
    ask: "Bagaimana fraksi volume serat mengubah batas modulus elastis?",
    tip: "Dua fase tanpa pori, serat lurus sejajar dan ikatan ideal. Masukkan massa serat serta matriks per kupon. Gunakan modulus bahan penyusun pada suhu yang sama.",
    fields: [
      ["system", "Pasangan bahan dan arah serat", "Serat karbon dan epoksi · searah", true],
    ],
    params: [
      ["Densitas serat (g/cm³)", 1.8],
      ["Densitas matriks (g/cm³)", 1.2],
      ["E serat (GPa)", 230],
      ["E matriks (GPa)", 3],
    ],
    lockParams: [0, 1, 2, 3],
    cols: ["Serat (g)", "Matriks (g)"],
    rows: [
      [9, 18],
      [18, 12],
      [27, 6],
    ],
    ref: [
      [9, 24],
      [18, 18],
      [27, 12],
    ],
    metrics: [
      ["Volume serat akhir", "%"],
      ["Voigt", "GPa"],
      ["Reuss", "GPa"],
    ],
    axis: ["Volume serat (%)", "Modulus (GPa)"],
    scatter: true,
    solve: laminate,
  },
  ceramic: {
    name: "Porositas terbuka",
    short: "Keramik",
    course: "Material Keramik dan Gelas",
    base: "Bata refraktori",
    ask: "Berapa bagian volume benda yang ditempati pori terbuka?",
    tip: "Satu baris per spesimen yang tidak bereaksi dengan air. Catat massa kering, jenuh kering permukaan dan jenuh saat ditimbang di dalam air. Koreksi gantungan timbang.",
    fields: [
      ["test", "Metode penjenuhan dan cairan", "Jenuh air · latihan Archimedes", true],
    ],
    params: [["Densitas air (g/cm³)", 1, 0.9, 1.1]],
    lockParams: [0],
    cols: ["Kering (g)", "Jenuh (g)", "Terendam (g)"],
    rows: [
      [100, 110, 60],
      [102, 111, 61],
      [98, 109, 59],
    ],
    ref: [
      [100, 108, 58],
      [102, 109, 59],
      [98, 107, 57],
    ],
    metrics: [
      ["Pori terbuka rata-rata", "%"],
      ["Serapan rata-rata", "%"],
      ["Densitas curah rata-rata", "g/cm³"],
    ],
    discrete: true,
    axis: ["Spesimen", "Pori terbuka (%)"],
    scatter: true,
    solve: porousCeramic,
  },
  creep: {
    name: "Rayapan polimer",
    short: "Rayapan",
    course: "Teknologi Polimer",
    base: "Spesimen tarik polimer",
    ask: "Berapa bagian regangan yang bertambah setelah beban awal diberikan?",
    tip: "Gunakan beban tarik tetap. Catat panjang ukur tanpa beban pada parameter dan panjang tepat setelah pembebanan pada waktu 0. Pertahankan suhu serta lingkungan uji.",
    fields: [["test", "Suhu dan kondisi pengujian", "23 °C · kondisi kering", true]],
    params: [
      ["Panjang awal (mm)", 50],
      ["Tegangan nominal (MPa)", 10],
    ],
    lockParams: [1],
    min: 2,
    alignTime: true,
    cols: ["Waktu (h)", "Panjang ukur (mm)"],
    rows: [
      [0, 50.25],
      [1, 50.4],
      [4, 50.56],
      [24, 50.75],
    ],
    ref: [
      [0, 50.25],
      [1, 50.32],
      [4, 50.39],
      [24, 50.5],
    ],
    metrics: [
      ["Regangan akhir", "%"],
      ["Rayapan tambahan", "poin %"],
      ["Modulus rayapan", "MPa"],
    ],
    axis: ["Waktu (h)", "Regangan (%)"],
    solve: polymerCreep,
  },
  xbar: {
    name: "Peta kendali X̄",
    short: "Kendali X̄",
    course: "Kontrol Kualitas",
    base: "Diameter produk",
    ask: "Kelompok mana yang perlu diselidiki karena reratanya keluar dari batas kendali?",
    tip: "Masukkan empat diameter per subgrup secara kronologis. Gunakan rerata dan simpangan baku individu dari periode acuan yang stabil. Asumsikan pengamatan independen dan mendekati normal.",
    fields: [
      [
        "ref",
        "Karakteristik dan periode acuan",
        "Diameter batang · periode kontrol simulasi",
        true,
      ],
    ],
    params: [
      ["Rerata acuan (mm)", 20],
      ["σ individu (mm)", 0.1],
    ],
    lockParams: [0, 1],
    cols: ["Ukur 1 (mm)", "Ukur 2 (mm)", "Ukur 3 (mm)", "Ukur 4 (mm)"],
    rows: [
      [20, 20.1, 19.9, 20],
      [19.8, 19.9, 20, 19.9],
      [20.1, 20.2, 20.3, 20.2],
      [20, 20, 20.1, 19.9],
    ],
    ref: [
      [20, 20, 19.9, 20.1],
      [20, 19.9, 20, 19.9],
      [20.1, 20, 20.2, 20.1],
      [20.1, 20, 20, 19.9],
    ],
    metrics: [
      ["Di luar kendali", "kelompok"],
      ["Batas bawah", "mm"],
      ["Batas atas", "mm"],
    ],
    discrete: true,
    axis: ["Subgrup", "Rerata (mm)"],
    min: 2,
    autoRange: true,
    solve: qualityChart,
  },
};
for (const m of Object.values(specialtyCatalog)) {
  m.fields.push(["record", "Catatan sumber pengukuran", "Latihan R4 · data simulasi"]);
}

function screenAlloys(r, [carbon, chromium, strength, elongation]) {
  const qualified = [];
  const rows = r.map(([c, cr, y, e], i) => {
    atRow(
      c + cr < 100 && y > 0,
      i,
      "Sisakan fraksi untuk logam dasar dan gunakan tegangan luluh positif.",
    );
    const failed = [
      c > carbon ? "C" : "",
      cr < chromium ? "Cr" : "",
      y < strength ? "luluh" : "",
      e < elongation ? "perpanjangan" : "",
    ].filter(Boolean);
    if (!failed.length) qualified.push(y);
    return [...r[i], failed.length ? "Periksa " + failed.join(", ") : "Lolos"];
  });
  const n = qualified.length;
  return {
    rows,
    extra: ["Hasil seleksi"],
    pts: byIndex(rows, 2),
    lines: [{ label: "Luluh minimum", pts: rows.map((_, i) => [i + 1, strength]) }],
    vals: [n, (100 * n) / r.length, n ? Math.max(...qualified) : null],
    traces: [
      `C ≤ ${compact(carbon)}% · Cr ≥ ${compact(chromium)}% · luluh ≥ ${compact(strength)} MPa · perpanjangan ≥ ${compact(elongation)}%`,
      `100 × ${n} / ${r.length}`,
      n
        ? `Maksimum dari ${n} nilai luluh yang lolos semua batas.`
        : "Tidak ada kandidat yang lolos.",
    ],
    method:
      "Saring tiap baris dengan empat batas inklusif. Periksa kolom hasil untuk melihat batas yang tidak terpenuhi.",
    interpretation:
      "Kekuatan tertinggi hanya merangkum kandidat yang lolos. Periksa ketangguhan, korosi dan riwayat perlakuan sebelum memilih bahan.",
    notice: n
      ? undefined
      : "Tidak ada kandidat yang memenuhi seluruh kriteria. Nilai maksimum ditahan.",
  };
}

function separation(r, [feed, initial]) {
  let mass = feed,
    contained = (feed * initial) / 100;
  // Suppress only cancellation noise at machine precision. Keep measured gaps.
  const residual = (input, a, b) => {
    const gap = input - a - b;
    return Math.abs(gap) <= 8 * Number.EPSILON * input ? 0 : gap;
  };
  const gaps = [];
  const rows = r.map(([product, grade, tail, assay], i) => {
    atRow(
      product > 0 &&
        product <= mass &&
        grade <= 100 &&
        assay <= 100 &&
        (tail > 0 || assay === 0),
      i,
      "Periksa massa produk, residu dan kadar 0–100%. Untuk residu nol gunakan kadar nol.",
    );
    const output = (product * grade) / 100,
      dm = residual(mass, product, tail),
      de = residual(contained, output, (tail * assay) / 100);
    atRow(
      output <= contained * (1 + 1e-12),
      i,
      "Massa unsur dalam produk melebihi unsur masuk. Periksa kadar setiap tahap.",
    );
    if (Math.abs(dm) > mass * 1e-9 || Math.abs(de) > contained * 1e-9) gaps.push(i + 1);
    const row = [
      ...r[i],
      output,
      dm,
      de,
      contained ? (100 * output) / contained : null,
      (100 * output) / ((feed * initial) / 100),
    ];
    mass = product;
    contained = output;
    return row;
  });
  const grade = r.at(-1)[1];
  return {
    rows,
    extra: [
      "Unsur produk (kg)",
      "Δ massa (kg)",
      "Δ unsur (kg)",
      "Per tahap (%)",
      "Total (%)",
    ],
    pts: byIndex(rows, 8),
    vals: [rows.at(-1)[8], contained, grade / initial],
    traces: [
      `100 × ${compact(contained)} / ${compact((feed * initial) / 100)}`,
      `${compact(mass)} × ${compact(grade)} / 100`,
      `${compact(grade)} / ${compact(initial)}`,
    ],
    method:
      "Massa unsur = massa kering × kadar / 100. Perolehan total memakai umpan pertama. Δ = masuk − produk − residu pada setiap tahap.",
    interpretation:
      "Pengayaan membandingkan kadar akhir dan awal. Perolehan tahap tanpa unsur masuk tidak terdefinisi. Selisih dapat berasal dari pembulatan atau aliran yang belum tercatat.",
    notice: gaps.length
      ? `Neraca terbuka pada tahap ${gaps.slice(0, 10).join(", ")}${gaps.length > 10 ? " dan lainnya" : ""}. Periksa Δ massa dan Δ unsur sebelum menafsirkan perolehan.`
      : undefined,
  };
}

function sintering(r, [solid]) {
  let v0;
  const rows = r.map(([m, d, b, h], i) => {
    atRow(
      m > 0 && d > b && h > 0,
      i,
      "Massa dan tinggi harus positif. Diameter luar harus lebih besar dari lubang.",
    );
    const v = (Math.PI * (d * d - b * b) * h) / 4000,
      density = m / v;
    if (!i) v0 = v;
    atRow(
      density <= solid * (1 + 1e-12),
      i,
      "Densitas curah melebihi densitas padat. Periksa massa, dimensi dan acuan.",
    );
    const rel = Math.min(100, (100 * density) / solid);
    return [...r[i], v, density, rel, 100 - rel, 100 * (1 - v / v0)];
  });
  const last = rows.at(-1);
  return {
    rows,
    extra: ["Volume (cm³)", "Curah (g/cm³)", "Relatif (%)", "Pori (%)", "Susut V (%)"],
    pts: byIndex(rows, 6),
    vals: last.slice(6),
    traces: [
      `100 × ${compact(last[5])} / ${compact(solid)}`,
      `100 − ${compact(last[6])}`,
      `100 × (1 − ${compact(last[4])} / ${compact(v0)})`,
    ],
    method:
      "Volume dalam cm³ = π × (D² − d²) × h / 4.000 untuk ukuran dalam mm. Densitas curah = massa / volume. Ringkasan memakai pengukuran terakhir.",
    interpretation:
      "Porositas geometris mencakup pori terbuka dan tertutup. Susut negatif menunjukkan pemuaian. Perubahan komposisi dapat mengubah densitas acuan.",
    notice:
      last[8] < 0
        ? "Volume akhir lebih besar dari awal. Periksa urutan pengukuran dan kemungkinan pemuaian."
        : undefined,
  };
}

function oxideScale(r, [area]) {
  increasing(r);
  requireData(r[0][0] === 0, "Mulai dari massa sebelum paparan pada 0 jam.");
  const start = r[0][1];
  let falls = 0;
  const rows = r.map(([t, m], i) => {
    atRow(m > 0, i, "Massa kupon harus positif.");
    const delta = i ? (1000 * (m - r[i - 1][1])) / area : 0;
    if (delta < 0) falls++;
    return [t, m, (1000 * (m - start)) / area, delta];
  });
  const end = rows.at(-1);
  return {
    rows,
    extra: ["Δm/A (mg/cm²)", "Δ interval (mg/cm²)"],
    pts: pairsOf(rows, 0, 2),
    vals: [end[2], Math.max(...rows.map((a) => a[2])), falls],
    traces: [
      `1.000 × (${compact(end[1])} − ${compact(start)}) / ${compact(area)}`,
      `Maksimum Δm/A dari ${r.length} pembacaan termasuk nol awal.`,
      "Hitung interval dengan massa akhir lebih rendah.",
    ],
    method:
      "Kurangi massa kupon awal dari massa terukur dalam gram, ubah ke miligram lalu bagi luas awal. Pertahankan tanda setiap selisih.",
    interpretation:
      "Massa bersih saja tidak mengukur ketebalan oksida atau membuktikan mekanisme pertumbuhan.",
    notice: falls
      ? "Massa turun. Periksa pengelupasan, penguapan dan ketidakpastian timbangan. Jangan langsung menerapkan hukum parabolik."
      : undefined,
  };
}

function cellCycles(r, [mg]) {
  increasing(r);
  const q0 = r[0][2];
  const rows = r.map(([cycle, input, output], i) => {
    atRow(
      Number.isInteger(cycle) && cycle > 0 && input > 0 && (i || output > 0),
      i,
      "Gunakan nomor siklus bulat positif, muatan isi positif dan kapasitas awal positif.",
    );
    return [
      cycle,
      input,
      output,
      (1000 * output) / mg,
      (100 * output) / input,
      (100 * output) / q0,
    ];
  });
  const last = rows.at(-1),
    out = compact(last[2]);
  return {
    rows,
    extra: ["Keluar (mAh/g)", "Coulombic (%)", "Retensi (%)"],
    pts: pairsOf(rows, 0, 3),
    vals: last.slice(3),
    traces: [
      `1.000 × ${out} / ${compact(mg)}`,
      `100 × ${out} / ${compact(last[1])}`,
      `100 × ${out} / ${compact(q0)}`,
    ],
    method:
      "Kapasitas spesifik memakai massa aktif dalam gram. Efisiensi membagi muatan keluar dengan muatan isi dalam satu siklus. Retensi memakai muatan keluar pertama dalam tabel.",
    interpretation:
      "Efisiensi coulombic dapat tetap tinggi selama kapasitas memudar. Perhitungan efisiensi energi memerlukan data tegangan.",
    notice: rows.some((s) => s[2] > s[1])
      ? "Efisiensi coulombic melampaui 100%. Periksa pasangan siklus, muatan tersisa dan kalibrasi."
      : undefined,
  };
}

function heatEngine(r, [hot, cold]) {
  requireData(hot > cold, "Suhu reservoir panas harus melebihi suhu dingin dalam kelvin.");
  const limit = 100 * (1 - cold / hot);
  const rows = r.map(([a, b], i) => {
    atRow(a > b && b > 0, i, "Panas masuk harus lebih besar dari panas buang positif.");
    const eff = (100 * (a - b)) / a;
    atRow(
      eff <= limit + 1e-10,
      i,
      "Efisiensi melampaui batas Carnot. Periksa suhu, panas dan batas sistem.",
    );
    return [a, b, a - b, eff, limit];
  });
  const [a, b, w, eff] = rows.at(-1);
  return {
    rows,
    extra: ["Kerja (kJ)", "Efisiensi (%)", "Carnot (%)"],
    pts: byIndex(rows, 3),
    lines: [{ label: "Carnot", pts: byIndex(rows, 4) }],
    vals: [eff, w, limit],
    traces: [
      `100 × ${compact(w)} / ${compact(a)}`,
      `${compact(a)} − ${compact(b)}`,
      `100 × (1 − ${compact(cold)} / ${compact(hot)})`,
    ],
    method:
      "Dalam satu siklus, kerja bersih = panas masuk − panas keluar. Efisiensi = kerja / panas masuk. Bandingkan siklus terakhir dengan mesin reversibel.",
    interpretation:
      "Batas Carnot berlaku untuk dua reservoir ideal. Jangan terapkan pada data yang mengabaikan aliran energi tambahan.",
  };
}

const sampleMean = (rows, j) => rows.reduce((sum, row) => sum + row[j], 0) / rows.length;
function resistance(r, [length, area]) {
  const rows = r.map(([current, voltage], i) => {
    atRow(current > 0 && voltage > 0, i, "Gunakan besar arus dan beda potensial positif.");
    const ohm = voltage / current;
    return [current, voltage, ohm, (1000 * ohm * area) / length];
  });
  const rho = sampleMean(rows, 3),
    values = rows.map((row) => row[3]);
  const lo = Math.min(...values),
    hi = Math.max(...values);
  return {
    rows,
    extra: ["R (mΩ)", "ρ (nΩ·m)"],
    pts: pairsOf(rows, 0, 3),
    vals: [rho, 1000 / rho, hi - lo],
    traces: [
      `Rerata dari 1.000 × (V / I) × ${compact(area)} / ${compact(length)} untuk ${r.length} titik.`,
      `1.000 / ${compact(rho)}`,
      `${compact(hi)} − ${compact(lo)}`,
    ],
    method:
      "R = V / I dalam mΩ untuk mV dan A. Resistivitas = R × A / L. Konversi dari mΩ·mm ke nΩ·m dengan faktor 1.000.",
    interpretation:
      "Konduktivitas adalah kebalikan rerata resistivitas. Jika ρ berubah bersama arus, periksa pemanasan dan linearitas.",
  };
}

function magnetization(r, [turns, length]) {
  requireData(Number.isInteger(turns), "Jumlah lilitan harus bilangan bulat.");
  increasing(r);
  const mu0 = 4 * Math.PI * 1e-7;
  const rows = r.map(([i, b], j) => {
    atRow(i > 0, j, "Arus harus positif agar B/H terdefinisi.");
    const h = (turns * i) / length;
    return [i, b, h, b / 1000 / (mu0 * h)];
  });
  const [i, b, h, mu] = rows.at(-1);
  return {
    rows,
    extra: ["H (A/m)", "μᵣ sekan"],
    pts: pairsOf(rows, 2, 1),
    vals: [mu, h, b],
    traces: [
      `(${compact(b)} / 1.000) / (μ₀ × ${compact(h)})`,
      `${compact(turns)} × ${compact(i)} / ${compact(length)}`,
      `Pembacaan terakhir pada ${compact(i)} mA.`,
    ],
    method:
      "H ≈ N I / ℓ dengan mA dan mm. Gunakan B dalam tesla dan μ₀ ≈ 4π × 10⁻⁷ H/m untuk μᵣ = B / (μ₀ H).",
    interpretation:
      "Rasio sekan bergantung pada titik kerja. Permeabilitas diferensial memerlukan kemiringan lokal. Data satu cabang belum menentukan rugi histeresis.",
  };
}

function laminate(r, [df, dm, ef, em]) {
  const rows = r.map(([a, b], i) => {
    atRow(a + b > 0, i, "Masukkan massa positif untuk setidaknya satu fase.");
    const f = a / df / (a / df + b / dm);
    return [a, b, f * 100, f * ef + (1 - f) * em, 1 / (f / ef + (1 - f) / em)];
  });
  const [a, b, p, v, re] = rows.at(-1),
    f = compact(p / 100);
  return {
    rows,
    extra: ["Serat (% vol.)", "Voigt (GPa)", "Reuss (GPa)"],
    pts: pairsOf(rows, 2, 3),
    lines: [{ label: "Reuss", pts: pairsOf(rows, 2, 4).sort((a, b) => a[0] - b[0]) }],
    vals: [p, v, re],
    traces: [
      `100 × (${compact(a)} / ${compact(df)}) / (${compact(a)} / ${compact(df)} + ${compact(b)} / ${compact(dm)})`,
      `${f} × ${compact(ef)} + (1 − ${f}) × ${compact(em)}`,
      `1 / (${f} / ${compact(ef)} + (1 − ${f}) / ${compact(em)})`,
    ],
    method:
      "Hitung volume setiap fase dari massa / densitas. Voigt mengasumsikan regangan sama, Reuss tegangan sama. Ringkasan merujuk kupon terakhir.",
    interpretation:
      "Kedua model memberi batas ideal pada campuran sederhana. Modulus transversal aktual dipengaruhi geometri dan antarmuka.",
  };
}

function porousCeramic(r, [water]) {
  const rows = r.map(([dry, wet, suspended], i) => {
    atRow(
      dry > 0 && wet >= dry && dry > suspended,
      i,
      "Massa jenuh harus ≥ massa kering dan massa kering harus melebihi massa terendam.",
    );
    const v = (wet - suspended) / water;
    return [
      dry,
      wet,
      suspended,
      v,
      (100 * (wet - dry)) / (wet - suspended),
      (100 * (wet - dry)) / dry,
      dry / v,
    ];
  });
  const a = rows[0],
    count = rows.length;
  return {
    rows,
    extra: ["Volume (cm³)", "Pori terbuka (%)", "Serapan (%)", "Curah (g/cm³)"],
    pts: byIndex(rows, 4),
    vals: [4, 5, 6].map((j) => sampleMean(rows, j)),
    traces: [
      `Contoh baris 1 · 100 × (${compact(a[1])} − ${compact(a[0])}) / (${compact(a[1])} − ${compact(a[2])})`,
      `Contoh baris 1 · 100 × (${compact(a[1])} − ${compact(a[0])}) / ${compact(a[0])}`,
      `Contoh baris 1 · ${compact(a[0])} / ${compact(a[3])}`,
    ],
    method: `Volume curah = (massa jenuh − terendam) / densitas air. Hitung tiap rasio secara terpisah lalu ambil rata-rata aritmetika dari ${count} spesimen.`,
    interpretation:
      "Metode ini hanya mencakup pori yang dimasuki air. Pori tertutup, penjenuhan tidak lengkap dan gelembung dapat memengaruhi hasil.",
  };
}

function polymerCreep(r, [length, stress]) {
  increasing(r);
  requireData(r[0][0] === 0, "Sertakan pembacaan sesaat setelah pembebanan pada waktu 0.");
  const initial = r[0][1];
  const rows = r.map(([t, l], i) => {
    atRow(
      l > length,
      i,
      "Panjang tarik harus melebihi panjang tanpa beban untuk menghitung modulus.",
    );
    const strain = (l - length) / length;
    return [t, l, 100 * strain, (100 * (l - initial)) / length, stress / strain];
  });
  const last = rows.at(-1),
    len = compact(last[1]);
  return {
    rows,
    extra: ["Regangan (%)", "Tambahan (poin %)", "Modulus (MPa)"],
    pts: pairsOf(rows, 0, 2),
    vals: last.slice(2),
    traces: [
      `100 × (${len} − ${compact(length)}) / ${compact(length)}`,
      `100 × (${len} − ${compact(initial)}) / ${compact(length)}`,
      `${compact(stress)} / (${compact(last[2])} / 100)`,
    ],
    method:
      "Regangan teknik memakai panjang tanpa beban. Kurangi regangan sesaat untuk mendapat tambahan rayapan. Modulus pada waktu terakhir memakai regangan total dalam fraksi.",
    interpretation:
      "Berlaku pada suhu, tegangan dan waktu terukur. Hasil ini tidak memprediksi umur pakai.",
    notice: r.some((row, i) => i && row[1] < r[i - 1][1])
      ? "Panjang berkurang pada beban tetap. Periksa kestabilan beban, suhu dan pembacaan."
      : undefined,
  };
}

function qualityChart(r, [mean, sigma]) {
  const span = (3 * sigma) / Math.sqrt(4),
    low = mean - span,
    high = mean + span;
  let signals = 0;
  const rows = r.map((values, i) => {
    atRow(
      values.every((v) => v > 0),
      i,
      "Gunakan empat ukuran diameter positif.",
    );
    const x = values.reduce((s, n) => s + n, 0) / 4;
    const tolerance = 8 * Number.EPSILON * high;
    const outside = x < low - tolerance || x > high + tolerance;
    if (outside) signals++;
    return [...values, x, low, high, outside ? "Selidiki" : "Dalam batas"];
  });
  return {
    rows,
    extra: ["Rerata (mm)", "Bawah (mm)", "Atas (mm)", "Sinyal"],
    pts: byIndex(rows, 4),
    lines: [
      { label: "Batas bawah", pts: byIndex(rows, 5) },
      { label: "Batas atas", pts: byIndex(rows, 6) },
    ],
    vals: [signals, low, high],
    traces: [
      `Hitung rerata di luar ${compact(low)}–${compact(high)} mm.`,
      `${compact(mean)} − 3 × ${compact(sigma)} / √4`,
      `${compact(mean)} + 3 × ${compact(sigma)} / √4`,
    ],
    method:
      "Peta X̄ dengan μ dan σ individu diketahui. Setiap titik adalah rerata empat pengukuran. Gunakan batas μ ± 3σ/√4 yang ditetapkan sebelum pengamatan.",
    interpretation:
      "Batas kendali menunjukkan variasi proses. Toleransi produk perlu dinilai terpisah. Periksa juga kestabilan sebaran dalam subgrup.",
    notice: signals
      ? "Ada rerata di luar batas kendali. Selidiki penyebab khusus pada subgrup yang ditandai."
      : undefined,
  };
}
export { specialtyCatalog };
