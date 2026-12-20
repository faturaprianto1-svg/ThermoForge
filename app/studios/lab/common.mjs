import { atRow, compact, byIndex } from "./engineering.mjs";

// Students supply the argument, interpretation and evidence. We only identify
// missing components and summarize the observations they recorded.
const principles = [
  "Ketuhanan Yang Maha Esa",
  "Kemanusiaan yang adil dan beradab",
  "Persatuan Indonesia",
  "Kerakyatan yang dipimpin oleh hikmat kebijaksanaan dalam permusyawaratan/perwakilan",
  "Keadilan sosial bagi seluruh rakyat Indonesia",
];
const distinctEntries = (rows, j) =>
  new Set(
    rows.map((r) => String(r[j]).normalize("NFC").trim().replace(/\s+/gu, " ").toLowerCase()),
  ).size;
function requireEntry(row, i, indices) {
  atRow(
    indices.every((j) => row[j] !== "-"),
    i,
    "Lengkapi bagian utama. Gunakan tanda minus hanya pada isian opsional.",
  );
}
function inRange(x, a, b) {
  return Number.isInteger(x) && x >= a && x <= b;
}
function reviewRows(r, cols, required) {
  const fields = cols.length;
  const rows = r.map((v, i) => {
    requireEntry(v, i, required);
    const missing = cols.filter((_, j) => v[j] === "-");
    return [
      ...v,
      fields - missing.length,
      missing.length ? "Lengkapi " + missing.join(", ").toLowerCase() : "Isian lengkap",
    ];
  });
  const pending = rows.map((v) => v[fields] !== fields);
  const count = pending.filter(Boolean).length;
  return {
    rows,
    extra: ["Terisi", "Tinjauan"],
    pts: byIndex(rows, fields),
    pending,
    notice: count
      ? `${count} entri masih memerlukan isian. Buka daftar tindak lanjut untuk memperbaikinya.`
      : "",
  };
}
const commonCatalog = {
  values: {
    name: "Studi kasus Pancasila",
    short: "Pancasila",
    course: "Pancasila",
    base: "Akses alat praktikum",
    ask: "Bagaimana membagi waktu pemakaian alat yang terbatas secara adil?",
    tip: "Pilih satu sila untuk setiap argumen. Tulis fakta kasus dan alasan yang menghubungkannya dengan sila tersebut. Usulan dan bukti boleh diisi kemudian.",
    entry: "Argumen",
    board: "Peta argumen",
    choices: { 0: principles },
    cols: ["Sila", "Fakta kasus", "Alasan", "Usulan", "Bukti"],
    textCols: [1, 2, 3, 4],
    optional: [3, 4],
    rows: [
      [
        4,
        "Dua kelompok membutuhkan alat di jam yang sama.",
        "Kedua kelompok perlu didengar sebelum jadwal diubah.",
        "Buka musyawarah singkat.",
        "Notulen simulasi A",
      ],
      [
        5,
        "Satu kelompok selalu mendapat giliran terakhir.",
        "Peluang mengulang pengukuran belum setara.",
        "Rotasi urutan tiap pekan.",
        "-",
      ],
    ],
    ref: [
      [
        5,
        "Waktu pemakaian berbeda antarkelompok.",
        "Alokasi perlu mempertimbangkan jumlah sampel.",
        "Buat kuota berdasarkan kebutuhan.",
        "Tabel simulasi B",
      ],
    ],
    metrics: [
      ["Argumen", ""],
      ["Sila dibahas", ""],
      ["Perlu dilengkapi", ""],
    ],
    axis: ["Argumen", "Bagian terisi"],
    solve(r) {
      r.forEach(([n], i) => atRow(inRange(n, 1, 5), i, "Pilih sila 1 hingga 5."));
      const d = reviewRows(r, commonCatalog.values.cols, [1, 2]);
      return {
        ...d,
        rows: d.rows.map((v) => [...v, principles[v[0] - 1]]),
        extra: [...d.extra, "Bunyi sila"],
        vals: [r.length, new Set(r.map((v) => v[0])).size, d.pending.filter(Boolean).length],
        traces: [
          "Satu baris untuk satu argumen.",
          "Jumlah nomor sila berbeda yang dipilih.",
          "Argumen tanpa usulan atau bukti.",
        ],
        method:
          "Hubungkan fakta, sila, alasan, usulan dan bukti. Satu kasus bisa dibahas dari beberapa sila.",
        interpretation:
          "Diskusikan apakah tindakan menjawab masalah yang ditemukan. Banyaknya sila yang dipilih tidak menentukan mutu argumen.",
      };
    },
  },
  civic: {
    name: "Forum warga",
    short: "Forum warga",
    course: "Kewarganegaraan",
    base: "Forum rute angkutan",
    ask: "Siapa yang terdampak oleh perubahan rute angkutan dan apa yang perlu dibahas bersama?",
    tip: "Gunakan peran kelompok sebagai pengganti nama orang. Catat hak, kewajiban, usulan dan tanggapan dalam simulasi. Biarkan tanggapan terbuka jika belum ada kesepakatan.",
    entry: "Suara",
    board: "Agenda musyawarah",
    cols: ["Pihak", "Hak", "Kewajiban", "Usulan", "Tanggapan"],
    textCols: [0, 1, 2, 3, 4],
    optional: [4],
    rows: [
      [
        "Warga",
        "Mendapat informasi rute.",
        "Menyampaikan kondisi jalan secara akurat.",
        "Publikasikan jadwal angkutan.",
        "Tim akan menyiapkan peta.",
      ],
      [
        "Pengguna jalan",
        "Melintas dengan aman.",
        "Mematuhi rambu.",
        "Sediakan waktu lintas di luar jam sekolah.",
        "-",
      ],
      [
        "Pengelola",
        "Didengar saat menyusun jadwal.",
        "Menindaklanjuti laporan gangguan.",
        "Uji rute alternatif bersama warga.",
        "-",
      ],
    ],
    ref: [
      [
        "Warga",
        "Memberi masukan.",
        "Menjaga ketertiban forum.",
        "Tinjau rute tiap bulan.",
        "Jadwal tinjauan disepakati.",
      ],
    ],
    metrics: [
      ["Pihak", ""],
      ["Usulan", ""],
      ["Menunggu tanggapan", ""],
    ],
    axis: ["Usulan", "Bagian terisi"],
    solve(r) {
      const d = reviewRows(r, commonCatalog.civic.cols, [0, 1, 2, 3]);
      return {
        ...d,
        vals: [distinctEntries(r, 0), r.length, d.pending.filter(Boolean).length],
        traces: [
          "Peran berbeda setelah menyamakan kapital dan spasi.",
          "Satu usulan per entri, termasuk usulan lain dari pihak yang sama.",
          "Tanggapan masih bertanda minus.",
        ],
        method:
          "Susun agenda dengan memasangkan hak dan kewajiban masing-masing pihak dengan usulan dan tanggapan.",
        interpretation:
          "Dahulukan suara yang belum ditanggapi. Adanya tanggapan belum berarti semua pihak sepakat. Periksa dasar hukum bersama dosen.",
      };
    },
  },
  ethics: {
    name: "Refleksi etika",
    short: "Refleksi",
    course: "Pendidikan Agama",
    base: "Kejujuran pelaporan hasil",
    ask: "Apa konsekuensinya jika hasil uji yang menyimpang dihilangkan dari laporan?",
    tip: "Gunakan kasus rekaan dan bacaan yang ditentukan di kelas. Jelaskan setiap pilihan dan dampaknya. Tidak perlu menuliskan keyakinan pribadi. Rujukan dan refleksi boleh menyusul.",
    entry: "Pilihan",
    board: "Bahan refleksi",
    cols: ["Pilihan tindakan", "Nilai", "Dampak", "Rujukan", "Refleksi"],
    textCols: [0, 1, 2, 3, 4],
    optional: [3, 4],
    rows: [
      [
        "Laporkan semua hasil beserta catatan penyimpangan.",
        "Kejujuran",
        "Pembaca dapat memeriksa data awal.",
        "Bahan diskusi simulasi, bagian 1",
        "Bagaimana menjelaskan ketidakpastian tanpa menutupi data?",
      ],
      [
        "Ajukan pengukuran ulang dan simpan data asli.",
        "Tanggung jawab",
        "Tim memerlukan waktu tambahan.",
        "-",
        "-",
      ],
    ],
    ref: [
      [
        "Konsultasikan hasil dengan pembimbing.",
        "Amanah",
        "Keputusan dapat ditelusuri.",
        "Bahan diskusi simulasi, bagian 2",
        "Dokumentasikan alasan setiap perubahan.",
      ],
    ],
    metrics: [
      ["Pilihan", ""],
      ["Ada rujukan", ""],
      ["Refleksi terbuka", ""],
    ],
    axis: ["Pilihan", "Bagian terisi"],
    solve(r) {
      const d = reviewRows(r, commonCatalog.ethics.cols, [0, 1, 2]);
      return {
        ...d,
        vals: [
          r.length,
          r.filter((v) => v[3] !== "-").length,
          r.filter((v) => v[4] === "-").length,
        ],
        traces: [
          "Satu tindakan beserta nilai dan dampak per baris.",
          "Jumlah baris yang mencantumkan sumber.",
          "Jumlah baris dengan refleksi bertanda minus.",
        ],
        method:
          "Uraikan pilihan tindakan, nilai, dampak, rujukan dan refleksi. Tinjau sumber bersama pengajar.",
        interpretation:
          "Gunakan perbedaan dampak untuk diskusi. Sistem tidak menilai keyakinan, kebenaran ajaran atau keputusan moral.",
      };
    },
  },
  stewardship: {
    name: "Rencana bela negara",
    short: "Bela negara",
    course: "Bela Negara & Widya Mwat Yasa",
    base: "Perawatan fasilitas bersama",
    ask: "Bagaimana tim kampus mengubah tanggung jawab terhadap fasilitas umum menjadi tindakan yang bisa ditinjau?",
    tip: "Susun rencana pengabdian sipil berdasar kebutuhan bersama. Gunakan peran tim, minggu relatif 1–52 dan bukti yang diizinkan. Tandai tugas tanpa bukti untuk ditinjau.",
    entry: "Tugas",
    board: "Urutan tindak lanjut",
    cols: ["Mulai", "Selesai", "Tugas", "Peran tim", "Bukti"],
    textCols: [2, 3, 4],
    optional: [4],
    hints: { 0: "Minggu ke", 1: "Minggu ke" },
    rows: [
      [
        2,
        3,
        "Buat daftar kebutuhan perbaikan alat bersama.",
        "Tim fasilitas",
        "Daftar simulasi A",
      ],
      [1, 1, "Dengar masukan pengguna bengkel.", "Tim koordinasi", "Catatan simulasi A"],
      [3, 4, "Ajukan prioritas perbaikan kepada pengelola.", "Tim koordinasi", "-"],
    ],
    ref: [
      [
        1,
        2,
        "Inventarisasi fasilitas yang perlu dirawat.",
        "Tim fasilitas",
        "Tabel simulasi B",
      ],
      [3, 3, "Sampaikan hasil ke pengelola.", "Tim koordinasi", "-"],
    ],
    metrics: [
      ["Rentang", "minggu"],
      ["Peran tim", ""],
      ["Tanpa bukti", ""],
    ],
    axis: ["Tugas", "Durasi (minggu)"],
    solve(r) {
      const rows = r.map(([a, b, task, role, proof], i) => {
        atRow(
          inRange(a, 1, 52) && inRange(b, a, 52),
          i,
          "Gunakan minggu bulat 1–52. Minggu selesai harus sama atau setelah minggu mulai.",
        );
        requireEntry([task, role], i, [0, 1]);
        return [
          a,
          b,
          task,
          role,
          proof,
          b - a + 1,
          proof === "-" ? "Catat bukti" : "Bukti tercatat",
        ];
      });
      const first = Math.min(...r.map((v) => v[0])),
        last = Math.max(...r.map((v) => v[1]));
      const pending = r.map((v) => v[4] === "-");
      return {
        rows,
        extra: ["Durasi (minggu)", "Tinjauan"],
        pts: byIndex(rows, 5),
        pending,
        order: rows
          .map((_, i) => i)
          .sort((a, b) => rows[a][1] - rows[b][1] || rows[a][0] - rows[b][0]),
        vals: [last - first + 1, distinctEntries(r, 3), pending.filter(Boolean).length],
        traces: [
          `Minggu ${last} − minggu ${first} + 1`,
          "Jumlah peran berbeda setelah menyamakan kapital dan spasi.",
          "Tugas dengan kolom bukti bertanda minus.",
        ],
        method:
          "Durasi setiap tugas mencakup minggu awal dan akhir. Rentang keseluruhan mencakup jeda, dengan minggu yang tumpang tindih dihitung sekali.",
        interpretation:
          "Tinjau tenggat paling dekat bersama tim. Bukti yang dicantumkan perlu diperiksa pengelola. Ringkasan ini tidak mengukur sikap kebangsaan.",
        notice: pending.some(Boolean)
          ? "Ada tugas tanpa bukti. Periksa izin sebelum mencantumkan rujukan."
          : "",
      };
    },
  },
  outreach: {
    name: "Capaian KKN",
    short: "KKN",
    course: "Kuliah Kerja Nyata",
    base: "Pemilahan sisa logam",
    ask: "Keluaran kegiatan mana yang belum mencapai target atau belum didukung bukti?",
    tip: "Catat satu keluaran berbeda per baris. Pakai satuan yang sama untuk target dan realisasi dalam baris itu. Untuk bukti, masukkan kode arsip yang disetujui tanpa data pribadi warga.",
    entry: "Keluaran",
    board: "Tinjauan program",
    cols: ["Keluaran", "Satuan", "Target", "Realisasi", "Bukti"],
    textCols: [0, 1, 4],
    optional: [4],
    rows: [
      ["Sesi pemilahan", "sesi", 4, 3, "Agenda simulasi A"],
      ["Logam terkumpul", "kg", 25, 30, "Rekap simulasi A"],
      ["Poster edukasi", "lembar", 10, 10, "-"],
    ],
    ref: [
      ["Sesi pemilahan", "sesi", 4, 4, "Agenda simulasi B"],
      ["Logam terkumpul", "kg", 25, 22, "Rekap simulasi B"],
      ["Poster edukasi", "lembar", 10, 8, "-"],
    ],
    metrics: [
      ["Target tercapai", ""],
      ["Di bawah target", ""],
      ["Tanpa bukti", ""],
    ],
    axis: ["Keluaran", "Capaian (%)"],
    fractional: true,
    solve(r) {
      const seen = new Set();
      const rows = r.map(([name, u, target, done, proof], i) => {
        requireEntry([name, u], i, [0, 1]);
        const id = name.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
        atRow(
          !seen.has(id),
          i,
          "Nama keluaran sudah dipakai. Bedakan kegiatan atau periodenya.",
        );
        seen.add(id);
        atRow(
          target > 0,
          i,
          "Masukkan target positif. Gunakan nol hanya untuk realisasi yang memang nol.",
        );
        const need = [
          done < target && "Tinjau selisih",
          proof === "-" && "Lengkapi bukti",
        ].filter(Boolean);
        return [
          name,
          u,
          target,
          done,
          proof,
          (100 * done) / target,
          Math.max(0, target - done),
          need.join(" · ") || "Target dan bukti tersedia",
        ];
      });
      const met = r.filter((v) => v[3] >= v[2]).length,
        missing = r.filter((v) => v[4] === "-").length;
      const pending = r.map((v) => v[3] < v[2] || v[4] === "-");
      return {
        rows,
        extra: ["Capaian (%)", "Sisa target", "Tinjauan"],
        pts: byIndex(rows, 5),
        pending,
        vals: [met, r.length - met, missing],
        traces: [
          "Jumlah keluaran dengan realisasi ≥ target.",
          `${r.length} keluaran − ${met} mencapai target.`,
          "Jumlah keluaran tanpa kode bukti, termasuk yang mencapai target.",
        ],
        method:
          "Capaian = 100 × realisasi / target. Sisa target = nilai yang lebih besar antara nol dan target dikurangi realisasi. Capaian di atas 100% tetap ditampilkan.",
        interpretation:
          "Satuan yang berbeda tidak dijumlahkan. Capaian keluaran belum menjelaskan dampak bagi warga. Tinjau kembali bersama mitra.",
        notice: pending.some(Boolean)
          ? "Ada target atau bukti yang perlu ditinjau. Satu keluaran dapat memerlukan keduanya."
          : "",
      };
    },
  },
  activity: {
    name: "Jurnal olahraga",
    short: "Olahraga",
    course: "Olahraga",
    base: "Aktivitas satu pekan",
    ask: "Bagaimana durasi aktivitas tersebar sepanjang pekan ini?",
    tip: "Gunakan hari 1–7 dari awal pekan yang sama. Catat sesi terpisah tanpa tumpang tindih. Masukkan menit aktif saja. Gunakan nama kegiatan dan catatan teknik tanpa informasi medis.",
    entry: "Sesi",
    board: "Catatan per sesi",
    cols: ["Hari", "Kegiatan", "Durasi (min)", "Refleksi"],
    textCols: [1, 3],
    optional: [3],
    hints: { 0: "Hari ke · 1–7", 2: "Menit aktif" },
    rows: [
      [1, "Jalan cepat", 20, "Langkah lebih teratur."],
      [3, "Bulu tangkis", 35, "Latih koordinasi langkah."],
      [3, "Jalan santai", 10, "-"],
      [6, "Bersepeda", 30, "Catat rute tanpa rincian lokasi."],
    ],
    ref: [
      [1, "Jalan cepat", 15, "Irama langkah stabil."],
      [4, "Bersepeda", 40, "-"],
      [7, "Jalan santai", 15, "Catat durasi tiap sesi."],
    ],
    metrics: [
      ["Waktu aktif", "min"],
      ["Hari tercatat", "hari"],
      ["Sesi", ""],
    ],
    axis: ["Hari ke", "Durasi tercatat (min)"],
    solve(r) {
      const days = Array(7).fill(0);
      const rows = r.map(([day, name, time, note], i) => {
        requireEntry([name], i, [0]);
        atRow(
          inRange(day, 1, 7) && inRange(time, 1, 1440),
          i,
          "Gunakan hari bulat 1–7 dan durasi positif dalam menit bulat.",
        );
        days[day - 1] += time;
        atRow(
          days[day - 1] <= 1440,
          i,
          "Total durasi harian melebihi 24 jam. Periksa sesi ganda.",
        );
        return [
          day,
          name,
          time,
          note,
          note === "-" ? "Lengkapi refleksi" : "Refleksi tercatat",
        ];
      });
      const active = days.filter(Boolean).length,
        pending = r.map((v) => v[3] === "-");
      return {
        rows,
        extra: ["Tinjauan"],
        pending,
        order: r.map((_, i) => i).sort((a, b) => r[a][0] - r[b][0]),
        pts: days.flatMap((v, i) => (v ? [[i + 1, v]] : [])),
        additional: {
          title: "Rekap pekan",
          head: ["Hari ke", "Menit tercatat"],
          rows: days.map((v, i) => [i + 1, v || "Belum dicatat"]),
        },
        vals: [days.reduce((a, b) => a + b, 0), active, r.length],
        traces: [
          days.filter(Boolean).map(compact).join(" + ") + " menit",
          "Jumlah hari dengan sekurangnya satu sesi.",
          "Jumlah sesi terpisah dalam satu pekan.",
        ],
        method:
          "Jumlahkan menit semua sesi pada hari yang sama. Grafik hanya memuat hari dengan entri.",
        interpretation:
          "Hari kosong berarti tidak ada catatan. Gunakan jurnal untuk mengingat kegiatan. Ringkasan ini tidak menilai kesehatan atau kebugaran.",
        notice: pending.some(Boolean) ? "Sebagian sesi belum memiliki refleksi." : "",
      };
    },
  },
};
for (const m of Object.values(commonCatalog)) {
  m.release = "R7";
  m.legacyOnly = true;
  m.discrete = true;
  m.scatter = true;
}
export { commonCatalog, principles };
