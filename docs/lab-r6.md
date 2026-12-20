# ThermoForge Lab R6 · Pendamping praktikum

Di [ThermoForge Lab](https://thermoforge-v1.streamlit.app/?page=calculation&module=thermoforge-lab), buka **Cari mata kuliah**, ketik kode seperti **MG2115** lalu pilih **Sketsa spesimen**. Pilih **Mulai contoh** untuk mengikuti contoh di bawah atau **Data sendiri** untuk mengisi tabel kosong. Jalur melalui katalog menyertakan asal kampus dan kode mata kuliah dalam laporan.

R6 menghubungkan 32 entri kurikulum dengan 12 latihan baru dan latihan interpolasi yang sudah tersedia. Satu mata kuliah dapat memakai beberapa latihan. Cakupan setiap latihan terbatas pada tugas yang disebutkan di sini. Contoh memakai data simulasi.

| Bidang | ITB | UPN Veteran Yogyakarta | ITS | Jumlah |
| --- | --- | --- | --- | ---: |
| Matematika | MA1101, MA1201, MG2113 | 1100013, 1160043, 1160712 | SM234101, SM234202, TL234309 | 9 |
| Fisika | FI1101, FI1201 | 1100023, 1160052 | SF234102, TL234310 | 6 |
| Penulisan ilmiah | WI2004, WI2005 | 1000132, 1000122, 1160252 | UG234912, UG234914 | 7 |
| Kerja praktik dan ekskursi | MG3090 | 1160081, 1160181, 1160522 | TL234737, TL234856, TL234857 | 7 |
| Gambar teknik | MG2115 | 1160722 | TL234102 | 3 |

Kode, semester dan tautan kurikulum tersimpan di [katalog](../app/studios/lab/courses.json). Empat belas entri yang saat itu di luar cakupan kini terhubung ke [latihan R7](lab-r7.md).

## Hitungan teknik

<a id="convert"></a>
### Konversi satuan

Pilih arah konversi pada tahap identitas. Satu tabel memakai satu pasangan satuan. Tersedia 16 pasangan dua arah, dari massa dan panjang sampai rapat massa dan tekanan. Satuan sumber pada judul kolom berkas harus cocok dengan pilihan satuan. Untuk suhu, K = °C + 273,15. Nilai 0, 25 dan 100 °C memberi 273,15, 298,15 dan 373,15 K. Suhu di bawah 0 K ditolak. Untuk selisih suhu, gunakan nilai ΔT yang sama dalam K dan °C.

Acuan satuan mengikuti [BIPM SI Brochure](https://www.bipm.org/en/publications/si-brochure) dan [NIST SP 811, Appendix B](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors).

<a id="calculus"></a>
### Gradien dan integral

Urutkan x secara ketat. Pada tiap selang, gradien garis penghubung adalah Δy/Δx. Trapesium menyumbang Δx × (y awal + y akhir)/2. Titik (0, −1), (1, 1), (3, 3) dan (4, 0) memberi luas bertanda 0 + 4 + 1,5 = **5,5** dan gradien rata-rata 1/4. Baris pertama belum memiliki selang. Angka ini memakai interpolasi linear antar titik. Untuk latihan interpolasi pada satu titik, buka juga modul komputasi melalui mata kuliah yang sama.

Acuan metode tersedia di [OpenStax Calculus 2, Numerical Integration](https://openstax.org/books/calculus-volume-2/pages/3-6-numerical-integration).

<a id="regression"></a>
### Regresi linear

Pilih x prediksi dalam rentang pengamatan. Garis kuadrat terkecil meminimalkan jumlah kuadrat residu dengan bobot sama. Empat pasangan (0, 1), (1, 3), (2, 4), (3, 8) memberi y = 2,2x + 0,7 dan R² ≈ 0,93077. Pada x = 2, prediksi 5,1 memberi residu −1,1. Periksa seluruh residu sebelum menafsirkan garis. Gunakan sedikitnya tiga pasangan dan variasi pada kedua sumbu.

Lihat [NIST Engineering Statistics Handbook, Linear Least Squares Regression](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd141.htm).

<a id="work"></a>
### Usaha gaya variabel

Masukkan komponen gaya sejajar arah gerak. Posisi meningkat dari 0 ke 10 lalu 20 mm dengan gaya 0, 100 dan 200 N. Luas dua trapesium dibagi 1.000 menghasilkan 0,5 + 1,5 = **2 J**. Gaya rata-rata terhadap perpindahan mencapai 100 N. Gaya yang berlawanan dengan arah gerak memberi kontribusi negatif. Pisahkan lintasan balik dengan orientasi sumbu yang sesuai.

Lihat [OpenStax University Physics 1, Work](https://openstax.org/books/university-physics-volume-1/pages/7-1-work).

## Fisika dan gambar

<a id="gas"></a>
### Isoterm gas ideal

Untuk satu mol gas ideal pada 300 K, tekanan pada 10 L sekitar 249,434 kPa dan pada 20 L sekitar 124,717 kPa. Dengan suhu tetap dan ekspansi reversibel, usaha oleh gas adalah nRT ln(V akhir/V awal) ≈ **1.728,94 J**. Tekanan memakai nRT/V dan 1 kPa·L = 1 J. Urutan volume menurun memberi kompresi dan usaha negatif. Garis pada grafik menghubungkan pengamatan. Usaha memakai integral analitik.

Acuan berasal dari [NIST, tetapan gas molar](https://physics.nist.gov/cgi-bin/cuu/Value?r) dan [OpenStax University Physics 2, Thermodynamic Processes](https://openstax.org/books/university-physics-volume-2/pages/3-4-thermodynamic-processes).

<a id="calorimetry"></a>
### Kalor sensibel

Satu benda per baris dengan kalor jenis rata-rata tetap. Logam 100 g dengan c = 0,45 J/(g·K) mendingin dari 120 ke 40 °C sehingga Q = mcΔT = −3.600 J. Air 100 g dengan c = 4,18 J/(g·K) menghangat dari 32 ke 40 °C dan menyerap 3.344 J. Jumlah **−256 J** hanya mencakup kedua benda. Periksa wadah dan lingkungan sebelum menyimpulkan sebab selisih. Metode ini mengabaikan kalor laten.

Lihat [OpenStax University Physics 2, Heat Transfer, Specific Heat, and Calorimetry](https://openstax.org/books/university-physics-volume-2/pages/1-4-heat-transfer-specific-heat-and-calorimetry).

<a id="drawing"></a>
### Sketsa spesimen

Pilih baris 1 di bawah bagian analisis. Silinder padat 80 mm × Ø20 mm pada skala 1 banding 2 digambar sepanjang 40 mm dengan diameter 10 mm. Angka dimensi di sketsa menampilkan ukuran sebenarnya. Luas penampang asli πd²/4 = 314,159 mm². Volume asli sekitar 25,133 cm³. Ubah skala untuk melihat ukuran kertas berubah sementara volume tetap. Sketsa menyesuaikan lebar layar. Laporan memuat sketsa baris terakhir dan tabel dimensi seluruh spesimen. Gunakan CAD untuk toleransi dan gambar produksi.

<a id="symbols"></a>
### Diagram pembagi aliran

Pilih kondisi operasi di bawah bagian analisis. Panah masuk membawa umpan F, lingkaran menandai pembagi, kedua panah keluar membawa A dan B. Umpan 50 t/h dengan 60% ke A memberi 30 t/h ke A dan 20 t/h ke B. Di baris berikutnya, 100 t/h dengan 45% ke A memberi 45 dan 55 t/h. Setiap baris diasumsikan tunak, tanpa akumulasi dan tanpa kehilangan. Simbol disederhanakan untuk membaca neraca massa.

## Laporan dan praktik

Kolom teks menerima satu baris hingga 240 karakter per sel. Pakai tanda minus tunggal untuk informasi opsional yang belum tersedia. Periksa pemetaan judul kolom sebelum impor CSV, TSV atau XLSX. Hasil pemeriksaan membantu penyuntingan. Penulis tetap memeriksa substansi, atribusi dan aturan kampus.

<a id="glossary"></a>
### Glosarium dua bahasa

Cari “feed” atau “umpan” pada hasil analisis. Glosarium mencocokkan padanan Indonesia dan Inggris serta menandai istilah berulang di setiap bahasa. Spasi berlebih dan kapital diabaikan. Contoh memiliki tiga pasangan unik dan dua entri lengkap. Istilah “kadar” masih memerlukan sumber. Penyaringan hanya memengaruhi tampilan tabel. Ekspor tetap memuat semua entri.

<a id="references"></a>
### Daftar sumber

Isi penulis, tahun empat digit, judul dan lokasi. Salin daftar ringkas dari hasil. Pasangan penulis, tahun dan judul yang sama merujuk nomor kemunculan pertama. Sumber BIPM dan arsip simulasi pada contoh menghasilkan dua sumber unik dengan satu lokasi belum tersedia. Cek DOI, ketersediaan berkas dan gaya sitasi secara manual.

<a id="figures"></a>
### Pemeriksaan gambar

Untuk setiap grafik dua sumbu, masukkan nomor mulai dari 1, keterangan, sumber dan kedua nama sumbu dengan satuan. Misalnya “Suhu (°C)” atau “Fraksi (1)”. Pada contoh, grafik pertama lolos lima pemeriksaan dan grafik kedua kekurangan sumber serta satuan suhu. Total 8 dari 10 unsur tersedia, yaitu **80%**. Pemeriksaan menggunakan isian penulis. Tinjau gambar aslinya untuk memastikan label, skala dan legenda sesuai.

<a id="fieldbook"></a>
### Catatan lapangan

Gunakan hari relatif, alias seperti **S-01**, pengamatan dan tindak lanjut. Dua baris contoh mencatat dua sampel tanpa bukti berkas. Gunakan hanya materi yang disetujui. Hapus nama orang, nama perusahaan, lokasi dan data sensitif sebelum mengetik atau mengimpor. Penyaring kontak hanya mengenali beberapa pola. Semua teks yang disimpan bisa muncul dalam proyek atau laporan.

Untuk mencocokkan berkas, pilih baris, centang izin lalu pilih bukti lokal hingga 10 MB. Browser menghitung [SHA-256 melalui Web Crypto](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest). Hanya sidik yang dicatat dalam kolom Bukti. Simpan berkas asli sendiri. Pilih kembali berkas untuk memeriksa kecocokan. Berkas berbeda tidak menimpa sidik lama. Isi tanda minus untuk melepaskan tautan. Sidik juga bisa mengidentifikasi berkas yang dikenal, jadi periksa izin sebelum membagikannya.

Tombol **Unggah data** mengimpor isi tabel sebagai data proyek. Gunakan **Hubungkan bukti lokal** untuk mencatat sidik tanpa mengunggah isi berkas bukti.
