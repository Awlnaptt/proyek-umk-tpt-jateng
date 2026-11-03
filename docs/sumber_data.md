# Daftar Sumber Data — Apa yang Harus Diunduh

**Terakhir diperbarui:** 2026-11-03

Status verifikasi tiap tautan ditandai:
- ✅ **Terverifikasi** — tautan muncul di hasil pencarian saat dokumen ini dibuat
- ⚠️ **Perlu dicek sendiri** — polanya benar, URL persisnya belum diverifikasi

> Catatan: BPS mengubah struktur URL tabelnya dari waktu ke waktu (id tabel ter-encode base64). Kalau tautan mati, cari lewat menu **Subjek → Tenaga Kerja** di situs BPS Jateng.

---

## A. Prioritas 1 — Variabel inti

### A1. TPT menurut Kabupaten/Kota ✅
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/NjQjMg==/tingkat-pengangguran-terbuka--tpt--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html
- **Yang diambil:** TPT per kabupaten/kota, 2015–2025
- **Format:** Excel/CSV, unduh per tahun
- **Simpan sebagai:** `data/raw/tpt/tpt_jateng_<tahun>.xlsx`
- **Periksa saat mengunduh:** periode Sakernas (Februari atau Agustus) tercantum di judul atau catatan kaki tabel. Catat di log.

### A2. TPAK menurut Kabupaten/Kota ✅ (diverifikasi 2026-11-03)
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/NjMjMg==/tingkat-partisipasi-angkatan-kerja-tpak-.html
- **Judul tabel:** Tingkat Partisipasi Angkatan Kerja (TPAK) di Provinsi Jawa Tengah (Persen)
- **Cakupan:** 35 kabupaten/kota + baris provinsi 3300. Format identik dengan A1, jadi parser yang sama bisa dipakai tanpa perubahan.
- **Tahun tersedia:** 2007–2015 dan 2017–2025. **2016 juga tidak ada di sini** — sama persis dengan A1, menguatkan kesimpulan bahwa 2016 memang tidak diterbitkan.
- **Simpan sebagai:** `data/raw/tpak/tpak_jateng_<tahun>.csv`

> **Tautan lama yang rusak.** Tabel gabungan "TPT dan TPAK menurut Kabupaten/Kota"
> (`statistics-table/3/V2pOVWJWcHJURGg0U2pONFJYaExhVXB0TUhacVFUMDkjMw==/...`) mengembalikan
> "Gagal Memuat Tabel". Tautan "Tabel Terkait" di halaman A1 yang menuju ke sana juga rusak
> di sisi BPS — href-nya terbentuk sebagai `statistics-tableundefined`. Jangan dipakai.
> TPAK diambil dari tabel terpisah di atas.

### A3. UMK menurut Kabupaten/Kota — sumber BPS ✅
- **URL:** https://jateng.bps.go.id/indicator/6/708/1/upah-minimum-kabupaten-kota-di-provinsi-jawa-tengah.html
- **Fungsi:** pembanding silang, bukan sumber utama
- **Simpan sebagai:** `data/raw/umk/umk_bps_<rentang_tahun>.xlsx`

### A4. UMK — sumber otoritatif (SK Gubernur) ✅
- **Portal:** https://jdih.jatengprov.go.id — cari "Upah Minimum"
- **Contoh terverifikasi:**
  - UMK 2023 → SK 561/54 Tahun 2022: https://jdih.jatengprov.go.id/produk_hukum/kepgub/sk_561-54_th_2022.pdf
  - UMK 2024 → SK 561/57 Tahun 2023: https://jdih.jatengprov.go.id/produk_hukum/kepgub/SK_561-57_th_2023.pdf
  - UMK 2025 → SK 561/45 Tahun 2024
  - UMK 2021 → SK 561/61 & 561/62 Tahun 2020
- **Pola penamaan:** `SK_561-<nomor>_th_<tahun_terbit>.pdf`. Nomornya tidak berurutan, jadi harus dicari satu per satu.
- **Simpan sebagai:** `data/raw/umk/sk_umk_<tahun_berlaku>.pdf`
- **PERINGATAN:** nama file memakai **tahun berlaku**, bukan tahun terbit SK. SK terbit November tahun sebelumnya. Salah di sini = seluruh seri UMK bergeser satu tahun.
- **Beban kerja:** 11 PDF, daftarnya di lampiran. Estimasi 2–3 jam entri manual, atau coba `pdfplumber`/`camelot` untuk ekstraksi tabel.

### A5. IHK Jawa Tengah ⚠️
- **Lokasi:** BPS Jateng → Subjek → **Inflasi / Indeks Harga Konsumen**
- **Yang diambil:** IHK tahunan tingkat provinsi, 2015–2025
- **Simpan sebagai:** `data/raw/ihk/ihk_jateng_2015_2025.xlsx`
- **Wajib dicatat:** tahun dasar indeks (mis. 2012=100, 2018=100, 2022=100). Kalau periodemu melewati pergantian tahun dasar, seri harus disambung dulu.

### A6. PDRB ADHK per Kabupaten/Kota ⚠️
- **Lokasi:** BPS Jateng → Subjek → **Produk Domestik Regional Bruto**
- **Yang diambil:** PDRB **atas dasar harga konstan** menurut kabupaten/kota + jumlah penduduk (untuk menghitung per kapita)
- **Simpan sebagai:** `data/raw/pdrb/pdrb_adhk_kabkota_2015_2025.xlsx`
- **Jangan tertukar:** ADHB (harga berlaku) ≠ ADHK (harga konstan). Pakai ADHK.

### A7. Master kode wilayah BPS ⚠️
- **Yang dicari:** daftar kode wilayah 4 digit untuk 35 kabupaten/kota Jawa Tengah (prefiks `33xx`)
- **Alternatif:** tabel mana pun dari BPS Jateng yang mencantumkan kode dan nama; buat master-nya sendiri sekali, lalu pakai terus
- **Simpan sebagai:** `data/raw/master/kode_wilayah_jateng.csv`
- **Ini file pertama yang harus kamu buat.** Semua join bergantung padanya.

---

## B. Prioritas 2 — Konteks & pembanding

### B1. Publikasi BPS: Analisis Upah Minimum Regional dan Pengangguran 2020–2024 ✅
- **URL:** https://jateng.bps.go.id/id/publication/2024/12/30/774b6be7fea31aae95a8821d/ringkasan--ekslusif--analisis--upah--minimum--regional--dan-pengangguran-2020-2024.html
- **Baca ini sebelum mulai menganalisis.** BPS Jateng sendiri sudah menerbitkan analisis keterkaitan kebijakan upah minimum dengan dinamika pengangguran di Jawa Tengah. Dampaknya untuk projectmu: (a) kerangka dan definisi mereka bisa kamu pakai sebagai rujukan, (b) temuanmu bisa dibandingkan dengan temuan mereka, (c) kamu tidak boleh mengklaim ini pertanyaan yang belum pernah dilihat orang.

### B2. Open Data Jawa Tengah ✅
- **URL:** https://data.jatengprov.go.id
- **Fungsi:** dataset pelengkap (ketenagakerjaan, industri, kemiskinan); kualitas bervariasi, periksa dulu sebelum dipakai

### B3. Batas wilayah untuk peta ⚠️
- **Yang dicari:** GeoJSON/shapefile batas kabupaten/kota Indonesia level 2
- **Kandidat:** Geoportal Indonesia (Badan Informasi Geospasial), atau repositori GeoJSON Indonesia di GitHub
- **Simpan sebagai:** `data/raw/geo/kabkota_jateng.geojson`
- **Wajib periksa:** properti kode wilayah di GeoJSON harus bisa dicocokkan dengan `kode_wilayah` 4 digit milikmu. Kalau tidak cocok, buat tabel pemetaan manual — jangan memaksakan join berbasis nama.

---

## C. Urutan pengerjaan yang disarankan

| Urutan | Tugas | Estimasi |
|---|---|---|
| 1 | A7 — master kode wilayah | 1 jam |
| 2 | A1/A2 — TPT & TPAK | 2–3 jam |
| 3 | A4 — 11 PDF SK Gubernur | 3–4 jam |
| 4 | A3 — UMK versi BPS, lalu bandingkan dengan A4 | 1 jam |
| 5 | A5 — IHK | 1 jam |
| 6 | A6 — PDRB & penduduk | 2 jam |
| 7 | B3 — GeoJSON | 1–2 jam |
| 8 | B1 — baca publikasi BPS | 2 jam |

**Total realistis: 2–3 hari kerja penuh.** Kalau estimasimu lebih cepat dari ini, estimasimu belum memperhitungkan pekerjaan merapikan data.

---

## D. Log unduhan

Isi tabel ini **saat** mengunduh, bukan sesudahnya. Tanpa ini, tiga minggu lagi kamu tidak akan ingat dari mana sebuah file berasal.

| Tanggal | Kode | Sumber | Rentang tahun | Nama file | Catatan |
|---|---|---|---|---|---|
| | | | | | |

---

## Lampiran — Daftar SK UMK yang perlu dicari

| UMK tahun berlaku | SK terbit tahun | Status |
|---|---|---|
| 2015 | 2014 | belum |
| 2016 | 2015 | belum |
| 2017 | 2016 | belum |
| 2018 | 2017 | belum |
| 2019 | 2018 | belum |
| 2020 | 2019 | belum |
| 2021 | 2020 | nomor 561/61 & 561/62 |
| 2022 | 2021 | belum |
| 2023 | 2022 | nomor 561/54 ✅ |
| 2024 | 2023 | nomor 561/57 ✅ |
| 2025 | 2024 | nomor 561/45 |
| 2026 | 2025 | belum — cek apakah sudah terbit |
