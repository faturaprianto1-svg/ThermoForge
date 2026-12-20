# ThermoForge Lab R5 · dari data terbitan ke laporan

Buka [ThermoForge Lab](https://thermoforge-v1.streamlit.app/?page=calculation&module=thermoforge-lab), pilih **Cari mata kuliah** dan ketik kode yang tertera di bawah. **Mulai contoh** membuka data simulasi A. Di **Bandingkan**, pilih B atau proyek tersimpan dengan dasar pengukuran yang cocok.

Untuk menelaah dua laporan, buat satu proyek **Data sendiri** per sumber. Rekam judul singkat atau DOI beserta nomor tabel atau gambar. Tandai angka yang dibaca dari grafik sebagai perkiraan. Pertahankan berkas asli dan catat satuannya. Gunakan nol bila sumber memang melaporkan nol. Jika suatu besaran wajib tidak dilaporkan, jangan menarik kesimpulan darinya.

Semua ilustrasi dibuat untuk navigasi. Semua contoh A dan B merupakan simulasi untuk memeriksa hitungan. Data hasil praktikum atau artikel tetap harus berasal dari pengguna. Contoh ini belum divalidasi melalui pengujian laboratorium.

## Biometalurgi

<a id="water"></a>
### Beban logam terlarut · ITB MG4025

#### Pertanyaan
Bagaimana konsentrasi Cu dapat turun separuh sementara massa Cu yang keluar tetap sama?

#### Hitungan acuan
Massa logam dalam mg adalah volume dalam L dikalikan konsentrasi dalam mg/L. Pada pasangan pertama 100 L × 5 mg/L menghasilkan 500 mg masuk dan 100 L × 2 mg/L menghasilkan 200 mg keluar. Pada pasangan kedua 50 L × 10 mg/L dan 100 L × 5 mg/L sama-sama membawa 500 mg. Kedua aliran terpisah itu bersama-sama memberikan 1.000 mg masuk dan 700 mg keluar. Penurunan beban = 100 × (1.000 − 700) / 1.000 = **30%**.

Pembobotan mengikuti massa. Untuk pembacaan berulang pada air yang sama, jangan menjumlahkan semua pembacaan sebagai aliran terpisah. Penurunan massa terlarut saja tidak membuktikan penyebab atau tujuan perpindahan unsur. [OpenStax Chemistry 2e §3.4](https://openstax.org/books/chemistry-2e/pages/3-4-other-units-for-solution-concentrations) membahas pilihan satuan konsentrasi.

<a id="pitting"></a>
### Faktor sumuran · ITB MG4037

#### Pertanyaan
Apakah kupon dengan sumuran terdalam selalu mempunyai faktor sumuran tertinggi?

#### Hitungan acuan
Penetrasi setara (µm) = 10 × massa hilang (mg) / [densitas (g/cm³) × luas (cm²)]. Untuk kupon ketiga, 10 × 117 / (7,8 × 10) = **15 µm**. Kedalaman maksimum terukur 60 µm menghasilkan faktor **4**. Bandingkan dengan kupon kedua yang memiliki penetrasi setara 20 µm dan faktor 55 / 20 = 2,75.

Periksa bahwa kedua kedalaman memakai permukaan acuan yang sama. Penetrasi rata-rata yang bernilai nol membuat rasio tidak terdefinisi. Bukti bentuk kerusakan saja tidak mengidentifikasi penyebab biologis. Lihat [definisi faktor sumuran AMPP](https://www.ampp.org/technical-research/what-is-corrosion/forms-of-corrosion/pitting-corrosion) dan [lingkup ASTM G46](https://store.astm.org/g0046-21.html).

<a id="fractions"></a>
### Distribusi unsur · UPN 1160513

#### Pertanyaan
Apakah penjumlahan semua fraksi dalam laporan menjelaskan massa awal unsur?

#### Hitungan acuan
Untuk satu unsur, massa tercatat adalah jumlah massa terlarut, massa unsur dalam residu dan massa unsur dalam fraksi terukur lain. Gunakan kategori yang saling terpisah. Neraca pertama memuat 60 + 34 + 6 = 100 mg dari 100 mg awal. Neraca kedua memuat 90 + 48 + 9 = 147 mg dari 150 mg. Dari dua pengamatan independen, persentase terlarut berbobot massa adalah 100 × 150 / 250 = **60%**. Sebanyak 247 / 250 = **98,8%** tercatat. Selisih **+3 mg** perlu dijelaskan.

Ini penerapan kekekalan massa unsur pada batas pelaporan. Selisih negatif berarti jumlah fraksi melebihi masukan. Periksa penghitungan ganda, satuan dan ketelitian data. Dua selisih yang berlawanan arah dapat saling menutup di total.

<a id="selectivity"></a>
### Selektivitas bioflotasi · UPN 1160523

#### Pertanyaan
Bagaimana perubahan perolehan mineral target dibandingkan dengan pengotor pada dua hasil terbitan?

#### Hitungan acuan
Untuk umpan kering F, fraksi target f, massa konsentrat C dan fraksi target di konsentrat c, perolehan target = 100 Cc / (Ff). Perolehan pengotor = 100 C(1 − c) / [F(1 − f)]. Selisih adalah perolehan target dikurangi perolehan pengotor dalam poin persentase.

Pada baris ketiga, umpan 100 g mengandung 20 g target dan 80 g pengotor. Konsentrat 28 g dengan 60% target membawa 16,8 g target dan 11,2 g pengotor. Perolehannya **84%** dan **14%**. Selisihnya **70 poin persentase**.

Ini neraca dua mineral. Kadar unsur saja belum menyatakan kadar mineral. Periksa kesetaraan umpan, basis kadar dan identitas kedua komponen sebelum membandingkan. Selisih tertinggi di tabel tidak membuktikan sebab perubahan atau kelayakan ekonomi.

## Bahan dan lingkungan

<a id="sharing"></a>
### Pembagian beban · UPN 1160863 dan ITS TL234419

#### Pertanyaan
Mengapa bagian beban yang dipikul pelat berubah meskipun gaya luarnya tetap?

#### Hitungan acuan
Untuk dua batang sejajar dengan panjang awal dan pemanjangan yang sama, kekakuan aksial k = EA/L. Fraksi beban pelat = (EA) pelat / [(EA) pelat + (EA) penopang]. Spesimen terakhir memiliki nilai EA sebanding dengan 150 × 20 dan 20 × 100. Bagian pelat **60%** dari 1.000 N, sehingga gaya pada pelat dan penopang adalah **600 dan 400 N**. Periksa apakah keduanya menjumlah ke gaya luar.

Model sederhana mengasumsikan respons elastis linier dan tumpuan kaku. Model ini mengabaikan kontak kompleks, slip dan pembebanan lentur. Batasi kesimpulan pada mekanika batang ideal. Lihat [OpenStax, Stress, Strain, and Elastic Modulus](https://openstax.org/books/university-physics-volume-1/pages/12-3-stress-strain-and-elastic-modulus).

<a id="wear"></a>
### Keausan geser · UPN 1160863 dan ITS TL234419

#### Pertanyaan
Berapa volume yang hilang per satuan beban normal dan jarak?

#### Hitungan acuan
Selisih massa 2.500 − 2.497,75 = 2,25 mg. Densitas 4,5 g/cm³ sama dengan 4,5 mg/mm³. Volume yang hilang = 2,25 / 4,5 = **0,5 mm³**. Bagi volume dengan 10 N × 500 m untuk mendapatkan **0,0001 mm³/(N·m)**. Pada jarak nol nilai spesifik belum tersedia.

Perbandingan memakai pasangan kontak dan rentang jarak yang sama. Periksa transfer material, endapan dan ketelitian timbangan. Lihat [lingkup ASTM G99](https://store.astm.org/g0099-23.html). Penghitungan data geser ini tidak menyatakan kesesuaian standar ataupun kinerja klinis.

<a id="diversity"></a>
### Keragaman jenis · ITS TL234312

#### Pertanyaan
Dua petak memiliki empat jenis pohon dan masing-masing 40 individu. Mengapa nilai H′ dapat berbeda?

#### Hitungan acuan
Untuk proporsi individu pᵢ, H′ = −Σ pᵢ ln pᵢ. Kontribusi untuk pᵢ = 0 adalah nol. Kemerataan J′ = H′/ln S dengan S jumlah jenis berkelimpahan positif. Data A berisi 10, 10, 10 dan 10 individu. H′ = ln 4 ≈ **1,38629 nat**, J′ = **1**. Data B berisi 28, 4, 4 dan 4 individu. H′ ≈ **0,94045 nat**, J′ ≈ **0,67839**. Pada satu jenis teramati, H′ = 0 dan J′ tidak terdefinisi.

Untuk cek independen, masukkan 25, 15, 40, 20 individu dan cocokkan dengan [NIST Dataplot, Shannon Diversity Index](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/shannon.htm). H′ ≈ 1,319545 dan J′ ≈ 0,9518508. Gunakan kunci kode, luas dan upaya pengamatan sebanding.

<a id="marine"></a>
### Peta ketebalan pelat · ITS TL234854

#### Pertanyaan
Apakah titik yang paling tipis juga mengalami penipisan terbesar?

#### Hitungan acuan
Pada kisi 3 × 4, sebelas dari dua belas lokasi memiliki pasangan bacaan, sehingga cakupan **91,67%**. Lokasi baris 3 kolom 3 belum diukur dan tetap kosong. Ketebalan minimum **8,9 mm** berada di baris 3 kolom 2. Pilih titik 6 di baris 2 kolom 2. Perubahan 10,0 → 9,1 mm memberikan penipisan terbesar **0,9 mm**.

Susut bertanda = tebal awal − tebal akhir. Kalikan dengan 12 / selang bulan untuk menyatakan perubahan per tahun selama interval tersebut. Untuk dua pembacaan dengan batas galat absolut masing-masing 0,05 mm, selisih sampai 0,10 mm berada dalam batas gabungan terburuk. Batas konservatif ini tidak menyatakan tingkat kepercayaan statistik. Warna menunjukkan besar susut relatif pada setiap peta. Bandingkan angka dan lokasi yang sama antarproyek.

Lihat [lingkup ASTM E797/E797M](https://store.astm.org/e0797_e0797m-21.html) untuk konteks pengukuran ultrasonik. Peta hanya merangkum bacaan yang dimasukkan. Penilaian kelayakan, umur sisa dan keputusan operasi memerlukan pemeriksaan profesional.
