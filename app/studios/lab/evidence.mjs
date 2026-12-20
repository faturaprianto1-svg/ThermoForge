import { atRow, requireData, compact, pairsOf, byIndex, increasing } from "./engineering.mjs";

// Reported measurements only. The first four exercises compare published
// outcomes without inferring a biological mechanism or a causal effect.
const evidenceCatalog = {
  water: {
    name: "Beban logam terlarut",
    short: "Beban air",
    course: "Biohidrometalurgi dan Bioremediasi",
    base: "Beban Cu terlarut",
    ask: "Apakah konsentrasi yang lebih rendah berarti massa logam berkurang?",
    tip: "Gunakan pasangan volume dan konsentrasi dari laporan yang sama. Tiap baris mewakili bagian terpisah dari periode yang ditinjau. Jangan menjumlahkan pengukuran berulang pada air yang sama.",
    fields: [
      ["element", "Unsur dan fraksi", "Cu terlarut", true],
      ["basis", "Batas sistem dan periode", "Dua aliran terpisah · satu hari", true],
    ],
    cols: [
      "Volume masuk (L)",
      "Kadar masuk (mg/L)",
      "Volume keluar (L)",
      "Kadar keluar (mg/L)",
    ],
    rows: [
      [100, 5, 100, 2],
      [50, 10, 100, 5],
    ],
    ref: [
      [100, 5, 100, 3],
      [50, 10, 50, 6],
    ],
    metrics: [
      ["Penurunan beban", "%"],
      ["Beban masuk", "mg"],
      ["Beban keluar", "mg"],
    ],
    axis: ["Pasangan", "Beban logam (mg)"],
    series: "Masuk",
    discrete: true,
    solve: waterBalance,
  },
  pitting: {
    name: "Faktor sumuran",
    short: "Sumuran",
    course: "Biokorosi dan Biodeteriorasi",
    base: "Kupon dengan sumuran",
    ask: "Apakah kehilangan massa rata-rata menggambarkan kedalaman sumuran terbesar?",
    tip: "Gunakan hasil satu laporan untuk kupon sejenis. Kedalaman maksimum harus berasal dari pengukuran terhadap permukaan awal. Masukkan kehilangan massa bersih setiap kupon.",
    fields: [["basis", "Material, lingkungan dan durasi", "Baja · media air · 30 hari", true]],
    params: [["Densitas kupon (g/cm³)", 7.8]],
    lockParams: [0],
    cols: ["Hilang (mg)", "Luas (cm²)", "Sumuran terdalam (µm)"],
    rows: [
      [78, 10, 35],
      [156, 10, 55],
      [117, 10, 60],
    ],
    ref: [
      [78, 10, 25],
      [156, 10, 40],
      [117, 10, 45],
    ],
    metrics: [
      ["Faktor tertinggi", "×"],
      ["Sumuran terdalam", "µm"],
      ["Penetrasi setara", "µm"],
    ],
    axis: ["Kupon", "Kedalaman (µm)"],
    series: "Terdalam",
    discrete: true,
    scatter: true,
    solve: pitDepth,
  },
  fractions: {
    name: "Distribusi unsur",
    short: "Distribusi",
    course: "Biometalurgi",
    base: "Inventaris unsur Cu",
    ask: "Berapa bagian unsur yang ditemukan kembali di setiap fraksi laporan?",
    tip: "Masukkan massa satu unsur pada fraksi yang saling terpisah. Satu baris untuk satu neraca independen. Isi nol hanya untuk massa nol yang dilaporkan. Jangan memasukkan massa total sampel sebagai massa unsur.",
    fields: [
      ["metal", "Unsur dan basis pelaporan", "Cu · massa unsur", true],
      ["basis", "Cakupan fraksi", "Cairan, residu dan fraksi lain terukur", true],
    ],
    cols: ["Awal (mg)", "Terlarut (mg)", "Residu (mg)", "Lain (mg)"],
    rows: [
      [100, 60, 34, 6],
      [150, 90, 48, 9],
    ],
    ref: [
      [100, 55, 38, 7],
      [150, 85, 55, 10],
    ],
    metrics: [
      ["Terlarut", "%"],
      ["Tercatat", "%"],
      ["Selisih unsur", "mg"],
    ],
    axis: ["Neraca", "Unsur tercatat (%)"],
    discrete: true,
    solve: elementLedger,
  },
  selectivity: {
    name: "Selektivitas bioflotasi",
    short: "Bioflotasi",
    course: "Bioflotasi",
    base: "Pemisahan dua mineral",
    ask: "Apakah kenaikan perolehan mineral target juga membawa lebih banyak pengotor?",
    tip: "Gunakan hasil terbitan dengan umpan kering yang sama per percobaan. Kadar harus menyatakan fraksi massa mineral target. Model dua komponen menganggap sisanya sebagai mineral pengotor.",
    fields: [
      ["basis", "Mineral target dan pengotor", "Kalkopirit dan kuarsa · basis kering", true],
    ],
    params: [
      ["Umpan kering (g)", 100],
      ["Mineral target dalam umpan (%)", 20, 1e-9, 100],
    ],
    lockParams: [0, 1],
    cols: ["Konsentrat (g)", "Mineral target (%)"],
    rows: [
      [20, 70],
      [24, 65],
      [28, 60],
    ],
    ref: [
      [22, 60],
      [25, 56],
      [30, 52],
    ],
    metrics: [
      ["Selisih terbesar", "poin %"],
      ["Perolehan target", "%"],
      ["Perolehan pengotor", "%"],
    ],
    axis: ["Percobaan", "Perolehan (%)"],
    series: "Target",
    discrete: true,
    solve: flotationGap,
  },
  sharing: {
    name: "Pembagian beban",
    short: "Beban",
    course: "Biomaterial",
    base: "Dua batang sejajar",
    ask: "Berapa bagian gaya yang dipikul pelat ketika kekakuannya berubah?",
    tip: "Model pendidikan dua batang sejajar, panjang awal sama dan ujung terikat kaku. Satu baris untuk setiap pelat uji. Gunakan modulus arah aksial dan luas bersih.",
    fields: [
      [
        "basis",
        "Arah beban dan model tumpuan",
        "Aksial · elastis linier · regangan sama",
        true,
      ],
    ],
    params: [
      ["Gaya total (N)", 1000],
      ["E penopang (GPa)", 20],
      ["Luas penopang (mm²)", 100],
    ],
    lockParams: [0, 1, 2],
    cols: ["E pelat (GPa)", "Luas pelat (mm²)"],
    rows: [
      [50, 20],
      [100, 20],
      [150, 20],
    ],
    ref: [
      [50, 10],
      [100, 10],
      [150, 10],
    ],
    metrics: [
      ["Bagian pelat akhir", "%"],
      ["Gaya pelat", "N"],
      ["Gaya penopang", "N"],
    ],
    axis: ["Spesimen", "Gaya (N)"],
    series: "Pelat",
    discrete: true,
    solve: loadSharing,
  },
  diversity: {
    name: "Keragaman jenis",
    short: "Keragaman",
    course: "Biologi",
    base: "Inventaris pohon",
    ask: "Bagaimana dominasi satu jenis mengubah keragaman pada jumlah individu yang sama?",
    tip: "Gunakan jumlah individu dari inventaris vegetasi. Satu kode bilangan bulat unik untuk tiap jenis. Jumlah nol berarti tidak teramati. Pakai kunci kode dan luas pengamatan yang sama saat membandingkan.",
    fields: [
      ["basis", "Luas dan cakupan inventaris", "Pohon · petak 100 m²", true],
      [
        "key",
        "Kunci jenis atau rujukan kode",
        "1 jati · 2 mahoni · 3 trembesi · 4 akasia",
        true,
      ],
    ],
    cols: ["Kode jenis", "Individu"],
    rows: [
      [1, 10],
      [2, 10],
      [3, 10],
      [4, 10],
    ],
    ref: [
      [1, 28],
      [2, 4],
      [3, 4],
      [4, 4],
    ],
    metrics: [
      ["Shannon H′", "nat"],
      ["Jenis teramati", "jenis"],
      ["Kemerataan J′", ""],
    ],
    axis: ["Kode jenis", "Proporsi (%)"],
    discrete: true,
    scatter: true,
    solve: treeDiversity,
  },
  wear: {
    name: "Keausan geser",
    short: "Keausan",
    course: "Biomaterial",
    base: "Cakram uji geser",
    ask: "Berapa volume yang hilang per satuan gaya dan jarak geser?",
    tip: "Ikuti satu spesimen pada gaya normal tetap. Mulai dari massa awal pada jarak 0 m. Masukkan jarak kumulatif dan massa tersisa yang dilaporkan. Gunakan densitas spesimen yang aus.",
    fields: [
      [
        "basis",
        "Pasangan kontak, media dan metode",
        "Pin keramik · cakram uji · geser kering",
        true,
      ],
    ],
    params: [
      ["Densitas (g/cm³)", 4.5],
      ["Gaya normal (N)", 10],
    ],
    lockParams: [1],
    alignTime: true,
    min: 2,
    cols: ["Jarak (m)", "Massa (mg)"],
    rows: [
      [0, 2500],
      [100, 2499.55],
      [300, 2498.65],
      [500, 2497.75],
    ],
    ref: [
      [0, 2500],
      [100, 2499.1],
      [300, 2497.3],
      [500, 2495.5],
    ],
    metrics: [
      ["Volume hilang", "mm³"],
      ["Aus spesifik", "mm³/(N·m)"],
      ["Massa hilang", "mg"],
    ],
    axis: ["Jarak (m)", "Volume hilang (mm³)"],
    solve: slidingWear,
  },
  marine: {
    name: "Peta ketebalan pelat",
    short: "Pelat laut",
    course: "Material untuk Maritim",
    base: "Pelat baja maritim",
    ask: "Titik mana yang paling tipis dan di mana penipisan terbesar terjadi?",
    tip: "Bandingkan dua survei ultrasonik pada kisi yang sama. Nomor baris dan kolom mulai dari 1. Abaikan titik yang belum diukur. Masukkan batas galat absolut satu pembacaan dari sumber alat.",
    fields: [["basis", "Pelat, orientasi kisi dan metode", "Pelat A · kiri atas · UT", true]],
    params: [
      ["Jumlah baris", 3, 1, 20],
      ["Jumlah kolom", 4, 1, 20],
      ["Selang survei (bulan)", 12],
      ["Batas galat per bacaan (mm)", 0.05, 0],
    ],
    lockParams: [0, 1, 2, 3],
    cols: ["Baris", "Kolom", "Awal (mm)", "Akhir (mm)"],
    rows: [
      [1, 1, 10, 9.9],
      [1, 2, 10, 9.7],
      [1, 3, 10, 9.8],
      [1, 4, 10, 9.9],
      [2, 1, 10, 9.8],
      [2, 2, 10, 9.1],
      [2, 3, 10, 9.6],
      [2, 4, 10, 9.7],
      [3, 1, 10, 9.9],
      [3, 2, 9.2, 8.9],
      [3, 4, 10, 9.8],
    ],
    ref: [
      [1, 1, 10, 9.9],
      [1, 2, 10, 9.8],
      [1, 3, 10, 9.9],
      [1, 4, 10, 9.9],
      [2, 1, 10, 9.9],
      [2, 2, 10, 9.4],
      [2, 3, 10, 9.7],
      [2, 4, 10, 9.8],
      [3, 1, 10, 9.9],
      [3, 2, 9.2, 9],
      [3, 4, 10, 9.9],
    ],
    metrics: [
      ["Tebal minimum", "mm"],
      ["Susut maksimum", "mm"],
      ["Cakupan", "%"],
    ],
    axis: ["Nomor titik kisi", "Tebal (mm)"],
    series: "Akhir",
    discrete: true,
    scatter: true,
    autoRange: true,
    solve: plateSurvey,
  },
};

for (const m of Object.values(evidenceCatalog)) {
  m.fields.push([
    "record",
    "Sumber data dan nomor tabel atau gambar",
    "Simulasi R5 · " + m.base,
  ]);
  m.release = "R5";
}

// Ratios of totals preserve the mass basis when observations have different sizes.
const columnSum = (rows, j) => rows.reduce((n, row) => n + row[j], 0);
const firstPeak = (rows, j) =>
  rows.reduce((best, row, i) => (row[j] > rows[best][j] ? i : best), 0);
const difference = (a, b) =>
  Math.abs(a - b) <= 8 * Number.EPSILON * Math.max(a, b) ? 0 : a - b;
function waterBalance(r) {
  let dilution = false;
  const rows = r.map(([vin, cin, vout, cout], i) => {
    atRow(
      vin > 0 && vout > 0,
      i,
      "Volume masuk dan keluar harus positif. Periksa pasangan aliran.",
    );
    const a = vin * cin,
      b = vout * cout,
      loss = difference(a, b);
    if (cout < cin && loss <= 0) dilution = true;
    return [...r[i], a, b, loss, a ? (100 * loss) / a : null];
  });
  const a = columnSum(rows, 4),
    b = columnSum(rows, 5);
  requireData(a > 0, "Massa logam masuk total harus positif untuk menghitung persentase.");
  return {
    rows,
    extra: ["Masuk (mg)", "Keluar (mg)", "Selisih (mg)", "Penurunan (%)"],
    pts: byIndex(rows, 4),
    lines: [{ label: "Keluar", pts: byIndex(rows, 5) }],
    vals: [(100 * difference(a, b)) / a, a, b],
    traces: [
      `100 × (${compact(a)} − ${compact(b)}) / ${compact(a)}`,
      `Σ volume masuk × kadar masuk. Pasangan 1 · ${compact(r[0][0])} × ${compact(r[0][1])} mg.`,
      `Σ volume keluar × kadar keluar. Pasangan 1 · ${compact(r[0][2])} × ${compact(r[0][3])} mg.`,
    ],
    method:
      "Massa (mg) = volume (L) × konsentrasi (mg/L). Hitung penurunan terhadap jumlah massa masuk. Persen per pasangan ditahan jika beban masuknya nol.",
    interpretation:
      "Perbedaan beban terlarut dapat mencerminkan perpindahan ke fraksi lain. Angka ini saja tidak menjelaskan mekanismenya.",
    notice: dilution
      ? "Ada konsentrasi yang turun tanpa penurunan massa. Periksa perubahan volume."
      : b > a
        ? "Beban keluar melebihi beban masuk. Periksa cakupan aliran dan satuan."
        : undefined,
  };
}
function pitDepth(r, [rho]) {
  const rows = r.map(([loss, area, depth], i) => {
    atRow(
      loss > 0 && area > 0 && depth > 0,
      i,
      "Massa hilang, luas dan kedalaman harus positif. Faktor memerlukan penetrasi rata-rata terukur.",
    );
    const avg = (10 * loss) / (rho * area);
    atRow(
      difference(depth, avg) >= 0,
      i,
      "Kedalaman maksimum lebih kecil dari penetrasi rata-rata. Periksa satuan dan bidang acuan.",
    );
    return [loss, area, depth, avg, depth / avg];
  });
  const k = firstPeak(rows, 4),
    [loss, area, depth, avg, factor] = rows[k];
  const deepest = firstPeak(rows, 2);
  return {
    rows,
    extra: ["Penetrasi setara (µm)", "Faktor"],
    pts: byIndex(rows, 2),
    lines: [{ label: "Penetrasi setara", pts: byIndex(rows, 3) }],
    vals: [factor, rows[deepest][2], avg],
    traces: [
      `Kupon ${k + 1} · ${compact(depth)} / ${compact(avg)}`,
      `Maksimum seluruh kupon, terukur pada kupon ${deepest + 1}.`,
      `Kupon ${k + 1} · 10 × ${compact(loss)} / (${compact(rho)} × ${compact(area)})`,
    ],
    method: `Penetrasi setara = kehilangan massa / (densitas × luas). Faktor 10 mengubah mg ke g dan cm ke µm. Penetrasi ringkasan merujuk kupon ${k + 1} dengan rasio tertinggi.`,
    interpretation:
      "Faktor menunjukkan seberapa terpusat serangan. Kedalaman terbesar dapat terjadi pada kupon lain. Pola sumuran saja tidak membuktikan penyebab biologis.",
  };
}

function elementLedger(r) {
  let open = 0;
  const rows = r.map(([feed, solution, residue, other], i) => {
    atRow(feed > 0, i, "Massa awal unsur harus positif.");
    const total = solution + residue + other,
      gap = difference(feed, total);
    if (gap !== 0) open++;
    return [...r[i], (100 * solution) / feed, (100 * total) / feed, gap];
  });
  const feed = columnSum(rows, 0),
    liquid = columnSum(rows, 1),
    observed = liquid + columnSum(rows, 2) + columnSum(rows, 3);
  return {
    rows,
    extra: ["Terlarut (%)", "Tercatat (%)", "Selisih (mg)"],
    pts: byIndex(rows, 5),
    lines: [{ label: "Neraca tertutup", pts: rows.map((_, i) => [i + 1, 100]) }],
    vals: [(100 * liquid) / feed, (100 * observed) / feed, difference(feed, observed)],
    traces: [
      `100 × ${compact(liquid)} / ${compact(feed)}`,
      `100 × ${compact(observed)} / ${compact(feed)}`,
      `${compact(feed)} − ${compact(observed)}`,
    ],
    method:
      "Jumlahkan massa unsur terlarut, residu dan fraksi lain. Bagi total yang tercatat dengan total awal. Selisih bertanda positif berarti ada massa yang belum terjelaskan.",
    interpretation:
      "Selisih antarbaris dapat saling meniadakan. Fraksi tanpa data tetap tidak diketahui. Hindari menisbatkan selisih pada satu mekanisme.",
    notice: open
      ? `Neraca terbuka pada ${open} baris. Periksa tumpang tindih fraksi, pembulatan dan ketidakpastian laporan.`
      : undefined,
  };
}

function flotationGap(r, [feed, grade]) {
  requireData(grade < 100, "Umpan harus mengandung mineral target dan pengotor.");
  const target = (feed * grade) / 100,
    gangue = (feed * (100 - grade)) / 100;
  const rows = r.map(([mass, assay], i) => {
    atRow(
      mass > 0 && mass < feed && assay <= 100,
      i,
      "Gunakan massa konsentrat positif di bawah umpan dan kadar maksimal 100%.",
    );
    const a = (mass * assay) / 100,
      b = (mass * (100 - assay)) / 100;
    atRow(
      difference(target, a) >= 0 && difference(gangue, b) >= 0,
      i,
      "Massa target atau pengotor dalam konsentrat melebihi jumlah dalam umpan.",
    );
    const ra = (100 * a) / target,
      rb = (100 * b) / gangue;
    return [mass, assay, a, b, ra, rb, ra - rb];
  });
  const k = firstPeak(rows, 6),
    row = rows[k];
  return {
    rows,
    extra: ["Target (g)", "Pengotor (g)", "Target (%)", "Pengotor (%)", "Selisih (poin %)"],
    pts: byIndex(rows, 4),
    lines: [{ label: "Pengotor", pts: byIndex(rows, 5) }],
    vals: [row[6], row[4], row[5]],
    traces: [
      `${compact(row[4])} − ${compact(row[5])}`,
      `100 × ${compact(row[2])} / ${compact(target)}`,
      `100 × ${compact(row[3])} / ${compact(gangue)}`,
    ],
    method: `Percobaan ${k + 1} memiliki selisih terbesar. Untuk tiap mineral, bagi massanya di konsentrat dengan massanya di umpan. Kurangi perolehan pengotor dari perolehan target.`,
    interpretation:
      "Selisih dalam poin persentase menggambarkan pemisahan dua komponen. Biaya, mutu produk dan penyebab perubahan memerlukan bukti lain.",
    notice:
      row[6] <= 0
        ? "Perolehan target tidak melampaui perolehan pengotor. Periksa identitas mineral dan basis kadar."
        : undefined,
  };
}

function loadSharing(r, [force, modulus, area]) {
  const support = modulus * area;
  const rows = r.map(([e, a], i) => {
    atRow(e > 0 && a > 0, i, "Gunakan modulus dan luas penampang positif.");
    const plate = e * a,
      den = plate + support;
    return [
      e,
      a,
      (100 * plate) / den,
      (force * plate) / den,
      (force * support) / den,
      force / (1000 * den),
    ];
  });
  const [e, a, ratio] = rows.at(-1);
  return {
    rows,
    extra: ["Bagian pelat (%)", "Pelat (N)", "Penopang (N)", "Regangan"],
    pts: byIndex(rows, 3),
    lines: [{ label: "Penopang", pts: byIndex(rows, 4) }],
    vals: rows.at(-1).slice(2, 5),
    traces: [
      `100 × ${compact(e * a)} / (${compact(e * a)} + ${compact(support)})`,
      `${compact(force)} × ${compact(ratio)} / 100`,
      `${compact(force)} × (1 − ${compact(ratio)}/100)`,
    ],
    method:
      "Kekakuan aksial k = EA/L. Karena panjang dan perubahan panjang sama, bagian gaya tiap batang sebanding dengan EA. Ringkasan memakai spesimen terakhir.",
    interpretation:
      "Model elastis ideal mengabaikan slip, geometri sambungan dan pembebanan lentur. Gunakan untuk membahas prinsip mekanika, tanpa menarik kesimpulan klinis.",
  };
}

function treeDiversity(r) {
  const ids = new Set();
  r.forEach(([code, n], i) => {
    atRow(
      Number.isInteger(code) && code > 0 && !ids.has(code),
      i,
      "Gunakan kode jenis bulat positif yang unik.",
    );
    ids.add(code);
    atRow(Number.isInteger(n), i, "Jumlah individu harus bulat.");
  });
  const total = columnSum(r, 1);
  requireData(total > 0, "Masukkan setidaknya satu individu yang teramati.");
  const rows = r.map(([code, count]) => {
    const p = count / total;
    return [code, count, p * 100, p > 0 && p < 1 ? -p * Math.log(p) : 0];
  });
  const species = rows.filter((a) => a[1] > 0).length,
    h = columnSum(rows, 3);
  return {
    rows,
    extra: ["Proporsi (%)", "Kontribusi H′ (nat)"],
    pts: pairsOf(rows, 0, 2),
    vals: [h, species, species > 1 ? Math.min(1, h / Math.log(species)) : null],
    traces: [
      `−Σ pᵢ ln(pᵢ), dengan pᵢ = nᵢ / ${compact(total)}`,
      "Hitung hanya jenis dengan jumlah positif.",
      species > 1
        ? `${compact(h)} / ln(${species})`
        : "ln(1) = 0 sehingga J′ tidak terdefinisi.",
    ],
    method:
      "Gunakan logaritma natural untuk indeks Shannon. Jenis dengan jumlah nol menyumbang nol. Kemerataan Pielou membagi H′ dengan ln(jumlah jenis teramati).",
    interpretation:
      "Bandingkan inventaris dengan cakupan dan upaya pengamatan sepadan. Jenis yang tidak terlihat masih mungkin ada.",
    notice:
      species === 1 ? "Hanya satu jenis teramati. Kemerataan tidak ditampilkan." : undefined,
  };
}

function slidingWear(r, [density, force]) {
  increasing(r);
  requireData(r[0][0] === 0, "Sertakan massa awal pada jarak 0 m.");
  const start = r[0][1];
  const rows = r.map(([distance, mass], i) => {
    atRow(
      mass > 0 && mass <= start,
      i,
      "Massa harus positif dan tidak melebihi massa awal. Periksa kemungkinan transfer material.",
    );
    const loss = start - mass,
      v = loss / density;
    return [distance, mass, loss, v, distance ? v / (force * distance) : null];
  });
  const [length, mass, loss, v, k] = rows.at(-1);
  return {
    rows,
    extra: ["Hilang (mg)", "Volume (mm³)", "Aus (mm³/(N·m))"],
    pts: pairsOf(rows, 0, 3),
    vals: [v, k, loss],
    traces: [
      `${compact(loss)} / ${compact(density)}`,
      `${compact(v)} / (${compact(force)} × ${compact(length)})`,
      `${compact(start)} − ${compact(mass)}`,
    ],
    method:
      "Selisih massa kumulatif (mg) dibagi densitas (g/cm³) menghasilkan volume (mm³). Aus spesifik = volume / (gaya normal × jarak). Pada jarak nol nilainya belum tersedia.",
    interpretation:
      "Berlaku untuk kondisi kontak yang dilaporkan. Perpindahan material, endapan dan ketelitian timbangan dapat mengubah massa. Data ini tidak memprediksi masa pakai implan.",
    notice: r.some((v, i) => i && v[1] > r[i - 1][1])
      ? "Massa naik di antara dua bacaan. Tinjau catatan pengukuran."
      : undefined,
  };
}

function plateSurvey(r, [height, width, months, error]) {
  requireData(
    Number.isInteger(height) && Number.isInteger(width),
    "Dimensi kisi harus bilangan bulat.",
  );
  const used = new Set();
  let gains = 0,
    uncertain = 0;
  const rows = r.map(([y, x, before, after], i) => {
    atRow(
      Number.isInteger(y) &&
        y >= 1 &&
        y <= height &&
        Number.isInteger(x) &&
        x >= 1 &&
        x <= width,
      i,
      "Koordinat harus bulat di dalam kisi. Periksa nomor baris dan kolom.",
    );
    const point = (y - 1) * width + x;
    atRow(!used.has(point), i, "Titik ini sudah ada. Cocokkan satu pasang bacaan per lokasi.");
    used.add(point);
    atRow(before > 0 && after > 0, i, "Gunakan ketebalan positif. Lewati lokasi tanpa data.");
    const delta = difference(before, after);
    // The subtraction of two large readings sets the scale of rounding error.
    const tolerance = 8 * Number.EPSILON * Math.max(before, after);
    const ambiguous = Math.abs(delta) <= 2 * error + tolerance;
    if (ambiguous) uncertain++;
    else if (delta < 0) gains++;
    return [
      y,
      x,
      before,
      after,
      point,
      delta,
      (delta * 12) / months,
      ambiguous ? "Dalam batas galat" : delta < 0 ? "Tebal bertambah" : "Menipis",
    ];
  });
  const thinnest = rows.reduce((s, row) => (row[3] < s[3] ? row : s));
  const peak = rows[firstPeak(rows, 5)];
  const count = height * width;
  const sorted = [...rows].sort((a, b) => a[4] - b[4]);
  const notes = [
    rows.length < count
      ? `${count - rows.length} titik tanpa data. Tidak ada interpolasi.`
      : "",
    uncertain
      ? `${uncertain} selisih berada dalam batas galat gabungan ±${compact(2 * error)} mm.`
      : "",
    gains ? "Ada pertambahan tebal di luar batas galat. Periksa posisi dan kalibrasi." : "",
  ];
  return {
    rows,
    extra: ["Titik", "Susut (mm)", "Δ per tahun (mm/tahun)", "Pembacaan"],
    pts: pairsOf(sorted, 4, 3),
    lines: [{ label: "Awal", pts: pairsOf(sorted, 4, 2) }],
    vals: [thinnest[3], Math.max(0, peak[5]), (100 * rows.length) / count],
    traces: [
      `Bacaan akhir terkecil · baris ${thinnest[0]}, kolom ${thinnest[1]}.`,
      peak[5] > 0
        ? `Baris ${peak[0]}, kolom ${peak[1]} · ${compact(peak[2])} − ${compact(peak[3])}`
        : "Tidak ada penurunan tebal terukur.",
      `100 × ${rows.length} / (${height} × ${width})`,
    ],
    method:
      "Susut = tebal awal − akhir. Selisih tahunan = susut × 12 / selang bulan. Batas galat terburuk dua bacaan adalah jumlah kedua batas absolut. Titik dinomori dari kiri ke kanan lalu ke bawah.",
    interpretation:
      "Perubahan tebal terukur belum memastikan mekanisme korosi. Dua survei tidak menentukan umur sisa atau kelayakan operasi. Rujuk pemeriksa yang berwenang.",
    notice: notes.filter(Boolean).join(" "),
  };
}

export { evidenceCatalog };
