# ThermoForge Lab R4 · panduan praktikum dan angka acuan

Buka [ThermoForge Lab](https://thermoforge-v1.streamlit.app/?page=calculation&module=thermoforge-lab), pilih **Cari mata kuliah**, lalu ketik kode di bawah. **Mulai contoh** membuka percobaan A. Pada langkah **Bandingkan**, tinjau percobaan B dan tulis penjelasan untuk selisihnya. Pilih **Data sendiri** untuk memakai hasil pengukuranmu.

Seluruh contoh A dan B merupakan simulasi buatan ThermoForge. Angka acuan memeriksa aritmetika, satuan dan perilaku pada batas model. Belum ada validasi menggunakan alat laboratorium atau penilaian pengajar. Gunakan data yang diizinkan untuk dibagikan dan ikuti prosedur laboratorium setempat. Ilustrasi hanya membantu mengenali alat dan spesimen.

## Paduan dan serbuk

<a id="alloy"></a>
### Seleksi paduan · MG4038

**Tugas.** Temukan baja yang memenuhi keempat ambang pada kondisi perlakuan dan pengujian yang sama. Catat asal data dan hak pakai setiap set kandidat. Baris harus berasal dari set dan kondisi yang kamu cantumkan.

Data simulasi TF-A untuk latihan seleksi paduan tersedia dengan [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Batas latihan adalah C ≤ 0,20% massa, Cr ≥ 12% massa, tegangan luluh ≥ 400 MPa dan perpanjangan ≥ 15%. Kandidat 1 dan 4 lolos. Hasilnya 2 dari 4 atau **50%**, dengan luluh tertinggi **460 MPa**. Kandidat 2 mencapai 580 MPa tetapi kandungan C dan perpanjangannya di luar syarat.

[Metadata steel_strength dari Matminer](https://github.com/hackingmaterials/matminer/blob/main/src/matminer/datasets/dataset_metadata.json) memberi contoh penamaan kolom komposisi dan sifat baja. Nilai latihan dibuat terpisah. Penyaringan ini tidak memprediksi sifat paduan baru.

<a id="critical"></a>
### Pemisahan logam kritis · MG4022

**Tugas.** Lacak neodimium pada dua tahap pemekatan tanpa penambahan padatan. Tentukan apakah kenaikan kadar diikuti kenaikan massa unsur.

Neraca mengikuti kekekalan massa kering dan massa unsur. Umpan 100 kg × 2% membawa 2 kg Nd. Produk pertama 40 kg × 4% membawa 1,6 kg, seluruhnya masuk ke tahap kedua. Produk akhir 10 kg × 14% membawa **1,4 kg**. Perolehan tahap kedua 1,4 / 1,6 = **87,5%**, sedangkan perolehan total 1,4 / 2 = **70%**. Kadar meningkat **7 kali**.

Residu kering 60 dan 30 kg masing-masing berkadar ⅔%. Keduanya membawa total 0,6 kg Nd. Periksa Δ massa dan Δ unsur setiap tahap secara terpisah. Angka dalam satuan oksida perlu dikonversi ke unsur terlebih dahulu. Model ini tidak memprediksi selektivitas kimia.

<a id="powder"></a>
### Densitas serbuk · MG4033

**Tugas.** Bandingkan porositas dan susut volume cincin sebelum dan sesudah sinter. Kurangi volume lubang tengah dari silinder luar.

Volume dalam cm³ adalah π(D² − d²)h / 4.000 jika dimensi dalam mm. Semua dimensi akhir pada contoh A menjadi 92% dari awal, sehingga susut volume = 100(1 − 0,92³) = **22,1312%**. Dengan massa 14 g dan densitas padat 8 g/cm³, densitas relatif akhirnya **95,3813%** dan porositas **4,6187%**.

[ASTM B962](https://store.astm.org/b0962-17.html) menjelaskan lingkup pengukuran densitas benda kompak dan sinter dengan prinsip Archimedes. Latihan ini memakai **geometri silinder ideal**. Untuk benda tak beraturan diperlukan metode ukur yang sesuai.

<a id="scale"></a>
### Oksidasi suhu tinggi · MG4036

**Tugas.** Cari interval penurunan massa dan jelaskan pengamatan tambahan yang diperlukan untuk menentukan penyebabnya.

Untuk area 10 cm², massa awal 10 g dan akhir 10,018 g, perubahan massa per luas adalah **1,8 mg/cm²**. Puncaknya **2 mg/cm²** pada jam keempat. Massa turun sekali antara jam keempat dan keenam. Periksa serpihan oksida, kemungkinan penguapan dan ketidakpastian alat.

[NASA Lewis, Cyclic Oxidation Testing and Modelling](https://ntrs.nasa.gov/citations/20000033849) membahas perubahan massa, pertumbuhan kerak dan pengelupasan selama siklus termal.

## Energi dan listrik

<a id="battery"></a>
### Siklus baterai · MG5048

**Tugas.** Jelaskan mengapa kapasitas yang tersedia dapat menurun meskipun sebagian besar muatan yang baru diisikan bisa diambil kembali.

Pada massa aktif 10 mg atau 0,010 g, kapasitas pertama 1,80 / 0,010 = 180 mAh/g. Siklus ke-50 memberikan 1,62 / 0,010 = **162 mAh/g**. Efisiensi coulombic = 100 × 1,62 / 1,65 = **98,18%**. Retensi = 100 × 1,62 / 1,80 = **90%**. Percobaan B mencapai 171 mAh/g dan retensi 95%. Selisih retensi adalah **5 poin persentase**.

Pertahankan basis massa, rentang tegangan, laju, suhu dan siklus acuan. [DoITPoMS, Battery characteristics](https://www.doitpoms.ac.uk/tlplib/batteries/battery_characteristics.php) menjelaskan kapasitas. [PV Education, Battery Efficiency](https://www.pveducation.org/pvcdrom/battery-characteristics/battery-efficiency) membedakan efisiensi muatan dan energi.

<a id="engine"></a>
### Efisiensi mesin kalor · TL234208

**Tugas.** Periksa apakah panas masuk dan keluar memenuhi neraca energi dan batas dua reservoir ideal.

Pada siklus akhir 100 kJ masuk dan 60 kJ keluar. Kerja bersih **40 kJ**, efisiensi **40%**. Untuk 600 K dan 300 K, batas Carnot 100 × (1 − 300/600) = **50%**. Jika panas keluar diubah menjadi 40 kJ, efisiensi hitung 60% melampaui batas, sehingga aplikasi meminta koreksi.

Rujuk OpenStax, [Heat Engines](https://openstax.org/books/university-physics-volume-2/pages/4-2-heat-engines) dan [The Carnot Cycle](https://openstax.org/books/university-physics-volume-2/pages/4-5-the-carnot-cycle).

<a id="resistivity"></a>
### Resistivitas listrik · TL234542

**Tugas.** Periksa konsistensi resistivitas saat arus berubah pada suhu tetap. Ukur tegangan di antara kontak dalam.

Dengan V = 1,68 mV, I = 1 A, luas 1 mm² dan panjang 100 mm, ρ = (V/I)A/L = **16,8 nΩ·m**. Konduktivitas = 1/ρ ≈ **59,52 MS/m**. Ini konsisten dengan nilai tembaga pada 20 °C di [OpenStax, Resistivity and Resistance](https://openstax.org/books/university-physics-volume-2/pages/9-3-resistivity-and-resistance). Rumus berlaku untuk batang seragam. Probe permukaan lembaran memerlukan model geometri lain.

<a id="magnetic"></a>
### Kurva magnetisasi · TL234544

**Tugas.** Bandingkan rasio B/H pada medan yang sama untuk dua inti toroid tipis tanpa celah.

Pada 100 lilitan, arus 0,4 A dan lintasan 0,1 m, H ≈ NI/ℓ = **400 A/m**. Jika B = 65 mT, permeabilitas relatif sekan = 0,065 / (μ₀ × 400) ≈ **129,31** dengan μ₀ ≈ 4π × 10⁻⁷ H/m. Perhitungan memakai satu cabang magnetisasi.

Rujuk OpenStax, [Solenoids and Toroids](https://openstax.org/books/university-physics-volume-2/pages/12-6-solenoids-and-toroids) dan [Magnetism in Matter](https://openstax.org/books/university-physics-volume-2/pages/12-7-magnetism-in-matter).

## Material dan mutu

<a id="composite"></a>
### Modulus komposit · TL234851

**Tugas.** Periksa pengaruh fraksi volume terhadap dua model ideal untuk serat searah tanpa pori.

Serat 27 g / 1,8 g/cm³ memberi 15 cm³ dan matriks 6 g / 1,2 g/cm³ memberi 5 cm³. Fraksi serat **75%**. Model Voigt memberi 0,75 × 230 + 0,25 × 3 = **173,25 GPa**. Model Reuss memberi 1 / (0,75/230 + 0,25/3) ≈ **11,55 GPa**. Kedua batas ini memiliki asumsi pembebanan berbeda. Hindari memakai nilai Reuss sebagai hasil ukur transversal.

Rujuk [DoITPoMS, Mechanics of Fibre-reinforced Composites](https://www.doitpoms.ac.uk/tlplib/fibre_composites/printall.php).

<a id="ceramic"></a>
### Porositas terbuka · TL234422

**Tugas.** Bandingkan pori yang dapat diisi air, serapan berbasis massa dan densitas curah spesimen keramik.

Spesimen pertama memiliki massa kering 100 g, jenuh 110 g dan terendam 60 g. Dengan densitas air acuan 1 g/cm³, volume curah 50 cm³. Porositas terbuka 10/50 = **20%**, serapan 10/100 = **10%**, densitas 100/50 = **2 g/cm³**. Rerata tiga spesimen adalah 20%, 10,016% dan 2 g/cm³. Perhatikan perbedaan antara merata-ratakan rasio dan membagi dua jumlah.

Rujuk [lingkup ASTM C20](https://store.astm.org/c0020-00r22.html). Benda harus jenuh dan stabil dalam air. Latihan tidak menyatakan pemenuhan standar pengujian.

<a id="creep"></a>
### Rayapan polimer · TL234545

**Tugas.** Pisahkan perpanjangan sesaat dari tambahan selama 24 jam pada tegangan nominal tetap.

Panjang awal 50 mm menjadi 50,25 mm setelah pembebanan, lalu 50,75 mm. Regangan total akhir **1,5%**, tambahan **1 poin persentase**, modulus rayapan 10 MPa / 0,015 ≈ **666,67 MPa**. Gunakan hanya rentang waktu pengamatan.

Rujuk [lingkup ASTM D2990](https://store.astm.org/d2990-17.html) untuk konteks pengujian rayapan plastik.

<a id="xbar"></a>
### Peta kendali X̄ · TL234858

**Tugas.** Pada pilihan kelas kontrol kualitas, tentukan subgrup yang memerlukan investigasi. Gunakan μ dan σ individu yang diketahui dari periode stabil. Periksa sebaran dan independensi sebelum menafsirkan titik.

Empat diameter per subgrup menghasilkan galat baku 0,1 / √4 = 0,05 mm. Batas 20 ± 3 × 0,05 mm adalah **19,85 dan 20,15 mm**. Hanya rerata subgrup ketiga, 20,20 mm, melewati batas. Sinyal kendali memicu pemeriksaan proses. Keputusan penerimaan produk memerlukan spesifikasi terpisah.

Rujuk [NIST/SEMATECH, Shewhart charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm). Latihan memakai σ yang sudah diketahui untuk menghindari estimasi dari subgrup pendek yang sama.
