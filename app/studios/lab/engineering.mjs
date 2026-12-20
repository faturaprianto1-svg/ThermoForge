// NIST Chemistry WebBook SRD 69, gas-phase Shomate coefficients, Chase (1998).
// Each range starts at the stated kelvin value and ends at the next range or 6000 K.
// Columns: lower limit, A through H. H is the formation enthalpy at 298.15 K.
// Source pages by CAS identifier are linked from README.md and the Lab module.
const gasTable = {
  CO: [
    [298, 25.56759, 6.09613, 4.054656, -2.671301, 0.131021, -118.0089, 227.3665, -110.5271],
    [1300, 35.1507, 1.300095, -0.205921, 0.01355, -3.28278, -127.8375, 231.712, -110.5271],
  ],
  CO2: [
    [298, 24.99735, 55.18696, -33.69137, 7.948387, -0.136638, -403.6075, 228.2431, -393.5224],
    [1200, 58.16639, 2.720074, -0.492289, 0.038844, -6.447293, -425.9186, 263.6125, -393.5224],
  ],
  H2: [
    [298, 33.066178, -11.363417, 11.432816, -2.772874, -0.158558, -9.980797, 172.707974, 0.0],
    [1000, 18.563083, 12.257357, -2.859786, 0.268238, 1.97799, -1.147438, 156.288133, 0.0],
    [2500, 43.41356, -4.293079, 1.272428, -0.096876, -20.533862, -38.515158, 162.081354, 0.0],
  ],
  H2O: [
    [500, 30.092, 6.832514, 6.793435, -2.53448, 0.082139, -250.881, 223.3967, -241.8264],
    [1700, 41.96426, 8.622053, -1.49978, 0.098119, -11.15764, -272.1797, 219.7809, -241.8264],
  ],
  O2: [
    [100, 31.32234, -20.23531, 57.86644, -36.50624, -0.007374, -8.903471, 246.7945, 0.0],
    [700, 30.03235, 8.772972, -3.988133, 0.788313, -0.741599, -11.32468, 236.1663, 0.0],
    [2000, 20.91111, 10.72071, -2.020498, 0.146449, 9.245722, 5.337651, 237.6185, 0.0],
  ],
};

function gasState(key, T) {
  if (!(T >= 500 && T <= 6000))
    throw new RangeError("Gunakan rentang bersama gas 500–6.000 K.");
  const [, A, B, C, D, E, F, G] = gasTable[key].findLast((row) => row[0] <= T);
  const t = T / 1000;
  // Integrated sensible heat plus ΔHf°298, so H cancels from the Shomate increment.
  return {
    h: A * t + (B * t ** 2) / 2 + (C * t ** 3) / 3 + (D * t ** 4) / 4 - E / t + F,
    s: A * Math.log(t) + B * t + (C * t ** 2) / 2 + (D * t ** 3) / 3 - E / (2 * t ** 2) + G,
  };
}
function oxidation(T, fuel, product) {
  const a = gasState(fuel, T),
    b = gasState(product, T),
    o = gasState("O2", T);
  const h = 2 * (b.h - a.h) - o.h,
    s = 2 * (b.s - a.s) - o.s;
  return [h, s, h - (T * s) / 1000];
}

const totalOf = (rows, col) => rows.reduce((s, row) => s + row[col], 0);
const byIndex = (rows, col) => rows.map((row, i) => [i + 1, row[col]]);
const pairsOf = (rows, x, y) => rows.map((row) => [row[x], row[y]]);
const compact = (v) => v.toLocaleString("id-ID", { maximumSignificantDigits: 7 });
function requireData(ok, reason) {
  if (!ok) throw new RangeError(reason);
}
function atRow(ok, i, reason) {
  requireData(ok, `Baris ${i + 1} · ${reason}`);
}
function fitLine(pts) {
  const average = (a) => a.reduce((s, x) => s + x, 0) / a.length;
  const x = average(pts.map((r) => r[0])),
    y = average(pts.map((r) => r[1]));
  const sum = (f) => pts.reduce((s, r) => s + f(...r), 0);
  const xx = sum((a) => (a - x) ** 2),
    yy = sum((a, b) => (b - y) ** 2);
  requireData(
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
function increasing(r) {
  r.forEach(([x], i) =>
    atRow(!i || x > r[i - 1][0], i, "Kolom pertama harus meningkat tanpa duplikasi."),
  );
}
function summary(head, rows, title = "Ringkasan") {
  return { title, head, rows };
}
const education =
  "Hasil ini untuk pembelajaran. Kelayakan operasi memerlukan pemeriksaan profesional dan SOP setempat.";
function network(r) {
  const nodes = new Map();
  let feed = 0,
    product = 0,
    waste = 0,
    energy = 0,
    cost = 0;
  const node = (id) => {
    if (!nodes.has(id))
      nodes.set(id, { input: 0, output: 0, inMetal: 0, outMetal: 0, next: [], prev: [] });
    return nodes.get(id);
  };
  const rows = r.map(([from, to, mass, grade, power, usd], i) => {
    atRow(
      Number.isInteger(from) &&
        from < 99 &&
        Number.isInteger(to) &&
        to <= 99 &&
        from !== to &&
        !(from === 0 && to === 99),
      i,
      "Periksa kode unit asal dan tujuan.",
    );
    atRow(mass > 0 && grade <= 100, i, "Massa harus positif dan kadar maksimal 100%.");
    const contained = (mass * grade) / 100;
    energy += power;
    cost += usd;
    if (from === 0) feed += mass;
    else {
      const n = node(from);
      n.output += mass;
      n.outMetal += contained;
      n.next.push(to);
    }
    if (to === 0) product += mass;
    else if (to === 99) waste += mass;
    else {
      const n = node(to);
      n.input += mass;
      n.inMetal += contained;
      n.prev.push(from);
    }
    return [...r[i], contained];
  });
  requireData(feed > 0 && product > 0, "Hubungkan umpan dari 0 hingga produk ke 0.");
  // Both walks also allow recirculation. Exclude islands with no feed or outlet.
  const reachable = (dir, exits) => {
    const visited = new Set(exits);
    let changed = true;
    while (changed) {
      changed = false;
      for (const [id, n] of nodes)
        if (!visited.has(id) && n[dir].some((x) => visited.has(x))) {
          visited.add(id);
          changed = true;
        }
    }
    return visited;
  };
  const incoming = reachable("prev", [0]),
    outgoing = reachable("next", [0, 99]);
  const clean = (v) => (Math.abs(v) < 1e-9 ? 0 : v);
  const balances = [...nodes]
    .sort(([a], [b]) => a - b)
    .map(([id, n]) => {
      requireData(
        incoming.has(id) && outgoing.has(id),
        `Unit ${id} belum terhubung dari umpan ke keluaran. Periksa arah aliran.`,
      );
      return [
        id,
        n.input,
        n.output,
        clean(n.input - n.output),
        n.inMetal,
        n.outMetal,
        clean(n.inMetal - n.outMetal),
      ];
    });
  const open = balances.filter((x) => x[3] || x[6]);
  return {
    extra: ["Unsur (t)"],
    rows,
    pts: pairsOf(balances, 0, 6),
    vals: [energy / product, cost / product, Math.max(...balances.map((x) => Math.abs(x[6])))],
    additional: summary(
      [
        "Unit",
        "Masuk (t)",
        "Keluar (t)",
        "Δ massa (t)",
        "Unsur masuk (t)",
        "Unsur keluar (t)",
        "Δ unsur (t)",
      ],
      balances,
      "Neraca per unit",
    ),
    traces: [
      `${compact(energy)} kWh / ${compact(product)} t produk`,
      `${compact(cost)} USD / ${compact(product)} t produk`,
      "Maksimum nilai mutlak unsur masuk dikurangi unsur keluar per unit.",
    ],
    method:
      "Aliran internal dihitung sebagai keluaran unit asal dan masukan unit tujuan. Massa unsur = massa kering × kadar / 100. Normalisasi terhadap produk ke 0.",
    interpretation: `Umpan ${compact(feed)} t, produk ${compact(product)} t dan residu ${compact(waste)} t. Selisih positif berarti ada keluaran yang belum tercatat atau akumulasi.`,
    notice: open.length
      ? `Neraca terbuka di unit ${open.map((x) => x[0]).join(", ")}. Periksa massa dan kadar sebelum memakai intensitas per ton.`
      : "",
  };
}
function firing(r) {
  const release = gasTable.CO[0][8] - gasTable.CO2[0][8];
  const rows = r.map(([co, o2, co2, left, heat, load, product], i) => {
    atRow(
      co > 0 && product > 0 && co2 <= co && co2 <= 2 * o2 && left <= o2,
      i,
      "Periksa CO, O₂, jumlah CO₂ yang mungkin dan massa produk.",
    );
    const net = heat + co2 * release - load;
    return [
      ...r[i],
      co / 2,
      co2 * release,
      net,
      co - co2,
      co + 2 * o2 - 2 * co2 - 2 * left,
      net / product,
    ];
  });
  const mass = totalOf(r, 6);
  return {
    rows,
    extra: [
      "O₂ perlu (kmol)",
      "Dilepas (MJ)",
      "Saldo (MJ)",
      "ΔC (kmol)",
      "ΔO (kmol)",
      "Saldo (MJ/t)",
    ],
    pts: byIndex(rows, 12),
    vals: [totalOf(rows, 7), totalOf(rows, 8), totalOf(rows, 9) / mass],
    traces: [
      "Σ CO masuk / 2",
      `Σ CO₂ keluar × ${compact(release)} MJ/kmol`,
      `Σ (panas tambahan + dilepas − beban) / ${compact(mass)} t`,
    ],
    method:
      "2 CO(g) + O₂(g) → 2 CO₂(g). Acuan NIST pada 298,15 K dan 1 bar. ΔH°f CO = −110,5271 dan CO₂ = −393,5224 kJ/mol. Residu C dan O dihitung dalam kmol atom masuk dikurangi keluar.",
    interpretation:
      "Kebutuhan O₂ mengacu pada oksidasi lengkap umpan. Panas yang dilepas memakai CO₂ tercatat. Saldo negatif menandai defisit pada batas yang dipilih. " +
      education,
    notice: rows.some((x) => Math.abs(x[10]) > 1e-8 || Math.abs(x[11]) > 1e-8)
      ? "Neraca atom terbuka. Periksa gas yang belum terukur sebelum menafsirkan panas."
      : "",
  };
}
function freeEnergy(r) {
  increasing(r);
  const rows = r.map(([t]) => [t, ...oxidation(t, "CO", "CO2"), ...oxidation(t, "H2", "H2O")]);
  const [t, h, s, g, h2, s2, g2] = rows.at(-1);
  const eq = (h, s) => `${compact(h)} − ${compact(t)} × (${compact(s)}) / 1.000`;
  return {
    rows,
    extra: [
      "ΔH° CO (kJ)",
      "ΔS° CO (J/K)",
      "ΔG° CO (kJ)",
      "ΔH° H₂ (kJ)",
      "ΔS° H₂ (J/K)",
      "ΔG° H₂ (kJ)",
    ],
    pts: pairsOf(rows, 0, 3),
    lines: [{ label: "Oksidasi H₂", pts: pairsOf(rows, 0, 6) }],
    vals: [g, g2, g - g2],
    traces: [eq(h, s), eq(h2, s2), "ΔG° oksidasi CO − ΔG° oksidasi H₂ pada suhu terakhir."],
    method:
      "2 CO + O₂ → 2 CO₂ dan 2 H₂ + O₂ → 2 H₂O. Gas ideal per mol O₂ pada 1 bar. ΔG° = ΔH° − TΔS°. Koefisien Shomate NIST SRD 69 (Chase, 1998), acuan entalpi pembentukan 298,15 K.",
    interpretation:
      "Garis utama untuk oksidasi CO. Bandingkan ΔG° hanya pada suhu yang sama, dalam 500–6.000 K. Komposisi gas nyata, perubahan fasa dan laju reaksi memerlukan data lain.",
  };
}
function proximate(r) {
  const rows = r.map(([w, a, v], i) => {
    const fc = 100 - w - a - v,
      dry = 100 - w,
      daf = dry - a;
    atRow(
      fc >= -1e-9 && daf > 0,
      i,
      "Jumlah fraksi melebihi 100% atau basis bebas air dan abu kosong.",
    );
    return [
      ...r[i],
      Math.max(0, fc),
      (100 * a) / dry,
      (100 * v) / dry,
      (100 * Math.max(0, fc)) / dry,
      (100 * v) / daf,
      (100 * Math.max(0, fc)) / daf,
    ];
  });
  return {
    rows,
    extra: [
      "FC ar (%)",
      "Abu kering (%)",
      "ZT kering (%)",
      "FC kering (%)",
      "ZT daf (%)",
      "FC daf (%)",
    ],
    pts: byIndex(rows, 3),
    lines: [
      { label: "Kering", pts: byIndex(rows, 6) },
      { label: "Bebas air dan abu", pts: byIndex(rows, 8) },
    ],
    vals: [3, 6, 8].map((j) => totalOf(rows, j) / rows.length),
    traces: [
      "100 − air − abu − zat terbang",
      "100 × FC ar / (100 − air)",
      "100 × FC ar / (100 − air − abu)",
    ],
    method:
      "Hitung karbon tetap (FC) per contoh, lalu rerata aritmetika setiap basis. ZT adalah zat terbang. Kurva utama memakai basis diterima.",
    interpretation:
      "Perbedaan nilai FC antar basis berasal dari perubahan penyebut. FC adalah hasil analisis proksimat dan berbeda dari kadar unsur karbon.",
  };
}
function pipeFlow(r, [diam, L, rho, mu]) {
  increasing(r);
  const d = diam / 1000;
  const rows = r.map(([v], i) => {
    atRow(v > 0, i, "Gunakan kecepatan positif.");
    const re = (rho * v * d) / (mu / 1000),
      lam = re < 2300,
      transition = re < 4000;
    const f = lam ? 64 / re : !transition && re <= 1e5 ? 0.3164 / re ** 0.25 : null;
    return [
      v,
      re,
      lam ? "Laminar" : transition ? "Transisi" : "Turbulen",
      f ?? "Tidak dihitung",
      f === null ? "Tidak dihitung" : (((f * L) / d) * rho * v * v) / 2,
    ];
  });
  const [, re, , f, dp] = rows.at(-1);
  return {
    rows,
    extra: ["Re", "Rezim", "f Darcy", "Δp (Pa)"],
    pts: pairsOf(rows, 0, 1),
    vals: [re, typeof f === "number" ? f : null, typeof dp === "number" ? dp : null],
    traces: [
      "Re = ρ v D / μ dengan D dalam m dan μ dalam Pa·s",
      "Laminar 64/Re atau Blasius 0,3164/Re⁰·²⁵",
      "Δp = f (L/D) ρv²/2",
    ],
    method:
      "Darcy–Weisbach pada pipa halus, tanpa rugi lokal. Laminar Re < 2.300, transisi 2.300 hingga di bawah 4.000, turbulen mulai 4.000. Blasius dibatasi hingga 100.000.",
    interpretation:
      "Periksa panjang masuk, kekasaran dan suhu fluida sebelum menerapkan korelasi.",
    notice: rows.some((x) => typeof x[3] !== "number")
      ? "Lab tidak menghitung faktor gesek dan Δp untuk aliran transisi atau nilai Re di luar batas korelasi."
      : "",
  };
}
function heatTransfer(r, [lc, k, rho, cp, start, ambient, thick, h]) {
  increasing(r);
  const bi = (h * (lc / 1000)) / k,
    tau = (rho * cp * lc) / 1000 / h;
  const rows = r.map(([time, T], i) => {
    atRow(T > -273.15, i, "Suhu harus di atas nol mutlak.");
    const ideal = ambient + (start - ambient) * Math.exp(-time / tau);
    return [time, T, bi < 0.1 ? ideal : "Tidak dihitung", bi < 0.1 ? T - ideal : "Tidak dihitung"];
  });
  const flux = (start - ambient) / (thick / 1000 / k + 1 / h);
  return {
    rows,
    extra: ["Model (°C)", "Residu (°C)"],
    pts: r,
    lines: bi < 0.1 ? [{ label: "Model transien", pts: pairsOf(rows, 0, 2) }] : [],
    vals: [bi, bi < 0.1 ? rows.at(-1)[2] : null, flux],
    traces: [
      "h × (V/A) / k dalam SI",
      `T∞ + (T₀ − T∞) exp(−t/τ), τ = ${compact(tau)} s`,
      "(T₀ − T∞)/(tebal/k + 1/h)",
    ],
    method:
      "Transien pada h dan sifat konstan tanpa radiasi, hanya untuk Bi < 0,1. Sebagai kasus terpisah, fluks tunak 1D menganggap satu muka tetap pada T₀ dan muka lain mengalami konveksi.",
    interpretation:
      "Residu = terukur − model. Model tunak tidak mewakili fluks sesaat pada kurva pendinginan.",
    notice:
      bi >= 0.1
        ? "Bi ≥ 0,1. Gradien internal dapat berarti. Prediksi suhu seragam ditahan."
        : "",
  };
}
function response(r, [start, target, pct]) {
  increasing(r);
  const step = target - start,
    range = (Math.abs(step) * pct) / 100;
  requireData(
    step !== 0 && r[0][0] === 0,
    "Target harus berbeda dari kondisi awal dan waktu dimulai pada 0.",
  );
  const rows = r.map(([t, y]) => [
    t,
    y,
    target,
    target - y,
    Math.abs(target - y) <= range ? "Ya" : "Tidak",
  ]);
  const lastOut = rows.findLastIndex((x) => x[4] === "Tidak");
  const settled = rows.length - lastOut - 1 >= 3 ? rows[lastOut + 1][0] : null;
  const overshoot = 100 * Math.max(0, ...r.map(([, y]) => (y - target) / step));
  return {
    rows,
    extra: ["Target", "Galat", "Dalam pita"],
    pts: r,
    lines: [{ label: "Target", pts: pairsOf(rows, 0, 2) }],
    vals: [overshoot, settled, rows.at(-1)[3]],
    traces: [
      "100 × maks(0, (y − target) / (target − awal))",
      `Titik pertama yang bertahan dalam ±${compact(range)} hingga akhir, minimal 3 titik.`,
      "Target − pembacaan terakhir",
    ],
    method:
      "Masukan langkah naik atau turun. Lonjakan relatif terhadap amplitudo langkah. Pita dihitung dari besar langkah. Waktu tunak mengikuti resolusi pencuplikan.",
    interpretation:
      "Galat akhir hanya mendekati galat tunak bila respons telah stabil. Periksa derau dan jarak antarsampel.",
    notice:
      settled === null
        ? "Waktu tunak belum teramati. Perpanjang rekaman untuk memeriksa kestabilan."
        : "",
  };
}
function interpolate(r, [x, reference]) {
  increasing(r);
  requireData(x >= r[0][0] && x <= r.at(-1)[0], "Nilai x berada di luar tabel.");
  const j = Math.max(
    1,
    r.findIndex((row) => row[0] >= x),
  );
  const [a, b] = r[j - 1],
    [c, d] = r[j];
  const linear = b + ((d - b) * (x - a)) / (c - a);
  const first =
    j === 1
      ? 0
      : j === r.length - 1
        ? j - 2
        : x - r[j - 2][0] <= r[j + 1][0] - x
          ? j - 2
          : j - 1;
  const set = r.slice(first, first + 3);
  const q = set.reduce(
    (sum, [u, v]) =>
      sum + v * set.reduce((p, [z]) => (z === u ? p : (p * (x - z)) / (u - z)), 1),
    0,
  );
  return {
    rows: r,
    pts: r,
    markers: [[x, linear, "Linear"]],
    vals: [linear, q, Math.abs(linear - reference)],
    additional: summary(
      ["Model", "Nilai", "Galat mutlak"],
      [
        ["Linear", linear, Math.abs(linear - reference)],
        ["Kuadrat", q, Math.abs(q - reference)],
      ],
    ),
    traces: [
      `${compact(b)} + (${compact(d)} − ${compact(b)}) × (${compact(x)} − ${compact(a)}) / (${compact(c)} − ${compact(a)})`,
      `Lagrange tiga titik pada baris ${first + 1}–${first + 3}.`,
      "|y linear − y acuan|",
    ],
    method:
      "Interpolasi linear memakai interval yang mengapit x. Lagrange derajat dua menambah titik tetangga terdekat.",
    interpretation:
      "Galat di satu titik tidak menjamin keakuratan di seluruh tabel. Tambah titik di daerah dengan kelengkungan tinggi.",
  };
}

function casting(r, [B]) {
  const rows = r.map(([v, a], i) => {
    atRow(v > 0 && a > 0, i, "Volume dan luas pendingin harus positif.");
    return [v, a, v / a, B * (v / a) ** 2];
  });
  const last = rows.at(-1);
  return {
    rows,
    extra: ["V/A (cm)", "Waktu (min)"],
    pts: byIndex(rows, 3),
    vals: [last[2], last[3], last[3] / rows[0][3]],
    traces: [
      "Volume / luas pendingin",
      `${compact(B)} × (${compact(last[2])})²`,
      "Waktu spesimen terakhir / pertama",
    ],
    method: "Aturan Chvorinov t = B(V/A)² dengan konstanta yang sama untuk seluruh spesimen.",
    interpretation:
      "Modulus geometri lebih besar memperpanjang perkiraan pembekuan. Tidak memprediksi lokasi cacat atau kelayakan cetakan. " +
      education,
  };
}
function deformation(r, [initial, length, tol]) {
  const rows = r.map(([a, l], i) => {
    const previous = i ? r[i - 1][0] : initial;
    atRow(
      a > 0 && a <= previous && l > 0,
      i,
      "Luas tidak boleh bertambah. Luas dan panjang harus positif.",
    );
    return [
      a,
      l,
      100 * (1 - a / previous),
      100 * (1 - a / initial),
      Math.log(initial / a),
      100 * ((a * l) / (initial * length) - 1),
    ];
  });
  const last = rows.at(-1);
  const outside = rows.some((x) => Math.abs(x[5]) > tol + 1e-9);
  return {
    rows,
    extra: ["Per tahap (%)", "Total (%)", "ln(A₀/A)", "ΔV (%)"],
    pts: byIndex(rows, 3),
    vals: [last[3], outside ? null : last[4], last[5]],
    traces: ["100 × (1 − A/A₀)", "ln(A₀/A) jika volume terjaga", "100 × (AL / A₀L₀ − 1)"],
    method:
      "Regangan sejati aksial ditaksir dari reduksi luas pada deformasi homogen tanpa kehilangan volume. Tabel mencantumkan rasio luas logaritmik untuk setiap tahap.",
    interpretation: "Periksa luas dan panjang pada bagian bahan yang sama. " + education,
    notice: outside
      ? "Perubahan volume melewati toleransi. Regangan aksial dari asumsi volume konstan ditahan."
      : "",
  };
}
function arc(r, [eta]) {
  const rows = r.map(([I, U, v, hv], i) => {
    atRow(
      [I, U, v, hv].every((x) => x > 0),
      i,
      "Arus, tegangan, kecepatan dan HV harus positif.",
    );
    const input = (60 * I * U) / (1000 * v);
    return [...r[i], input, eta * input];
  });
  const last = rows.at(-1);
  return {
    rows,
    extra: ["Busur (kJ/mm)", "Masukan (kJ/mm)"],
    pts: pairsOf(rows, 5, 3),
    vals: [last[5], last[4], last[3]],
    traces: [
      `${compact(eta)} × ${compact(last[4])}`,
      "60 × tegangan × arus / (1.000 × kecepatan)",
      "Kekerasan terukur pada baris terakhir.",
    ],
    method:
      "Energi busur per panjang dikalikan efisiensi termal. Untuk sinyal berpulsa gunakan daya rata-rata dari pengukuran serempak.",
    interpretation:
      "Sebaran menunjukkan pengamatan berpasangan. Nilai HV juga bergantung pada bahan dan pendinginan. " +
      education,
  };
}
function coating(r, [density]) {
  const rows = r.map(([before, after, area], i) => {
    atRow(
      area > 0 && before > 0 && after >= before,
      i,
      "Perlu luas dan massa awal positif serta massa akhir minimal sama.",
    );
    const delta = after - before;
    return [...r[i], delta, (1e4 * delta) / area, (1e4 * delta) / area / density];
  });
  const gain = totalOf(rows, 3),
    surface = totalOf(rows, 2);
  return {
    rows,
    extra: ["Δm (g)", "Massa (g/m²)", "Tebal (µm)"],
    pts: byIndex(rows, 5),
    vals: [(1e4 * gain) / surface / density, (1e4 * gain) / surface, gain],
    traces: [
      "10.000 × ΣΔm / (ρ × ΣA)",
      "10.000 × ΣΔm / ΣA",
      "Σ (massa sesudah − massa sebelum)",
    ],
    method:
      "Tebal setara adalah rerata berbobot luas, dengan satu densitas lapisan dalam g/cm³.",
    interpretation:
      "Distribusi ketebalan dan cacat lokal memerlukan pengukuran tambahan. " + education,
  };
}
function ndt(r, params, p) {
  increasing(r);
  const lengths = r.map((x) => x[1]),
    longest = Math.max(...lengths);
  return {
    rows: r,
    pts: pairsOf(r, 0, 1),
    vals: [lengths.filter(Boolean).length, longest, Math.max(...r.map((x) => x[2]))],
    traces: [
      "Jumlah lokasi dengan panjang positif.",
      "Maksimum panjang indikasi yang tercatat.",
      "Maksimum beban yang dicatat.",
    ],
    method:
      "Ringkasan indikasi pemeriksaan tanpa merusak (NDT) per lokasi. Angka nol berarti tidak ada indikasi terukur pada lokasi tersebut.",
    interpretation:
      "Indikasi belum menetapkan jenis cacat atau penyebab kegagalan. Periksa metode, kalibrasi dan dokumentasi asli. " +
      education,
    notice: p.evidence
      ? ""
      : "Foto asli belum terlampir. Lengkapi bukti sebelum menarik kesimpulan.",
  };
}
function cracking(r, [W]) {
  const rows = r.map(([a, sigma], i) => {
    const ratio = (2 * a) / W;
    atRow(a > 0 && ratio <= 0.6, i, "Retak harus positif dan 2a/W tidak melebihi 0,6.");
    const y = 1 / Math.sqrt(Math.cos((Math.PI * a) / W));
    return [a, sigma, ratio, y, y * sigma * Math.sqrt((Math.PI * a) / 1000)];
  });
  const last = rows.at(-1);
  return {
    rows,
    extra: ["2a/W", "Y", "K (MPa√m)"],
    pts: pairsOf(rows, 0, 4),
    vals: [Math.max(...rows.map((x) => x[4])), last[4], last[3]],
    traces: ["Nilai tertinggi dari semua baris.", "Y σ √(πa), a dalam meter", "Y = √sec(πa/W)"],
    method:
      "Pendekatan lebar hingga untuk retak tengah tembus mode I pada pelat panjang. Tegangan memakai luas bruto. Hanya untuk geometri dan rentang yang tercantum.",
    interpretation:
      "Nilai K terapan berbeda dari ketangguhan retak material. Tidak ada klasifikasi aman atau gagal. " +
      education,
  };
}
function splitSample(r, [feed, grade]) {
  const rows = r.map(([keep, discard, g], i) => {
    const prev = i ? r[i - 1][0] : feed,
      prevG = i ? r[i - 1][2] : grade;
    atRow(
      keep > 0 && keep + discard <= prev + 1e-9 && g <= 100,
      i,
      "Periksa jumlah massa keluar dan kadar.",
    );
    atRow(
      keep * g <= prev * prevG + 1e-8,
      i,
      "Unsur tersimpan melebihi unsur masuk tahap ini.",
    );
    return [...r[i], prev, Math.max(0, prev - keep - discard), (100 * keep) / feed, g - grade];
  });
  const last = rows.at(-1);
  return {
    rows,
    extra: ["Masuk (g)", "Hilang (g)", "Retensi total (%)", "Δ kadar (poin %)"],
    pts: byIndex(rows, 0),
    vals: [last[5], totalOf(rows, 4), last[6]],
    traces: [
      "100 × massa akhir / massa awal",
      "Σ (masuk − simpan − sisihkan)",
      "Kadar akhir − kadar awal",
    ],
    method:
      "Pembagian berantai satu lot. Massa yang sengaja dipisahkan dicatat terpisah dari kehilangan tak terlacak.",
    interpretation:
      "Kadar yang mirip belum menjamin keterwakilan. Periksa cara pengambilan, segregasi dan ulangan independen.",
  };
}
function mineralCounts(r) {
  const rows = r.map(([lo, hi, free, bound, target, count], i) => {
    atRow(
      hi > lo && (!i || lo >= r[i - 1][1]),
      i,
      "Kelas harus meningkat dan tidak tumpang tindih.",
    );
    atRow(
      [free, bound, target, count].every(Number.isInteger) &&
        free + bound > 0 &&
        count > 0 &&
        target <= count,
      i,
      "Gunakan cacah bulat dan periksa jumlah butir serta titik.",
    );
    return [...r[i], (lo + hi) / 2, (100 * free) / (free + bound), (100 * target) / count];
  });
  const n = totalOf(r, 2) + totalOf(r, 3);
  return {
    rows,
    extra: ["Tengah (µm)", "Bebas (%)", "Titik (%)"],
    pts: pairsOf(rows, 6, 7),
    vals: [(100 * totalOf(r, 2)) / n, (100 * totalOf(r, 4)) / totalOf(r, 5), n],
    traces: [
      "100 × Σbebas / Σ(bebas + terikat)",
      "100 × Σtitik target / Σtitik total",
      "Σbebas + Σterikat",
    ],
    method:
      "Gabungkan hitungan mentah, dengan bobot menurut banyaknya butir atau titik yang diamati.",
    interpretation:
      "Liberasi menurut jumlah dan fraksi titik berbeda dari kadar massa. Verifikasi identifikasi mineral dengan pengamatan asli.",
  };
}
function inventory(r, [factor]) {
  const rows = r.map(([t, w, e, g, z, c], i) => {
    atRow(t > 0, i, "Tonase produk harus positif.");
    return [...r[i], w / t, e / t, (g + e * factor) / t, z / t, c / t];
  });
  const t = totalOf(r, 0);
  const amounts = [
    totalOf(r, 1),
    totalOf(r, 2),
    totalOf(r, 3) + factor * totalOf(r, 2),
    totalOf(r, 4),
    totalOf(r, 5),
  ];
  const names = ["Air (m³)", "Listrik (kWh)", "Emisi (kg CO₂e)", "Limbah (kg)", "Biaya (USD)"];
  return {
    rows,
    extra: ["m³/t", "kWh/t", "kg CO₂e/t", "kg/t", "USD/t"],
    pts: byIndex(rows, 8),
    vals: amounts.slice(0, 3).map((x) => x / t),
    additional: summary(
      ["Inventaris", "Total", "Per ton produk"],
      names.map((name, i) => [name, amounts[i], amounts[i] / t]),
      "Inventaris berbobot tonase",
    ),
    traces: [
      "Σ air / Σ produk",
      "Σ listrik / Σ produk",
      `(Σ emisi langsung + ${compact(factor)} × Σ listrik) / Σ produk`,
    ],
    method: `Total dibagi ${compact(t)} t produk. Emisi meliputi emisi langsung dan faktor listrik yang dimasukkan. Hindari penghitungan ganda.`,
    interpretation:
      "Bandingkan hanya fungsi produk, cakupan proses, periode dan faktor emisi yang setara. Inventaris ini belum mencakup seluruh daur hidup.",
  };
}
function scrap(r) {
  const rows = r.map(([m, x, t, y, e, c], i) => {
    const raw = (m * x) / 100,
      metal = (t * y) / 100;
    atRow(
      raw > 0 && t > 0 && t <= m && x <= 100 && y <= 100 && metal <= raw + 1e-9,
      i,
      "Periksa basis kering dan konservasi massa serta logam.",
    );
    return [
      ...r[i],
      raw,
      metal,
      (100 * metal) / raw,
      (1000 * Math.max(0, raw - metal)) / t,
      e / t,
      c / t,
    ];
  });
  const t = totalOf(r, 2),
    a = totalOf(rows, 6),
    b = totalOf(rows, 7);
  return {
    rows,
    extra: ["Masuk (t)", "Kembali (t)", "Pulih (%)", "Hilang (kg/t)", "kWh/t", "USD/t"],
    pts: byIndex(rows, 8),
    vals: [(100 * b) / a, (1000 * Math.max(0, a - b)) / t, totalOf(r, 4) / t],
    additional: summary(
      ["Produk (t)", "Massa hilang (t)", "Logam hilang (t)", "Biaya (USD/t)"],
      [[t, totalOf(r, 0) - t, Math.max(0, a - b), totalOf(r, 5) / t]],
    ),
    traces: [
      "100 × Σ logam produk / Σ logam skrap",
      "1.000 × (Σ logam masuk − Σ logam keluar) / Σ produk",
      "Σ listrik / Σ produk",
    ],
    method:
      "Kadar persen massa pada basis kering. Perolehan berbasis logam dan intensitas berdasarkan massa produk.",
    interpretation:
      "Logam yang tidak kembali ke produk dapat berada di terak, debu atau persediaan. Telusuri aliran samping.",
  };
}
function discounted(r, [investment, rate, shift, year]) {
  requireData(Number.isInteger(year), "Tahun dasar harus bulat.");
  const series = [0, -1, 1].map(() => [[year, -investment]]);
  const rows = r.map(([y, t, price, variable, fixed, other], i) => {
    atRow(
      y === year + 1 + i,
      i,
      "Gunakan tahun berurutan mulai satu tahun setelah tahun dasar.",
    );
    const cash = t * (price - variable) - fixed + other,
      disc = (1 + rate / 100) ** (i + 1);
    const totals = [0, -1, 1].map((sign, j) => {
      const npv = series[j].at(-1)[1] + (cash + ((sign * shift) / 100) * t * price) / disc;
      series[j].push([y, npv]);
      return npv;
    });
    return [...r[i], cash, cash / disc, ...totals];
  });
  return {
    rows,
    extra: ["Arus kas (USD)", "Nilai kini (USD)", "NPV berjalan", "NPV turun", "NPV naik"],
    pts: series[0],
    lines: [
      { label: `Harga −${compact(shift)}%`, pts: series[1] },
      { label: `Harga +${compact(shift)}%`, pts: series[2] },
    ],
    vals: rows.at(-1).slice(-3),
    traces: [
      `−${compact(investment)} + Σ CFₜ / (1 + ${compact(rate / 100)})ᵗ`,
      "Turunkan hanya harga jual tiap tahun.",
      "Naikkan hanya harga jual tiap tahun.",
    ],
    method:
      "Arus kas akhir tahun = tonase × (harga − biaya variabel per ton) − biaya tetap + tambahan bersih. Investasi pada tahun dasar. Skenario mempertahankan volume dan biaya.",
    interpretation:
      "NPV dihitung pada tahun dasar dalam USD riil. Pastikan pajak, modal kerja dan nilai sisa tercermin dalam arus tambahan bila relevan.",
  };
}
function risk(r) {
  const rows = r.map((v, i) => {
    atRow(
      v.every((x) => Number.isInteger(x) && x >= 1 && x <= 5),
      i,
      "Skor harus bulat antara 1 dan 5.",
    );
    return [...v, v[0] * v[1], v[2] * v[3]];
  });
  return {
    rows,
    extra: ["Skor awal", "Skor sisa"],
    pts: byIndex(rows, 4),
    lines: [{ label: "Skor sisa", pts: byIndex(rows, 5) }],
    vals: [Math.max(...rows.map((v) => v[4])), Math.max(...rows.map((v) => v[5])), rows.length],
    traces: [
      "Maksimum kemungkinan × dampak sebelum kontrol.",
      "Maksimum kemungkinan × dampak setelah kontrol.",
      "Jumlah pasang observasi.",
    ],
    method:
      "Matriks ordinal latihan 5 × 5. Skor awal dan sisa dihitung untuk setiap observasi pada bahaya yang sama. Skor bukan probabilitas kejadian.",
    interpretation: "Periksa bukti kontrol serta kesesuaian skala dengan SOP setempat.",
    notice: "Ikuti SOP setempat dan persetujuan pengawas. Skor ini tidak memberi izin kerja.",
  };
}

const solvers = {
  plant: network,
  furnace: firing,
  thermo: freeEnergy,
  coal: proximate,
  flow: pipeFlow,
  thermal: heatTransfer,
  control: response,
  compute: interpolate,
  casting,
  forming: deformation,
  welding: arc,
  coating,
  inspection: ndt,
  fracture: cracking,
  sampling: splitSample,
  mineralogy: mineralCounts,
  footprint: inventory,
  recycle: scrap,
  finance: discounted,
  safety: risk,
};
function solveProcess(m, p, r, params) {
  r.forEach((row, i) =>
    row.forEach((x, j) =>
      atRow(
        m.textCols?.includes(j) || x >= 0 || m.signed?.includes(j),
        i,
        "Periksa nilai negatif pada " + m.cols[j] + ".",
      ),
    ),
  );
  const result = (m.solve ?? solvers[p.k])(r, params, p);
  const values = [
    result.vals,
    ...result.rows,
    ...result.pts,
    ...(result.additional?.rows || []),
    ...(result.lines || []).flatMap((l) => l.pts),
  ];
  requireData(
    values.every((row) => row.every((x) => typeof x !== "number" || Number.isFinite(x))),
    "Hasil di luar jangkauan. Periksa skala dan satuan masukan.",
  );
  return {
    ...result,
    head: [...m.cols, ...(result.extra || [])],
    insight: () => result.interpretation,
  };
}
export {
  atRow,
  requireData,
  fitLine,
  compact,
  pairsOf,
  byIndex,
  increasing,
  solveProcess,
  gasState,
  oxidation,
};
