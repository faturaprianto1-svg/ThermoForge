import {
  atRow,
  requireData,
  compact,
  pairsOf,
  byIndex,
  increasing,
  fitLine,
} from "./engineering.mjs";

// Only dimensional pairs with an explicit inverse are offered. Affine offsets
// apply to absolute temperatures, not differences.
const conversions = new Map();
for (const [a, b, k, c = 0] of [
  ["kg", "g", 1000],
  ["t", "kg", 1000],
  ["g", "mg", 1000],
  ["m", "mm", 1000],
  ["mm", "µm", 1000],
  ["m²", "mm²", 1e6],
  ["L", "m³", 0.001],
  ["g/cm³", "kg/m³", 1000],
  ["kN", "N", 1000],
  ["MPa", "Pa", 1e6],
  ["bar", "kPa", 100],
  ["atm", "kPa", 101.325],
  ["kJ", "J", 1000],
  ["kWh", "MJ", 3.6],
  ["h", "s", 3600],
  ["°C", "K", 1, 273.15],
]) {
  conversions.set(a + " → " + b, [a, b, k, c]);
  conversions.set(b + " → " + a, [b, a, 1 / k, -c / k]);
}
const supportCatalog = {
  convert: {
    name: "Konversi satuan",
    short: "Konversi",
    course: "Matematika Dasar",
    base: "Suhu spesimen",
    ask: "Bagaimana satuan memengaruhi angka yang dilaporkan?",
    tip: "Pilih pasangan satuan di Identitas. Pakai satu pasangan untuk seluruh kolom. Konversi suhu berlaku untuk suhu mutlak, bukan selisih suhu.",
    fields: [["pair", "Konversi dari dan ke", "°C → K", true, [...conversions.keys()]]],
    cols: ["Nilai asal"],
    signed: [0],
    rows: [[0], [25], [100]],
    ref: [[20], [30], [80]],
    metrics: [
      ["Hasil terakhir", ""],
      ["Minimum", ""],
      ["Maksimum", ""],
    ],
    axis: ["Baris", "Hasil"],
    discrete: true,
    scatter: true,
    solve(r, _, p) {
      const [a, b, k, c] = conversions.get(p.context.pair);
      requireData(
        !p.imported?.units?.[0] || p.imported.units[0] === a,
        "Satuan asal berbeda dari tabel impor. Kembalikan pilihan satuan atau impor ulang data.",
      );
      const rows = r.map(([x], i) => {
        const y = k * x + c;
        atRow(
          (a !== "K" || x >= 0) && (b !== "K" || y >= 0),
          i,
          "Suhu mutlak tidak boleh di bawah 0 K.",
        );
        return [x, a, y, b];
      });
      const ys = rows.map((v) => v[2]);
      const formula =
        "y = x × " +
        compact(k) +
        (c ? " " + (c < 0 ? "−" : "+") + " " + compact(Math.abs(c)) : "");
      return {
        rows,
        extra: ["Asal", "Hasil", "Tujuan"],
        pts: byIndex(rows, 2),
        vals: [ys.at(-1), Math.min(...ys), Math.max(...ys)],
        traces: [
          compact(r.at(-1)[0]) + " " + a + " → " + compact(ys.at(-1)) + " " + b,
          "Nilai terkecil setelah konversi.",
          "Nilai terbesar setelah konversi.",
        ],
        method: a + " → " + b + " · " + formula + ".",
        interpretation:
          "Periksa satuan tujuan sebelum menyalin hasil. Ketelitian alat ukur tetap membatasi angka penting.",
      };
    },
  },
  calculus: {
    name: "Gradien dan integral",
    short: "Kalkulus",
    course: "Kalkulus",
    base: "Luas bertanda",
    ask: "Berapa laju perubahan tiap selang dan luas bersih di bawah kurva?",
    tip: "Masukkan x dan y tanpa dimensi dengan x meningkat. Selang boleh berbeda lebar. Ubah tanda y lalu amati luas bersih.",
    cols: ["x", "y"],
    signed: [0, 1],
    min: 2,
    alignTime: true,
    rows: [
      [0, -1],
      [1, 1],
      [3, 3],
      [4, 0],
    ],
    ref: [
      [0, 0],
      [1, 2],
      [3, 2],
      [4, 0],
    ],
    metrics: [
      ["Integral bertanda", ""],
      ["Gradien rata-rata", ""],
      ["Gradien terakhir", ""],
    ],
    axis: ["x", "y"],
    solve(r) {
      const rows = accumulateSegments(r, 1);
      const first = r[0],
        last = r.at(-1);
      return {
        rows,
        extra: ["Δy / Δx", "Luas selang", "Integral kumulatif"],
        pts: r,
        vals: [rows.at(-1)[4], (last[1] - first[1]) / (last[0] - first[0]), rows.at(-1)[2]],
        traces: [
          "Jumlah luas " + (r.length - 1) + " trapesium bertanda.",
          "(" +
            compact(last[1]) +
            " − (" +
            compact(first[1]) +
            ")) / (" +
            compact(last[0]) +
            " − (" +
            compact(first[0]) +
            "))",
          "Δy / Δx pada selang terakhir.",
        ],
        method:
          "Gradien selang = Δy / Δx. Luas selang = Δx × (y awal + y akhir) / 2. Gradien rata-rata memakai kedua ujung rentang.",
        interpretation:
          "Luas di bawah sumbu x mengurangi integral. Garis lurus antar titik hanya pendekatan untuk kurva yang tidak diketahui.",
      };
    },
  },
  regression: {
    name: "Regresi linear",
    short: "Regresi",
    course: "Matematika Lanjut",
    base: "Model linear",
    ask: "Seberapa besar simpangan titik pengamatan dari garis kuadrat terkecil?",
    tip: "Masukkan minimal tiga pasangan tak berdimensi. Pilih x di dalam rentang pengamatan untuk prediksi. Periksa pola residu pada tabel hasil.",
    params: [["x untuk prediksi", 2, -1e10]],
    lockParams: [0],
    cols: ["x", "y"],
    signed: [0, 1],
    min: 3,
    scatter: true,
    rows: [
      [0, 1],
      [1, 3],
      [2, 4],
      [3, 8],
    ],
    ref: [
      [0, 2],
      [1, 3],
      [2, 4],
      [3, 5],
    ],
    metrics: [
      ["Prediksi y", ""],
      ["Kemiringan", ""],
      ["R²", ""],
    ],
    axis: ["x", "y"],
    solve(r, [t]) {
      const { slope, intercept, predict, r2, residual } = fitLine(r);
      const xs = r.map((v) => v[0]),
        a = Math.min(...xs),
        b = Math.max(...xs);
      requireData(a <= t && t <= b, "Pilih x prediksi dalam rentang data di Identitas.");
      return {
        rows: r.map(([x, y], i) => [x, y, predict(x), residual[i]]),
        extra: ["Prediksi", "Residu"],
        pts: r,
        lines: [
          {
            label: "Garis regresi",
            pts: [
              [a, predict(a)],
              [b, predict(b)],
            ],
          },
        ],
        vals: [predict(t), slope, r2],
        traces: [
          compact(slope) + " × " + compact(t) + " + (" + compact(intercept) + ")",
          "Σ[(x − x̄)(y − ȳ)] / Σ(x − x̄)²",
          "1 − Σ(residu²) / Σ(y − ȳ)²",
        ],
        method:
          "Model y = mx + b dengan intersep b = " +
          compact(intercept) +
          ". Tiap baris berbobot sama. Residu = y terukur − y prediksi.",
        interpretation:
          "Periksa residu sebelum memakai garis untuk prediksi. R² tinggi tidak membuktikan hubungan sebab akibat.",
      };
    },
  },
  work: {
    name: "Usaha gaya variabel",
    short: "Usaha",
    course: "Fisika Mekanika",
    base: "Penekanan pegas",
    ask: "Berapa energi yang dipindahkan gaya sepanjang lintasan lurus?",
    tip: "Urutkan posisi dari kecil ke besar. Gunakan komponen gaya sejajar sumbu gerak. Gaya yang melawan gerak bertanda negatif.",
    min: 2,
    alignTime: true,
    signed: [0, 1],
    cols: ["Posisi (mm)", "Gaya (N)"],
    rows: [
      [0, 0],
      [10, 100],
      [20, 200],
    ],
    ref: [
      [0, 0],
      [10, 70],
      [20, 140],
    ],
    metrics: [
      ["Usaha bersih", "J"],
      ["Gaya rata-rata", "N"],
      ["Perpindahan", "mm"],
    ],
    axis: ["Posisi (mm)", "Gaya (N)"],
    solve(r) {
      const s = accumulateSegments(r, 0.001),
        w = s.at(-1)[4],
        dx = r.at(-1)[0] - r[0][0];
      return {
        rows: s,
        extra: ["ΔF/Δx (N/mm)", "Usaha selang (J)", "Kumulatif (J)"],
        pts: r,
        vals: [w, (w * 1000) / dx, dx],
        traces: [
          "Σ (F awal + F akhir) × Δx / 2.000",
          compact(w) + " J / " + compact(dx / 1000) + " m",
          "Posisi akhir − posisi awal",
        ],
        method:
          "Integrasikan gaya terhadap posisi dengan trapesium. 1 N·mm = 0,001 J. Gaya rata-rata dihitung terhadap perpindahan.",
        interpretation:
          "Usaha negatif berarti gaya mengambil energi dari benda. Catat lintasan balik sebagai pengukuran terpisah dengan sumbu yang sesuai.",
      };
    },
  },
  gas: {
    name: "Isoterm gas ideal",
    short: "Gas ideal",
    course: "Fisika Dasar",
    base: "Ekspansi isotermal",
    ask: "Bagaimana tekanan dan usaha berubah saat volume gas berubah pada suhu tetap?",
    tip: "Masukkan volume berurutan untuk ekspansi atau kompresi monoton. Suhu mutlak dan jumlah mol harus positif.",
    params: [
      ["Jumlah gas (mol)", 1],
      ["Suhu tetap (K)", 300],
    ],
    lockParams: [0],
    min: 2,
    cols: ["Volume (L)"],
    rows: [[10], [12], [15], [20]],
    ref: [[10], [14], [18], [25]],
    metrics: [
      ["Usaha oleh gas", "J"],
      ["Tekanan akhir", "kPa"],
      ["Tekanan awal", "kPa"],
    ],
    axis: ["Volume (L)", "Tekanan (kPa)"],
    solve(r, [n, t]) {
      const energy = n * 8.31446261815324 * t,
        start = r[0][0],
        end = r.at(-1)[0];
      const rows = r.map(([v], i) => {
        atRow(
          v > 0 && (!i || (v - r[i - 1][0]) * Math.sign(end - start) > 0),
          i,
          "Volume harus positif dan terus naik atau terus turun.",
        );
        return [v, energy / v, energy * Math.log(v / start)];
      });
      return {
        rows,
        extra: ["Tekanan (kPa)", "Usaha kumulatif (J)"],
        pts: pairsOf(rows, 0, 1),
        vals: [rows.at(-1)[2], energy / end, energy / start],
        traces: [
          compact(energy) + " × ln(" + compact(end) + " / " + compact(start) + ")",
          compact(energy) + " / " + compact(end),
          compact(energy) + " / " + compact(start),
        ],
        method:
          "P = nRT / V. Usaha reversibel oleh gas = nRT ln(V akhir / V awal). R ≈ 8,31446 J/(mol·K). 1 kPa·L = 1 J.",
        interpretation:
          "Kompresi memberi usaha negatif oleh gas. Model mengasumsikan gas ideal, proses kuasistatik reversibel dan suhu tetap. Garis grafik menghubungkan volume yang dipilih.",
      };
    },
  },
  calorimetry: {
    name: "Kalor sensibel",
    short: "Kalor",
    course: "Fisika Dasar",
    base: "Pendinginan logam",
    ask: "Berapa kalor yang diserap dan dilepas oleh tiap benda?",
    tip: "Satu baris untuk satu benda. Masukkan kalor jenis rata-rata pada rentang suhu tanpa perubahan fase. Periksa tanda selisih suhu.",
    cols: ["Massa (g)", "Kalor jenis (J/g·K)", "Awal (°C)", "Akhir (°C)"],
    signed: [2, 3],
    rows: [
      [100, 0.45, 120, 40],
      [100, 4.18, 32, 40],
    ],
    ref: [
      [100, 0.45, 120, 40],
      [100, 4.18, 31, 40],
    ],
    metrics: [
      ["Kalor bersih", "J"],
      ["Diserap", "J"],
      ["Dilepas", "J"],
    ],
    axis: ["Benda", "Kalor (J)"],
    discrete: true,
    scatter: true,
    solve(r) {
      let gain = 0,
        loss = 0;
      const rows = r.map(([m, c, a, b], i) => {
        atRow(
          m > 0 && c > 0 && Math.min(a, b) >= -273.15,
          i,
          "Periksa massa, kalor jenis positif dan batas suhu −273,15 °C.",
        );
        const q = m * c * (b - a);
        gain += Math.max(0, q);
        loss += Math.max(0, -q);
        return [m, c, a, b, b - a, q];
      });
      return {
        rows,
        extra: ["ΔT (K)", "Kalor (J)"],
        pts: byIndex(rows, 5),
        vals: [gain - loss, gain, loss],
        traces: [
          compact(gain) + " − " + compact(loss),
          "Jumlah Q positif.",
          "Jumlah nilai absolut Q negatif.",
        ],
        method:
          "Q = m c (T akhir − T awal). Selisih suhu dalam °C dan K memiliki nilai numerik yang sama.",
        interpretation:
          "Neraca bersih mencakup benda yang dicatat. Untuk sistem terisolasi, periksa juga kapasitas kalor wadah, kehilangan kalor, dan ketidakpastian.",
      };
    },
  },
  drawing: {
    name: "Sketsa spesimen",
    short: "Dimensi",
    course: "Gambar Teknik",
    base: "Spesimen silinder",
    ask: "Berapa ukuran sketsa, luas penampang, dan volume spesimen padat?",
    tip: "Gunakan panjang dan diameter sebenarnya. Skala 1 banding 2 berarti panjang gambar setengah ukuran benda. Baca dimensi asli pada tampak samping dan ujung.",
    params: [
      ["Skala gambar · pembilang", 1],
      ["Skala gambar · penyebut", 2],
    ],
    lockParams: [0, 1],
    cols: ["Panjang (mm)", "Diameter (mm)"],
    rows: [
      [80, 20],
      [100, 25],
    ],
    ref: [
      [80, 16],
      [100, 20],
    ],
    metrics: [
      ["Volume total", "cm³"],
      ["Luas terakhir", "mm²"],
      ["Panjang gambar terakhir", "mm"],
    ],
    axis: ["Spesimen", "Volume (cm³)"],
    discrete: true,
    scatter: true,
    solve(r, [a, b]) {
      let total = 0;
      const rows = r.map(([l, d], i) => {
        atRow(l > 0 && d > 0, i, "Panjang dan diameter harus positif.");
        const area = (Math.PI * d * d) / 4,
          v = (area * l) / 1000;
        total += v;
        return [l, d, (l * a) / b, (d * a) / b, area, v];
      });
      return {
        rows,
        extra: ["L gambar (mm)", "Ø gambar (mm)", "Luas (mm²)", "Volume (cm³)"],
        pts: byIndex(rows, 5),
        vals: [total, rows.at(-1)[4], rows.at(-1)[2]],
        traces: [
          "Σ (π × Ø² / 4) × L / 1.000",
          "π × " + compact(r.at(-1)[1]) + "² / 4",
          compact(r.at(-1)[0]) + " × " + compact(a) + " / " + compact(b),
        ],
        method:
          "Volume dan luas memakai dimensi benda asli. Panjang pada gambar = panjang asli × pembilang / penyebut.",
        interpretation:
          "Sketsa menyesuaikan layar. Gunakan angka ukuran gambar di tabel untuk menggambar pada kertas. Toleransi, kekasaran dan detail CAD perlu ditentukan tersendiri.",
      };
    },
  },
  symbols: {
    name: "Diagram pembagi aliran",
    short: "Diagram alir",
    course: "Gambar Teknik dan Mesin",
    base: "Pembagian umpan",
    ask: "Ke cabang mana massa mengalir dan berapa laju di setiap panah?",
    tip: "Gambar menggunakan satu simpul pembagi dengan dua keluaran. Setiap baris adalah kondisi operasi yang berbeda. Ubah fraksi menuju A dan periksa panah B.",
    cols: ["Umpan (t/h)", "Ke A (%)"],
    rows: [
      [50, 60],
      [100, 45],
    ],
    ref: [
      [50, 40],
      [100, 50],
    ],
    metrics: [
      ["A terakhir", "t/h"],
      ["B terakhir", "t/h"],
      ["Umpan terakhir", "t/h"],
    ],
    axis: ["Kondisi", "Laju massa (t/h)"],
    series: "Cabang A",
    scatter: true,
    discrete: true,
    solve(r) {
      const rows = r.map(([f, a], i) => {
        atRow(f > 0 && a <= 100, i, "Umpan harus positif dan porsi A paling besar 100%.");
        const left = (f * a) / 100;
        return [f, a, left, (f * (100 - a)) / 100];
      });
      const [f, , a, b] = rows.at(-1);
      return {
        rows,
        extra: ["A (t/h)", "B (t/h)"],
        pts: byIndex(rows, 2),
        lines: [{ label: "Cabang B", pts: byIndex(rows, 3) }],
        vals: [a, b, f],
        traces: [
          compact(f) + " × " + compact(r.at(-1)[1]) + " / 100",
          "F × (100 − %A) / 100",
          compact(a) + " + " + compact(b),
        ],
        method:
          "Panah menunjukkan arah aliran. Simpul membagi umpan F. Pada keadaan tunak tanpa kehilangan atau akumulasi, F = A + B.",
        interpretation:
          "Diagram ini melatih pembacaan aliran massa. Komposisi dianggap seragam. Simbol disederhanakan untuk latihan, tanpa spesifikasi instrumen atau pipa.",
      };
    },
  },
  ...writingCatalog(),
};
function accumulateSegments(r, scale) {
  increasing(r);
  let sum = 0;
  return r.map(([x, y], i) => {
    if (!i) return [x, y, null, null, 0];
    const [a, b] = r[i - 1],
      area = ((y + b) * (x - a) * scale) / 2;
    sum += area;
    return [x, y, (y - b) / (x - a), area, sum];
  });
}

// A dash is an explicit missing value in checklists. Keep partial records
// visible so a writer can locate the missing information in the original row.
function writingCatalog() {
  const shared = { discrete: true, scatter: true };
  return {
    glossary: {
      ...shared,
      name: "Glosarium metalurgi",
      short: "Glosarium",
      course: "Metodologi & Tata Tulis Karya Ilmiah",
      base: "Istilah pengolahan mineral",
      ask: "Apakah setiap istilah metalurgi punya padanan, konteks, dan sumber yang konsisten?",
      tip: "Isi istilah Indonesia, padanan Inggris, contoh penggunaan dan sumber. Tulis tanda minus untuk konteks atau sumber yang belum ada. Istilah dengan beberapa makna perlu diberi pembeda.",
      cols: ["Indonesia", "Inggris", "Konteks", "Sumber"],
      textCols: [0, 1, 2, 3],
      rows: [
        ["umpan", "feed", "Umpan masuk ke ayakan.", "Modul simulasi A"],
        [
          "perolehan",
          "recovery",
          "Perolehan logam dihitung pada basis kering.",
          "Modul simulasi A",
        ],
        ["kadar", "grade", "Kadar Cu dilaporkan dalam persen.", "-"],
      ],
      ref: [
        ["umpan", "feed", "Umpan ditimbang.", "Modul simulasi B"],
        ["perolehan", "recovery", "Perolehan Au naik.", "Modul simulasi B"],
      ],
      metrics: [
        ["Pasangan unik", ""],
        ["Lengkap", ""],
        ["Perlu tinjau", ""],
      ],
      axis: ["Entri", "Isian tersedia"],
      solve(r) {
        const keys = r.map(([id, en], i) => {
          atRow(id !== "-" && en !== "-", i, "Lengkapi kedua istilah.");
          return [termKey(id), termKey(en)];
        });
        const names = keys.map((pair) => JSON.stringify(pair)),
          unique = new Set(names);
        const counts = [0, 1].map((j) => {
          const n = new Map();
          for (const v of keys) n.set(v[j], 1 + (n.get(v[j]) || 0));
          return n;
        });
        const rows = r.map((v, i) => {
          const missing = [v[2] === "-" && "konteks", v[3] === "-" && "sumber"].filter(
            Boolean,
          );
          const flag = keys[i].some((x, j) => counts[j].get(x) > 1);
          return [
            ...v,
            4 - missing.length,
            [...missing, flag && "istilah berulang"].filter(Boolean).join(", ") || "Lengkap",
          ];
        });
        const ok = rows.filter((v) => v.at(-1) === "Lengkap").length;
        return {
          rows,
          extra: ["Terisi", "Tinjauan"],
          pts: byIndex(rows, 4),
          vals: [unique.size, ok, r.length - ok],
          traces: [
            "Pasangan berbeda setelah normalisasi huruf dan spasi.",
            "Empat isian tersedia dan kedua istilah unik.",
            r.length + " entri − " + ok + " lengkap.",
          ],
          method:
            "Istilah yang muncul lebih dari sekali di bahasa yang sama ditandai pada setiap entri terkait.",
          interpretation:
            "Periksa padanan dalam konteks metalurgi. Pengulangan bisa menunjukkan makna lain. Kebenaran terjemahan perlu ditinjau penulis.",
          notice:
            ok < r.length
              ? "Lihat kolom Tinjauan untuk sumber, konteks atau istilah yang perlu diperiksa."
              : "",
        };
      },
    },
    references: {
      ...shared,
      name: "Daftar sumber",
      short: "Pustaka",
      course: "Metodologi dan Tata Tulis Karya Ilmiah",
      base: "Pustaka laporan",
      ask: "Sumber mana yang berulang atau belum punya penunjuk lokasi?",
      tip: "Tulis satu sumber per baris. Isi tahun empat digit dan lokasi berupa DOI, URL, halaman atau kode arsip. Gunakan tanda minus untuk lokasi yang belum tersedia. Urutan mengikuti tabel.",
      cols: ["Penulis", "Tahun", "Judul", "Lokasi"],
      textCols: [0, 2, 3],
      rows: [
        [
          "BIPM",
          2019,
          "The International System of Units (SI)",
          "https://www.bipm.org/en/publications/si-brochure",
        ],
        ["Tim Lab", 2025, "Panduan simulasi A", "-"],
      ],
      ref: [["Tim Lab", 2025, "Panduan simulasi B", "Arsip latihan B, hlm. 12"]],
      metrics: [
        ["Sumber unik", ""],
        ["Tanpa lokasi", ""],
        ["Duplikat", ""],
      ],
      axis: ["Entri", "Tahun terbit"],
      autoRange: true,
      solve(r) {
        const seen = new Map();
        let absent = 0;
        const rows = r.map(([a, y, t, l], i) => {
          atRow(
            a !== "-" && t !== "-" && Number.isInteger(y) && y >= 1000 && y <= 9999,
            i,
            "Penulis, tahun empat digit dan judul diperlukan.",
          );
          const id = JSON.stringify([termKey(a), y, termKey(t)]);
          const first = seen.get(id);
          if (!first) seen.set(id, i + 1);
          if (l === "-") absent++;
          return [
            a,
            y,
            t,
            l,
            first ? "Sama dengan " + first : "Unik",
            "[" +
              (first || i + 1) +
              "] " +
              a +
              " (" +
              y +
              "). " +
              t +
              (l === "-" ? " · [lokasi belum ada]" : " · " + l),
          ];
        });
        return {
          rows,
          extra: ["Cek", "Rujukan ringkas"],
          pts: byIndex(rows, 1),
          vals: [seen.size, absent, r.length - seen.size],
          traces: [
            "Kombinasi penulis, tahun dan judul yang unik.",
            "Baris dengan penunjuk lokasi bertanda minus.",
            "Semua entri dikurangi sumber unik.",
          ],
          method:
            "Bandingkan judul dan penulis tanpa membedakan kapital dan spasi berulang. Duplikat merujuk nomor entri pertama.",
          interpretation:
            "Salin rujukan ringkas lalu sesuaikan dengan pedoman sitasi kampus. Periksa keberadaan sumber dan ketepatan atribusi secara mandiri.",
          notice:
            absent || r.length !== seen.size
              ? "Periksa lokasi yang kosong atau sumber yang berulang sebelum mengutip."
              : "",
        };
      },
    },
    figures: {
      ...shared,
      name: "Pemeriksaan gambar",
      short: "Gambar",
      course: "Metodologi & Tata Tulis Karya Ilmiah",
      base: "Gambar dalam laporan",
      ask: "Grafik mana yang belum memiliki keterangan, sumber, nama sumbu atau satuan?",
      tip: "Untuk grafik dua sumbu, isi besaran dan satuan masing-masing, misalnya Gaya (N). Gunakan (1) untuk besaran tanpa dimensi. Isi tanda minus untuk unsur yang belum tersedia. Mulai nomor dari 1.",
      cols: ["Nomor", "Keterangan", "Sumber", "Sumbu x", "Sumbu y"],
      textCols: [1, 2, 3, 4],
      rows: [
        [1, "Kurva gaya spesimen A", "Data simulasi A", "Posisi (mm)", "Gaya (N)"],
        [2, "Pendinginan", "-", "Waktu (s)", "Suhu"],
      ],
      ref: [[1, "Pendinginan", "Data simulasi B", "Waktu (s)", "Suhu (°C)"]],
      metrics: [
        ["Siap ditinjau", ""],
        ["Perlu revisi", ""],
        ["Kelengkapan", "%"],
      ],
      axis: ["Baris", "Pemeriksaan lolos"],
      solve(r) {
        let passed = 0;
        const rows = r.map(([n, c, s, x, y], i) => {
          atRow(
            Number.isInteger(n) && n > 0,
            i,
            "Nomor gambar harus berupa bilangan bulat positif.",
          );
          const axis = (v) => /^[^()]*[\p{L}\p{N}].*\([^()\s][^()]*\)$/u.test(v);
          const missing = [
            n !== i + 1 && "urutan",
            c === "-" && "keterangan",
            s === "-" && "sumber",
            !axis(x) && "sumbu x dan satuan",
            !axis(y) && "sumbu y dan satuan",
          ].filter(Boolean);
          passed += 5 - missing.length;
          return [n, c, s, x, y, 5 - missing.length, missing.join(", ") || "Lengkap"];
        });
        const ready = rows.filter((v) => v[5] === 5).length;
        return {
          rows,
          extra: ["Lolos", "Periksa"],
          pts: byIndex(rows, 5),
          vals: [ready, r.length - ready, (100 * passed) / (5 * r.length)],
          traces: [
            "Jumlah grafik yang lolos lima pemeriksaan.",
            "Jumlah grafik dengan satu atau lebih isian bermasalah.",
            passed + " / " + 5 * r.length + " × 100",
          ],
          method:
            "Periksa urutan, keterangan, sumber dan dua label sumbu dengan satuan dalam kurung.",
          interpretation:
            "Pemeriksaan memakai teks yang dimasukkan. Buka gambar asli untuk menilai keterbacaan, skala, legenda dan kecocokan satuan.",
          notice:
            ready < r.length
              ? "Kolom Periksa merinci unsur yang perlu diperbaiki pada setiap grafik."
              : "",
        };
      },
    },
    fieldbook: {
      ...shared,
      name: "Catatan lapangan",
      short: "Lapangan",
      course: "Kerja Praktik",
      base: "Kunjungan area A",
      ask: "Pengamatan mana yang sudah terkait dengan sampel dan bukti yang boleh dibagikan?",
      tip: "Gunakan hanya alias dan catatan yang diizinkan. Samarkan identitas dan data perusahaan sebelum mengetik atau mengimpor. Kolom Bukti menerima sidik SHA-256 berkas yang disetujui atau tanda minus.",
      cols: ["Hari", "Alias sampel", "Pengamatan", "Tindak lanjut", "Bukti"],
      textCols: [1, 2, 3, 4],
      rows: [
        [1, "S-01", "Fraksi kasar terpisah.", "Periksa massa.", "-"],
        [2, "S-02", "Neraca sudah diperiksa.", "-", "-"],
      ],
      ref: [[1, "S-03", "Catatan massa tersedia.", "Cocokkan satuan.", "-"]],
      metrics: [
        ["Observasi", ""],
        ["Sampel unik", ""],
        ["Dengan bukti", ""],
      ],
      axis: ["Hari", "Observasi kumulatif"],
      solve(r) {
        const samples = new Set();
        let files = 0;
        const rows = r.map(([day, s, obs, next, hash], i) => {
          atRow(
            Number.isInteger(day) && day > 0 && (!i || day >= r[i - 1][0]),
            i,
            "Urutkan hari praktik mulai dari bilangan bulat positif.",
          );
          atRow(
            /^[A-Z]{1,4}-\d{1,4}$/i.test(s),
            i,
            "Gunakan alias sampel seperti S-01, tanpa nama orang atau perusahaan.",
          );
          atRow(
            obs !== "-" && isSafeEntry(obs) && isSafeEntry(next),
            i,
            "Lengkapi pengamatan dan hapus informasi kontak, tautan atau nomor identitas.",
          );
          atRow(
            hash === "-" || /^[a-f0-9]{64}$/i.test(hash),
            i,
            "Pilih berkas yang diizinkan atau isi tanda minus pada Bukti.",
          );
          if (hash !== "-") files++;
          samples.add(s.toUpperCase());
          return [day, s, obs, next, hash, hash === "-" ? "Tanpa berkas" : "Sidik tercatat"];
        });
        return {
          rows,
          extra: ["Status"],
          pts: rows.map(([day], i) => [day, i + 1]),
          vals: [r.length, samples.size, files],
          traces: [
            "Setiap baris adalah satu pengamatan.",
            "Jumlah alias berbeda tanpa membedakan huruf besar dan kecil.",
            "Jumlah pengamatan yang memiliki sidik SHA-256.",
          ],
          method:
            "Catat hari relatif dan alias sampel. Sidik SHA-256 dapat dicocokkan dengan berkas lokal yang sama. Simpan berkas asli secara terpisah.",
          interpretation:
            "Sidik berkas tidak membuktikan persetujuan atau kebenaran pengamatan. Periksa izin dan anonimitas setiap kali membagikan laporan.",
          notice:
            files < r.length
              ? "Ada pengamatan tanpa bukti berkas. Biarkan kosong jika izin belum tersedia."
              : "",
        };
      },
    },
  };
}
function termKey(x) {
  return x.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").trim();
}
function isSafeEntry(x) {
  return !/@|https?:\/\/|www\.|(?:\d[ ().+-]*){8}/iu.test(x);
}
function validTextCell(v) {
  return (
    typeof v === "string" &&
    v.trim().length > 0 &&
    v.length <= 240 &&
    !/[\u0000-\u001f\u007f]/u.test(v)
  );
}
for (const m of Object.values(supportCatalog)) m.release = "R6";
export { supportCatalog, conversions, validTextCell, isSafeEntry };
