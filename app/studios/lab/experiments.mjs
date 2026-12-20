import { processCatalog } from "./processCatalog.mjs";
import { solveProcess } from "./engineering.mjs";
// Standalone R2 models. Numeric rows always use the canonical column units.
// Parameter bounds are inclusive unless checked separately by a model.
const experiments = {
  ...processCatalog,
  leach: {
    name: "Pelindian",
    short: "Lindi",
    course: "Hidrometalurgi",
    cat: "Ekstraksi",
    base: "Pelindian Cu · bijih A",
    other: "Pelindian Cu · bijih B",
    desc: "Ekstraksi kumulatif dengan koreksi blanko, pengenceran dan sampel yang diambil.",
    ask: "Berapa banyak logam yang sudah larut, termasuk logam dalam sampel terdahulu?",
    tip: "Ukur volume reaktor sebelum menarik sampel. Faktor pengenceran berlaku pada larutan uji setelah koreksi blanko. Isi 1 jika tidak diencerkan dan 0 jika tidak ada sampel yang diambil.",
    cols: [
      "Waktu (min)",
      "Volume (L)",
      "Kadar terbaca (g/L)",
      "Faktor pengenceran",
      "Sampel keluar (mL)",
    ],
    units: ["min", "L", "g/L", "", "mL"],
    params: [
      ["Padatan kering (g)", 100],
      ["Kadar awal (%)", 1, 1e-9, 100],
      ["Blanko alat (g/L)", 0, 0],
    ],
    rows: [
      [0, 2, 0, 1, 0],
      [10, 2, 0.18, 1, 0],
      [20, 2, 0.31, 1, 0],
      [30, 2, 0.4, 1, 0],
    ],
    ref: [
      [0, 2, 0, 1, 0],
      [10, 2, 0.075, 2, 10],
      [20, 1.99, 0.13, 2, 10],
      [30, 1.98, 0.17, 2, 0],
    ],
    metrics: [
      ["Ekstraksi", "%"],
      ["Logam terlarut", "g"],
      ["Logam awal", "g"],
    ],
    axis: ["Waktu (min)", "Ekstraksi kumulatif (%)"],
  },
  electro: {
    name: "Elektrolisis",
    short: "Faraday",
    course: "Elektrometalurgi",
    cat: "Ekstraksi",
    base: "Endapan Cu · sel A",
    other: "Endapan Cu · sel B",
    desc: "Massa teoretis menurut hukum Faraday, efisiensi arus, dan energi listrik.",
    ask: "Berapa bagian muatan listrik yang menghasilkan endapan logam?",
    tip: "Setiap baris adalah satu interval. Masukkan durasi, arus rata-rata, tegangan rata-rata dan tambahan massa endapan bersih selama interval itu. Jangan gunakan angka kumulatif.",
    cols: ["Durasi (min)", "Arus (A)", "Tegangan (V)", "Endapan (g)"],
    units: ["min", "A", "V", "g"],
    params: [
      ["Massa molar (g/mol)", 63.546],
      ["Elektron per ion (z)", 2, 1, 12],
    ],
    rows: [
      [10, 2, 2.1, 0.36],
      [10, 2, 2.1, 0.37],
      [10, 2, 2.1, 0.37],
    ],
    ref: [
      [10, 2, 2.3, 0.32],
      [10, 2, 2.3, 0.33],
      [10, 2, 2.3, 0.34],
    ],
    metrics: [
      ["Massa Faraday", "g"],
      ["Efisiensi arus", "%"],
      ["Energi spesifik", "kWh/kg"],
    ],
    axis: ["Waktu kumulatif (min)", "Endapan kumulatif (g)"],
  },
  phase: {
    name: "Diagram fasa",
    short: "Fasa",
    course: "Diagram Fasa dan Transformasi",
    cat: "Metalurgi fisik",
    base: "Garis ikat · paduan A",
    other: "Garis ikat · paduan B",
    desc: "Fraksi massa dua fasa pada satu garis ikat yang bersumber.",
    ask: "Berapa fraksi α dan β saat paduan berada di antara kedua komposisi batas?",
    tip: "Masukkan satu garis ikat pada suhu proyek. Gunakan persen massa unsur yang sama pada ketiga kolom. Cantumkan sumber diagram di Proyek.",
    cols: ["Cα (%)", "C₀ paduan (%)", "Cβ (%)"],
    units: ["%", "%", "%"],
    params: [["Suhu garis ikat (°C)", 600, -273.149999]],
    rows: [[20, 40, 70]],
    ref: [[20, 50, 70]],
    min: 1,
    max: 1,
    metrics: [
      ["Fraksi α", "%"],
      ["Fraksi β", "%"],
      ["Lebar garis", "poin %"],
    ],
    axis: ["Komposisi (% massa)", "Fraksi massa (%)"],
  },
  heat: {
    name: "Perlakuan panas",
    short: "Termal",
    course: "Perlakuan Panas",
    cat: "Metalurgi fisik",
    base: "Siklus baja · A",
    other: "Siklus baja · B",
    desc: "Hubungkan lintasan suhu dengan pengukuran kekerasan spesimen.",
    ask: "Bagaimana perubahan kekerasan yang terukur sepanjang riwayat termal?",
    tip: "Catat suhu terhadap waktu. Kolom HV boleh kosong di antara pengukuran. Gunakan setidaknya dua pengukuran dengan beban uji yang sama dan kondisi uji yang sepadan.",
    cols: ["Waktu (min)", "Suhu (°C)", "Kekerasan (HV)"],
    units: ["min", "°C", "HV"],
    params: [["Beban uji (kgf)", 10]],
    rows: [
      [0, 25, 190],
      [15, 850, ""],
      [45, 850, ""],
      [50, 25, 560],
      [80, 450, ""],
      [120, 25, 345],
    ],
    ref: [
      [0, 25, 190],
      [15, 850, ""],
      [45, 850, ""],
      [50, 25, 565],
      [80, 550, ""],
      [120, 25, 290],
    ],
    metrics: [
      ["Suhu puncak", "°C"],
      ["HV terakhir", "HV"],
      ["Perubahan", "HV"],
    ],
    axis: ["Waktu (min)", "Suhu (°C)"],
  },
  vickers: {
    name: "Kekerasan Vickers",
    short: "Vickers",
    course: "Karakterisasi Bahan",
    cat: "Pengujian",
    base: "Jejak Vickers · A",
    other: "Jejak Vickers · B",
    desc: "Hitung kekerasan dari dua diagonal tiap jejak dan periksa variasi pengukuran.",
    ask: "Seberapa seragam kekerasan pada titik yang diukur?",
    tip: "Ukur dua diagonal tiap jejak dalam mm. Gunakan beban yang sama untuk seluruh jejak. Evaluasi kualitas jejak dari pengamatan asli.",
    cols: ["Diagonal 1 (mm)", "Diagonal 2 (mm)"],
    units: ["mm", "mm"],
    params: [["Beban (kgf)", 10]],
    rows: [
      [0.251, 0.249],
      [0.246, 0.248],
      [0.252, 0.256],
      [0.25, 0.252],
    ],
    ref: [
      [0.21, 0.212],
      [0.215, 0.217],
      [0.216, 0.214],
      [0.212, 0.212],
    ],
    min: 1,
    metrics: [
      ["Rerata", "HV"],
      ["Simpangan baku", "HV"],
      ["Jejak", ""],
    ],
    axis: ["Nomor jejak", "Kekerasan (HV)"],
  },
  stats: {
    name: "Statistika ulangan",
    short: "Ulangan",
    course: "Desain dan Analisis Eksperimen",
    cat: "Data eksperimen",
    base: "Ulangan massa · A",
    other: "Ulangan massa · B",
    desc: "Rerata, simpangan baku sampel dan interval kepercayaan 95% per kelompok.",
    ask: "Seberapa presisi estimasi rerata untuk setiap kelompok?",
    tip: "Gunakan nomor kelompok bulat dan satu satuan yang sama untuk semua ulangan. Setiap kelompok perlu minimal dua ulangan. Ringkasan utama mengikuti kelompok bernomor terkecil.",
    cols: ["Kelompok", "Nilai"],
    units: ["", ""],
    params: [["Ketidakpastian alat (satuan data)", 0, 0]],
    rows: [
      [1, 10],
      [1, 12],
      [1, 14],
      [2, 11],
      [2, 12],
      [2, 13],
    ],
    ref: [
      [1, 10],
      [1, 11],
      [1, 12],
      [2, 10],
      [2, 12],
      [2, 14],
    ],
    metrics: [
      ["Rerata", ""],
      ["Simpangan baku", ""],
      ["Margin 95%", ""],
    ],
    axis: ["Nomor pengamatan", "Nilai terukur"],
  },
  calibration: {
    name: "Kalibrasi analitik",
    short: "Kalibrasi",
    course: "Kimia Analitik",
    cat: "Data eksperimen",
    base: "Kalibrasi Cu · A",
    other: "Kalibrasi Cu · B",
    desc: "Regresi standar, residu sinyal, dan konsentrasi asal setelah pengenceran.",
    ask: "Apakah respons sampel berada dalam rentang standar yang terukur?",
    tip: "Masukkan standar menurut kenaikan konsentrasi. Gunakan sinyal dari alat dan prosedur yang sama. Faktor pengenceran = volume akhir / volume alikuot.",
    cols: ["Standar (mg/L)", "Sinyal"],
    units: ["mg/L", ""],
    params: [
      ["Sinyal sampel", 0.45, -1e10],
      ["Faktor pengenceran", 10, 1],
    ],
    rows: [
      [0, 0.05],
      [2, 0.25],
      [4, 0.45],
      [6, 0.65],
      [8, 0.85],
    ],
    ref: [
      [0, 0.04],
      [2, 0.23],
      [4, 0.43],
      [6, 0.64],
      [8, 0.83],
    ],
    min: 3,
    metrics: [
      ["Kadar asal", "mg/L"],
      ["Sampel uji", "mg/L"],
      ["R²", ""],
    ],
    axis: ["Standar (mg/L)", "Sinyal"],
  },
  kinetics: {
    name: "Kinetika reaksi",
    short: "Kinetika",
    course: "Kinetika Metalurgi",
    cat: "Data eksperimen",
    base: "Konversi isotermal · A",
    other: "Konversi isotermal · B",
    desc: "Bandingkan dua model laju pada skala konversi yang sama.",
    ask: "Model mana yang paling sesuai dengan sebaran residu pada suhu tetap?",
    tip: "Mulai dari t = 0 dan konversi 0%. Gunakan satu suhu per proyek. Bandingkan residu hanya dalam rentang waktu pengukuran. Model mengasumsikan reaksi tak balik, kondisi tetap dan satu mekanisme dominan.",
    cols: ["Waktu (min)", "Konversi (%)"],
    units: ["min", "%"],
    params: [["Suhu (°C)", 60, -273.149999]],
    rows: [
      [0, 0],
      [5, 29.29],
      [10, 50],
      [15, 64.64],
      [20, 75],
    ],
    ref: [
      [0, 0],
      [5, 20],
      [10, 33.33],
      [15, 42.86],
      [20, 50],
    ],
    min: 4,
    metrics: [
      ["k orde 1", "min⁻¹"],
      ["k orde 2 efektif", "min⁻¹"],
      ["RMSE terendah", "poin %"],
    ],
    axis: ["Waktu (min)", "Konversi (%)"],
  },
  arrhenius: {
    name: "Energi aktivasi",
    short: "Arrhenius",
    course: "Kinetika Metalurgi",
    cat: "Data eksperimen",
    base: "Arrhenius · A",
    other: "Arrhenius · B",
    desc: "Estimasi energi aktivasi semu dari konstanta laju pada beberapa suhu.",
    ask: "Apakah satu hubungan Arrhenius mewakili seluruh rentang suhu?",
    tip: "Gunakan konstanta laju positif dari model, satuan waktu, kondisi awal dan mekanisme yang sama. Periksa residu dan perubahan kemiringan sebelum menafsirkan hasil.",
    cols: ["Suhu (°C)", "k (min⁻¹)"],
    units: ["°C", "min⁻¹"],
    params: [],
    min: 3,
    rows: [
      [30, 0.011],
      [40, 0.021],
      [50, 0.038],
      [60, 0.067],
    ],
    ref: [
      [30, 0.014],
      [40, 0.024],
      [50, 0.041],
      [60, 0.068],
    ],
    metrics: [
      ["Ea semu", "kJ/mol"],
      ["R²", ""],
      ["ln A", ""],
    ],
    axis: ["1.000 / T (K⁻¹)", "ln k (k dalam min⁻¹)"],
  },
};
for (const m of Object.values(experiments)) {
  m.title = m.name;
  m.units = m.units.map((u) => (u ? [u] : []));
  m.min ??= 2;
  m.max ??= 1000;
}

const average = (a) => a.reduce((s, x) => s + x, 0) / a.length;
const sampleSD = (a) => {
  if (a.length < 2) return null;
  const mean = average(a);
  return Math.sqrt(a.reduce((s, v) => s + (v - mean) ** 2, 0) / (a.length - 1));
};
const formatReading = (x) =>
  x === null
    ? "—"
    : x !== 0 && Math.abs(x) < 1e-6
      ? x.toExponential(4).replace(".", ",")
      : x.toLocaleString("id-ID", { maximumFractionDigits: 6 });
const validWhen = (ok, why) => {
  if (!ok) throw new RangeError(why);
};
function fitLine(pts) {
  const x = average(pts.map((r) => r[0])),
    y = average(pts.map((r) => r[1]));
  const sum = (f) => pts.reduce((s, r) => s + f(...r), 0);
  const xx = sum((a) => (a - x) ** 2),
    yy = sum((a, b) => (b - y) ** 2);
  validWhen(
    xx > 0 && yy > 0,
    "Gunakan sedikitnya dua nilai berbeda pada setiap sumbu untuk regresi.",
  );
  const slope = sum((a, b) => (a - x) * (b - y)) / xx,
    intercept = y - slope * x;
  const predict = (t) => slope * t + intercept;
  const residual = pts.map(([a, b]) => b - predict(a));
  const r2 = 1 - residual.reduce((s, r) => s + r * r, 0) / yy;
  return { slope, intercept, predict, r2, residual };
}
// Two-sided Student t at 95%. Table through df 30, then expansion about z(.975).
function critical95(df) {
  const t = [
    null,
    12.706205,
    4.302653,
    3.182446,
    2.776445,
    2.570582,
    2.446912,
    2.364624,
    2.306004,
    2.262157,
    2.228139,
    2.200985,
    2.178813,
    2.160369,
    2.144787,
    2.13145,
    2.119905,
    2.109816,
    2.100922,
    2.093024,
    2.085963,
    2.079614,
    2.073873,
    2.068658,
    2.063899,
    2.059539,
    2.055529,
    2.051831,
    2.048407,
    2.04523,
    2.042272,
  ];
  if (df <= 30) return t[df];
  const z = 1.95996398454;
  return (
    z +
    (z ** 3 + z) / (4 * df) +
    (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df ** 2) +
    (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * df ** 3)
  );
}
function experimentParams(p, params) {
  const m = experiments[p.k];
  if (!m) return "";
  for (const [i, [label, , min = 1e-9, max = 1e10]] of m.params.entries()) {
    const v = params[i];
    if (!Number.isFinite(v) || v < min || v > max)
      return `${label} harus berada antara ${formatReading(min)} dan ${formatReading(max)}.`;
  }
  for (const [key, label] of m.fields || []) {
    const v = p.context?.[key];
    if (typeof v !== "string" || !v.trim() || v.length > 95)
      return "Lengkapi isian " + label + ".";
  }
  if (p.k === "electro" && !Number.isInteger(params[1]))
    return "Jumlah elektron z harus bulat.";
  if (p.k === "phase" && !p.origin?.trim())
    return "Cantumkan sumber diagram dan garis ikat pada suhu yang dipilih.";
  if (p.k === "stats" && !p.unit?.trim()) return "Cantumkan satuan pengukuran kelompok.";
  if (p.k === "arrhenius" && !p.rateModel?.trim())
    return "Catat model laju yang sama untuk semua suhu.";
  return "";
}
function measureExperiment(p, r, params) {
  const m = experiments[p.k],
    n = r.length;
  const fail = experimentParams(p, params);
  validWhen(!fail, fail);
  validWhen(
    n >= m.min && n <= m.max,
    m.max === 1 ? "Gunakan satu garis ikat per proyek." : `Gunakan ${m.min}–1.000 baris data.`,
  );
  const f = formatReading;
  const onRow = (ok, i, why) => validWhen(ok, `Baris ${i + 1} · ${why}`);
  r.forEach((row, i) => {
    onRow(row.length === m.cols.length, i, "Jumlah kolom tidak cocok.");
    row.forEach((x, j) =>
      onRow(
        (Number.isFinite(x) && Math.abs(x) <= 1e10) ||
          (p.k === "heat" && j === 2 && x === null),
        i,
        `Periksa ${m.cols[j]}.`,
      ),
    );
  });
  if (Object.hasOwn(processCatalog, p.k)) return solveProcess(m, p, r, params);
  const ordered = () =>
    r.forEach(([t], i) =>
      onRow(t >= 0 && (!i || t > r[i - 1][0]), i, "Waktu harus nonnegatif dan meningkat."),
    );
  const [a, b, c] = params;
  let head = [...m.cols],
    rows = r,
    vals,
    pts,
    traces,
    method,
    interpretation,
    additional = null,
    lines = [],
    markers = [];
  switch (p.k) {
    case "leach": {
      ordered();
      const initial = (a * b) / 100;
      let removed = 0;
      head.push(
        "Kadar terkoreksi (g/L)",
        "Sampel sebelumnya (g)",
        "Total terlarut (g)",
        "Ekstraksi (%)",
      );
      rows = r.map(([t, V, reading, D, out], i) => {
        onRow(
          V > 0 && D >= 1 && out >= 0 && out <= V * 1000 && reading >= c,
          i,
          "Periksa volume, alikuot, faktor ≥ 1 dan kadar terhadap blanko.",
        );
        const C = (reading - c) * D,
          mass = V * C + removed;
        onRow(
          mass <= initial * (1 + 1e-12),
          i,
          "Logam terlarut melebihi logam awal. Periksa pengenceran dan volume.",
        );
        const result = [...r[i], C, removed, mass, Math.min(100, (100 * mass) / initial)];
        removed += (C * out) / 1000;
        return result;
      });
      pts = rows.map((x) => [x[0], x[8]]);
      const last = rows.at(-1);
      vals = [last[8], last[7], initial];
      traces = [
        `100 × ${f(last[7])} / ${f(initial)}`,
        `${f(last[1])} × ${f(last[5])} + ${f(last[6])} g`,
        `${f(a)} × ${f(b)} / 100`,
      ];
      method =
        "C = (bacaan − blanko) × faktor. Logam terlarut = V × C + Σ(Cᵢ × volume sampel sebelumnya dalam L). Ekstraksi = 100 × terlarut / logam awal.";
      interpretation =
        "Volume dicatat sebelum pengambilan. Pengganti larutan diasumsikan bebas logam. Penurunan ekstraksi perlu diperiksa terhadap pengendapan atau galat ukur.";
      break;
    }
    case "electro": {
      const F = 96485.33212;
      let Q = 0,
        t = 0,
        mass = 0,
        Wh = 0;
      head.push(
        "Waktu total (min)",
        "Muatan (C)",
        "Teori (g)",
        "Aktual (g)",
        "Efisiensi (%)",
        "Energi (Wh)",
      );
      rows = r.map(([dt, I, V, dm], i) => {
        onRow(
          dt > 0 && I > 0 && V > 0 && dm >= 0,
          i,
          "Durasi, arus dan tegangan harus positif. Periksa massa endapan bersih.",
        );
        t += dt;
        Q += 60 * I * dt;
        mass += dm;
        Wh += (V * I * dt) / 60;
        const theoretical = (Q * a) / (b * F);
        return [...r[i], t, Q, theoretical, mass, (100 * mass) / theoretical, Wh];
      });
      pts = rows.map((x) => [x[4], x[7]]);
      lines = [{ label: "Prediksi Faraday", pts: rows.map((x) => [x[4], x[6]]) }];
      const last = rows.at(-1);
      vals = [last[6], last[8], mass ? Wh / mass : null];
      traces = [
        `${f(Q)} × ${f(a)} / (${f(b)} × 96.485,33212)`,
        `100 × ${f(mass)} / ${f(last[6])}`,
        mass ? `${f(Wh)} Wh / ${f(mass)} g` : "Belum ada endapan.",
      ];
      method =
        "Q = Σ I Δt (detik). Massa teori = Q M / (z F). Efisiensi arus = 100 × aktual / teori. Energi spesifik = Σ V I Δt (jam) / massa aktual (g).";
      interpretation =
        last[8] > 100
          ? "Efisiensi semu melebihi 100%. Periksa kelembapan, pengotor dan catatan arus."
          : "Garis putus menunjukkan endapan teoritis pada efisiensi arus 100%. Energi hanya mencakup sel.";
      break;
    }
    case "phase": {
      const [lo, x, hi] = r[0];
      validWhen(
        0 <= lo && lo < x && x < hi && hi <= 100,
        "Titik harus di dalam daerah dua fasa. Gunakan 0 ≤ Cα < C₀ < Cβ ≤ 100%.",
      );
      const alpha = (100 * (hi - x)) / (hi - lo),
        beta = 100 - alpha;
      vals = [alpha, beta, hi - lo];
      head.push("α (%)", "β (%)");
      rows = [[lo, x, hi, alpha, beta]];
      pts = [
        [lo, 100],
        [x, alpha],
        [hi, 0],
      ];
      lines = [
        {
          label: "Fraksi β",
          pts: [
            [lo, 0],
            [x, beta],
            [hi, 100],
          ],
        },
      ];
      markers = [
        [x, alpha, "α"],
        [x, beta, "β"],
      ];
      traces = [
        `100 × (${f(hi)} − ${f(x)}) / ${f(hi - lo)}`,
        `100 × (${f(x)} − ${f(lo)}) / ${f(hi - lo)}`,
        `${f(hi)} − ${f(lo)}`,
      ];
      method = `Aturan tuas pada ${f(a)} °C. Fraksi α = (Cβ − C₀)/(Cβ − Cα). Fraksi β = 1 − fraksi α.`;
      interpretation =
        "Garis penuh menunjukkan α dan garis putus β. Suhu dan batas fasa berasal dari garis ikat masukan. Tidak ada ekstrapolasi atau prediksi diagram penuh.";
      break;
    }
    case "heat": {
      ordered();
      const observed = r.filter((x) => x[2] !== null);
      r.forEach(([, temp, hv], i) =>
        onRow(
          temp > -273.15 && (hv === null || hv > 0),
          i,
          "Suhu harus di atas nol mutlak. Kosongkan HV jika tidak diukur.",
        ),
      );
      validWhen(
        observed.length >= 2,
        "Sertakan sedikitnya dua hasil HV terukur pada waktu yang diketahui.",
      );
      const first = observed[0],
        last = observed.at(-1);
      vals = [Math.max(...r.map((x) => x[1])), last[2], last[2] - first[2]];
      pts = r.map(([x, y]) => [x, y]);
      markers = observed.map(([x, y, h]) => [x, y, `${f(h)} HV`]);
      rows = r.map(([t, T, h]) => [t, T, h ?? "—"]);
      traces = [
        `Maksimum dari ${n} pembacaan suhu`,
        `${f(last[2])} HV pada ${f(last[0])} min dan ${f(last[1])} °C`,
        `${f(last[2])} − ${f(first[2])}`,
      ];
      method = `Lintasan suhu terukur dan ${observed.length} hasil kekerasan pada beban ${f(a)} kgf. ΔHV dihitung dari pengukuran terakhir dikurangi pertama.`;
      interpretation =
        "Titik HV adalah hasil pengujian yang dipasangkan ke waktu. Prediksi mikrostruktur memerlukan data transformasi dan komposisi tersendiri.";
      break;
    }
    case "vickers": {
      let high = false;
      head.push("Diagonal rata-rata (mm)", "HV");
      rows = r.map(([u, v], i) => {
        onRow(u > 0 && v > 0, i, "Kedua diagonal harus positif.");
        const d = (u + v) / 2;
        if (Math.abs(u - v) / d > 0.05) high = true;
        return [u, v, d, (1.8544 * a) / d ** 2];
      });
      const values = rows.map((x) => x[3]);
      vals = [average(values), sampleSD(values), n];
      pts = values.map((v, i) => [i + 1, v]);
      traces = [
        `Σ HV / ${n} · jejak pertama = 1,8544 × ${f(a)} / ${f(rows[0][2])}²`,
        n > 1
          ? `√(Σ(HV − rerata)² / ${n - 1})`
          : "Butuh minimal dua jejak untuk simpangan baku.",
        `${n} pasang diagonal`,
      ];
      method =
        "d = (d₁ + d₂) / 2 dalam mm. HV = 1,8544 F / d² untuk F dalam kgf. Hitung tiap jejak sebelum merata-ratakan.";
      interpretation = high
        ? "Periksa jejak dengan selisih diagonal melebihi 5% dari rerata. Ini pengingat visual, bukan keputusan lulus uji."
        : "Bandingkan pada beban, lama penahanan dan persiapan permukaan yang sama.";
      break;
    }

    case "stats": {
      const groups = new Map();
      r.forEach(([g, x], i) => {
        onRow(
          Number.isInteger(g) && g >= 1,
          i,
          "Nomor kelompok harus berupa bilangan bulat positif.",
        );
        if (!groups.has(g)) groups.set(g, []);
        groups.get(g).push(x);
      });
      const summary = [...groups]
        .sort(([x], [y]) => x - y)
        .map(([g, x]) => {
          validWhen(
            x.length > 1,
            `Kelompok ${g} hanya memiliki satu pengukuran. Tambahkan ulangan.`,
          );
          const mean = average(x),
            sd = sampleSD(x),
            margin = (critical95(x.length - 1) * sd) / Math.sqrt(x.length);
          return [g, x.length, mean, sd, margin, mean - margin, mean + margin];
        });
      additional = {
        title: "Statistika per kelompok",
        head: ["Kelompok", "n", "Rerata", "s", "Margin 95%", "Bawah", "Atas"],
        rows: summary,
      };
      const [group, count, mean, sd, margin, bottom, top] = summary[0];
      vals = [mean, sd, margin];
      pts = r.map((row, i) => [i + 1, row[1]]);
      traces = [
        `Kelompok ${group} · Σ x / ${count}`,
        `√(Σ(x − ${f(mean)})² / ${count - 1})`,
        `${f(critical95(count - 1))} × ${f(sd)} / √${count}`,
      ];
      method = `Kelompok ${group} · interval kepercayaan 95% rerata dari ${f(bottom)} hingga ${f(top)}. Gunakan t Student, s sampel dan n − 1 derajat bebas.`;
      interpretation =
        "Asumsikan ulangan independen dengan distribusi mendekati normal. Ketidakpastian alat dicatat terpisah dari interval ulangan.";
      break;
    }
    case "calibration": {
      r.forEach(([x], i) =>
        onRow(
          x >= 0 && (!i || x >= r[i - 1][0]),
          i,
          "Urutkan konsentrasi standar dari rendah ke tinggi.",
        ),
      );
      validWhen(
        new Set(r.map((x) => x[0])).size >= 3,
        "Gunakan tiga konsentrasi standar berbeda atau lebih.",
      );
      const fit = fitLine(r),
        { slope, intercept, predict, residual, r2 } = fit;
      validWhen(slope > 0, "Model memerlukan respons yang meningkat terhadap konsentrasi.");
      const x = (a - intercept) / slope,
        lo = r[0][0],
        hi = r.at(-1)[0];
      validWhen(
        x >= lo - 1e-10 && x <= hi + 1e-10,
        `Sinyal sampel di luar rentang kalibrasi ${f(lo)}–${f(hi)} mg/L. Ubah pengenceran atau ukur standar tambahan.`,
      );
      const estimate = Math.min(hi, Math.max(lo, x));
      head.push("Prediksi", "Residu");
      rows = r.map(([X, y], i) => [X, y, predict(X), residual[i]]);
      vals = [estimate * b, estimate, r2];
      pts = r;
      lines = [
        {
          label: "Regresi linear",
          pts: [
            [lo, predict(lo)],
            [hi, predict(hi)],
          ],
        },
      ];
      markers = [[estimate, a, "Sampel"]];
      traces = [
        `${f(estimate)} × ${f(b)}`,
        `(${f(a)} − ${f(intercept)}) / ${f(slope)}`,
        "1 − Σ residu² / Σ(y − rerata)²",
      ];
      method = `Kuadrat terkecil tanpa pembobotan. Sinyal = ${f(slope)} × C + (${f(intercept)}). Rentang standar ${f(lo)}–${f(hi)} mg/L. Residu = terukur − prediksi.`;
      interpretation =
        "Periksa pola residu dan blanko sebelum memakai kadar asal. Konsentrasi larutan dalam mg/L tidak langsung setara dengan kadar padatan.";
      break;
    }
    case "kinetics": {
      ordered();
      validWhen(r[0][0] === 0 && r[0][1] === 0, "Mulai dari waktu 0 dan konversi 0%.");
      r.forEach(([, x], i) =>
        onRow(x >= 0 && x < 100, i, "Konversi harus dalam rentang 0 hingga di bawah 100%."),
      );
      validWhen(
        r.some((x) => x[1] > 0),
        "Data tidak menunjukkan konversi terukur.",
      );
      const ss = r.reduce((v, [t]) => v + t * t, 0);
      const fit = (transform, back) => {
        const rate = r.reduce((v, [t, x]) => v + t * transform(x / 100), 0) / ss;
        const curve = r.map(([t]) => [t, 100 * back(rate * t)]);
        const residual = r.map((pair, i) => pair[1] - curve[i][1]);
        const rmse = Math.sqrt(average(residual.map((v) => v * v)));
        return { rate, curve, residual, rmse };
      };
      const one = fit(
          (x) => -Math.log1p(-x),
          (v) => -Math.expm1(-v),
        ),
        two = fit(
          (x) => x / (1 - x),
          (v) => v / (1 + v),
        );
      vals = [one.rate, two.rate, Math.min(one.rmse, two.rmse)];
      head.push("Orde 1 (%)", "Residu 1 (poin %)", "Orde 2 (%)", "Residu 2 (poin %)");
      rows = r.map(([t, x], i) => [
        t,
        x,
        one.curve[i][1],
        one.residual[i],
        two.curve[i][1],
        two.residual[i],
      ]);
      pts = r;
      lines = [
        { label: "Orde 1", pts: one.curve },
        { label: "Orde 2 efektif", pts: two.curve },
      ];
      traces = [
        `Σ[t × −ln(1−X)] / ${f(ss)}`,
        `Σ[t × X/(1−X)] / ${f(ss)}`,
        `RMSE orde 1 = ${f(one.rmse)} · orde 2 = ${f(two.rmse)} poin %`,
      ];
      method = `Suhu ${f(a)} °C. Regresi melalui titik asal dengan X dalam fraksi. Model 1 memakai −ln(1−X) = k₁t dan model 2 memakai X/(1−X) = k₂,ef t. k₂,ef mencakup konsentrasi awal. RMSE dihitung kembali pada skala konversi.`;
      interpretation =
        (Math.abs(one.rmse - two.rmse) < 0.5
          ? "Selisih RMSE di bawah 0,5 poin persentase. Kedua model perlu ditinjau. Ambang ini hanya panduan visual."
          : `Galat terkecil pada model ${one.rmse < two.rmse ? "orde 1" : "orde 2 efektif"}.`) +
        " Periksa residu dan ketidakpastian. Kecocokan kurva belum membuktikan mekanisme reaksi.";
      break;
    }
    case "arrhenius": {
      r.forEach(([T, k], i) =>
        onRow(T > -273.15 && k > 0, i, "Suhu harus di atas nol mutlak dan k harus positif."),
      );
      validWhen(
        new Set(r.map((x) => x[0])).size >= 3,
        "Diperlukan setidaknya tiga suhu berbeda.",
      );
      const xy = r.map(([t, k]) => [1000 / (t + 273.15), Math.log(k)]);
      const { predict, slope, r2, intercept, residual } = fitLine(xy);
      pts = xy.slice().sort((u, v) => u[0] - v[0]);
      lines = [
        { label: "Regresi Arrhenius", pts: [pts[0], pts.at(-1)].map(([x]) => [x, predict(x)]) },
      ];
      vals = [-slope * 8.314462618, r2, intercept];
      head.push("1.000/T", "ln k", "Prediksi ln k", "Residu");
      rows = r.map((row, i) => [...row, ...xy[i], predict(xy[i][0]), residual[i]]);
      traces = [
        `−(${f(slope)}) × 8,314462618`,
        "1 − Σ residu² / Σ(ln k − rerata)²",
        `Intersep regresi = ${f(intercept)}`,
      ];
      method = `ln k = ln A − Ea/(RT). Regresi terhadap 1.000/T dalam K⁻¹, T = °C + 273,15. Rentang ${f(Math.min(...r.map((x) => x[0])))} hingga ${f(Math.max(...r.map((x) => x[0])))} °C. R = 8,314462618 J/(mol K).`;
      interpretation =
        (slope >= 0 ? "Ea semu tidak positif. Periksa model dan satuan. " : "") +
        "Bandingkan residu terhadap suhu. Bila terdapat pola melengkung, periksa rentang suhu terpisah dan kemungkinan perubahan mekanisme.";
      break;
    }
  }
  validWhen(
    vals.every((v) => v === null || Number.isFinite(v)) &&
      rows.flat().every((v) => typeof v !== "number" || Number.isFinite(v)),
    "Hasil di luar jangkauan angka. Periksa satuan masukan.",
  );
  return {
    head,
    rows,
    pts,
    vals,
    traces,
    method,
    insight: () => interpretation,
    interpretation,
    additional,
    lines,
    markers,
  };
}

// Strain in the engineering curve is in percent. A slope in MPa per
// percentage point becomes GPa when divided by 10.
function tensileProperties(pts, first, last) {
  const missing = (reason) => ({ modulus: null, yieldStress: null, reason });
  if (
    !Number.isInteger(first) ||
    !Number.isInteger(last) ||
    first < 1 ||
    last > pts.length ||
    last - first < 2
  )
    return missing("Pilih minimal tiga titik berurutan pada bagian elastis.");
  const range = pts.slice(first - 1, last);
  if (range.some(([x, y], i) => i && (x <= range[i - 1][0] || y <= range[i - 1][1])))
    return missing("Gunakan rentang elastis yang naik tanpa duplikasi.");
  const { slope, intercept, predict, r2 } = fitLine(range);
  if (slope <= 0 || r2 < 0.99)
    return missing("Rentang belum cukup linear (R² < 0,99). Periksa titik elastis.");
  const shifted = (x) => predict(x - 0.2);
  const modulus = slope / 10;
  const props = {
    modulus,
    slope,
    intercept,
    r2,
    yieldStress: null,
    reason: "Kurva belum memotong garis offset 0,2% dalam rentang pengukuran.",
  };
  for (let i = last; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1],
      [x1, y1] = pts[i],
      d0 = y0 - shifted(x0),
      d1 = y1 - shifted(x1);
    if (d0 > 0 && d1 <= 0) {
      const ratio = d0 / (d0 - d1),
        yieldStrain = x0 + ratio * (x1 - x0),
        yieldStress = y0 + ratio * (y1 - y0);
      if (yieldStress < 0) break;
      return {
        ...props,
        yieldStrain,
        yieldStress,
        reason: "",
        offset: [
          [0.2, intercept],
          [yieldStrain, yieldStress],
        ],
      };
    }
  }
  return props;
}
function comparisonIssue(p, q) {
  if (p.k !== q.k) return "Pilih jenis pengujian yang sama.";
  const normalized = (x) =>
    String(x || "")
      .trim()
      .replace(/\s+/g, " ")
      .toLowerCase();
  const real = (x) => Number(String(x).replace(",", "."));
  const sameParam = (i) => real(p.params[i]) === real(q.params[i]);
  for (const [key, label, , lock] of processCatalog[p.k]?.fields || []) {
    if (
      lock &&
      (!normalized(p.context?.[key]) ||
        normalized(p.context?.[key]) !== normalized(q.context?.[key]))
    )
      return (
        "Samakan dasar perbandingan untuk " +
        label +
        ". Pilih proyek lain atau periksa parameter."
      );
  }
  const m = processCatalog[p.k];
  if (m?.lockParams?.some((i) => !sameParam(i)))
    return "Samakan parameter acuan sebelum membandingkan kedua percobaan.";
  if (
    m?.alignTime &&
    [0, -1].some((i) => real(p.rows.at(i)?.[0]) !== real(q.rows.at(i)?.[0]))
  )
    return "Samakan titik awal dan akhir pengamatan untuk membandingkan ringkasan.";
  if (p.k === "marine") {
    const ids = (item) => item.rows.map(([y,x]) => real(y) + "," + real(x)).sort().join("|");
    if (ids(p) !== ids(q))
      return "Gunakan lokasi ukur yang sama untuk membandingkan kedua peta pelat.";
  }
  if (p.k === "magnetic") {
    const field = (s, i) =>
      (real(s.rows.at(i)?.[0]) * real(s.params[0])) / real(s.params[1]);
    if ([0, -1].some((i) => field(p, i) !== field(q, i)))
      return "Samakan rentang medan H untuk membandingkan permeabilitas.";
  }
  if (p.k === "footprint" && !sameParam(0))
    return "Gunakan faktor emisi jaringan yang sama.";
  if (p.k === "finance" && (![1, 2, 3].every(sameParam) || p.rows.length !== q.rows.length))
    return "Samakan diskonto, skenario harga, tahun dasar dan horizon proyek.";
  if (p.k === "welding" && !sameParam(1)) return "Samakan beban Vickers.";
  if (p.k === "control" && ![0, 1, 2].every(sameParam))
    return "Samakan nilai awal, target dan pita toleransi.";
  if (p.k === "compute" && ![0, 1].every(sameParam))
    return "Gunakan titik dan nilai acuan yang sama.";
  if (p.k === "corrosion") {
    if (
      !normalized(p.conditions) ||
      normalized(p.conditions) !== normalized(q.conditions) ||
      Number(p.params[1].toString().replace(",", ".")) !==
        Number(q.params[1].toString().replace(",", ".")) ||
      Number(String(p.rows.at(-1)[0]).replace(",", ".")) !==
        Number(String(q.rows.at(-1)[0]).replace(",", "."))
    )
      return "Samakan bahan, media dasar, suhu, densitas dan durasi paparan. Catat perlakuan terpisah pada nama proyek.";
  }
  if (p.k === "stats" && p.unit.trim() !== q.unit.trim())
    return "Gunakan satuan ulangan yang sama.";
  if (
    p.k === "stats" &&
    Math.min(...p.rows.map((row) => Number(String(row[0]).replace(",", ".")))) !==
      Math.min(...q.rows.map((row) => Number(String(row[0]).replace(",", "."))))
  )
    return "Samakan nomor kelompok yang diringkas sebelum membandingkan.";
  if (
    p.k === "phase" &&
    (p.origin.trim() !== q.origin.trim() ||
      Number(String(p.params[0]).replace(",", ".")) !==
        Number(String(q.params[0]).replace(",", ".")))
  )
    return "Gunakan sumber diagram dan suhu garis ikat yang sama untuk membandingkan komposisi.";
  if (p.k === "arrhenius" && normalized(p.rateModel) !== normalized(q.rateModel))
    return "Pilih model laju yang sama.";
  if (
    ["heat", "vickers"].includes(p.k) &&
    Number(String(p.params[0]).replace(",", ".")) !==
      Number(String(q.params[0]).replace(",", "."))
  )
    return "Samakan beban uji kekerasan.";
  return "";
}
export {
  experiments,
  experimentParams,
  measureExperiment,
  tensileProperties,
  comparisonIssue,
  fitLine,
  critical95,
};
