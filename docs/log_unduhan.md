# Log Unduhan

Isi tabel ini **saat** mengunduh, bukan sesudahnya.

Kolom `periode_sakernas` wajib diisi untuk TPT dan TPAK. Angka dari Sakernas Februari
dan Agustus tidak boleh dicampur antar tahun.

Daftar apa yang harus diunduh beserta tautannya ada di `docs/sumber_data.md` — dokumen
itu satu-satunya daftar sumber. Dokumen ini hanya catatan apa yang **sudah** diunduh.

---

## Sudah diunduh

| Tanggal | Kode | Sumber | Tahun | Nama file | Periode Sakernas | Catatan |
|---|---|---|---|---|---|---|
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2025 | `tpt_jateng_2025.csv` | **Agustus** | Unduhan CSV resmi. Halaman menyatakan terakhir diperbarui 6 November 2025. Nilai dicocokkan dengan tampilan situs: nol selisih. |
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2015, 2017–2024 | `tpt_jateng_<tahun>.csv` | **Agustus** | Sembilan file, diunduh satu per satu. Semua lolos parser: 35 kabupaten/kota per tahun, nol nilai kosong. |
| 2026-11-03 | A2 | BPS Jateng — Tabel Statistik TPAK | 2017–2025 | `tpak_jateng_<tahun>.csv` | **Agustus** | Sembilan file. Format identik dengan A1, parser yang sama dipakai tanpa perubahan. 2016 juga tidak tersedia di tabel ini. |

---

## Daftar tunggu

### Tahap 1 — selesai

- [x] **GeoJSON** — `data/raw/geo/kabkota_jateng.geojson`, 1,20 MB, 35 fitur.
      Kode wilayah di sumber memakai titik (`33.01`); dinormalkan oleh
      `src/siapkan_geo.py`. Join ke panel cocok 35/35.
- [ ] Periode Sakernas — PDF *Keadaan Angkatan Kerja Agustus 2024* sudah diunduh,
      tinggal dibaca dan dicatat di bagian bawah dokumen ini

### Tahap 2 — selesai

- [x] **UMK 2016–2025** — 10 CSV, tabel BPS 708. Terverifikasi: 350 baris, 35 wilayah,
      nol kosong, Rp 1.341.000–3.454.827, satuan rupiah per bulan. Kota Semarang 2025
      cocok dengan sumber independen; kenaikan 2024→2025 tepat 6,5%.
- [x] **Deflator 2017–2025** — `data/raw/ihk/inflasi_jateng.csv`, 9 angka inflasi
      tahun kalender, **semuanya berstatus terbit** dengan `sumber_url` per baris.
      2019 dan 2021 semula dihitung dari rasio IHK lalu dikonfirmasi ke rilis BPS:
      2021 cocok persis, 2019 ternyata 2,81% bukan 2,80%.
- [ ] Verifikasi silang UMK 2024 ke SK 561/57 Th 2023 — PDF sudah diunduh
- [ ] Verifikasi silang UMK 2025 ke SK 561/45 Th 2024 — PDF sudah diunduh

### Tahap 3 — selesai

- [x] **PDRB ADHK 2017–2023** — 7 CSV level. Total provinsi menghasilkan pertumbuhan
      −2,63% (2020), 3,36% (2021), 5,30% (2022), 4,99% (2023), cocok persis dengan
      Tabel 2.5 publikasi Tinjauan PDRB 2024.
- [x] **PDRB 2024 — TURUNAN, bukan unduhan.** Dirantai dari level 2023 memakai laju
      pertumbuhan di `data/raw/pdrb_laju/laju_pdrb_2024.csv`. Agregat hasil perantaian
      4,77%, sama dengan angka resmi (selisih 0,004 pp). Lihat `keterbatasan.md` 13.
- [x] **Jumlah penduduk 2017–2025** — 9 CSV. ⚠️ patahan sensus, `keterbatasan.md` 12,
      sekarang dikonfirmasi oleh teks BPS sendiri.
- [ ] Publikasi pembanding BPS (B1) dibaca

### Status pipeline

Jalan penuh dari `data/raw/` sampai panel final: **315 baris, 2017–2025, validasi lolos,
20 tes lolos.**

## Catatan wajib untuk tiap PDF SK Gubernur

Hanya berlaku untuk dua PDF verifikasi di Tahap 2. UMK utama diambil dari tabel BPS,
bukan dari PDF.

Nomor SK **tidak cukup** untuk mengenali dokumennya. Tiap November diterbitkan beberapa
SK upah minimum berdekatan nomornya tetapi beda jenis: UMP (satu angka provinsi), UMK
(35 angka kabupaten/kota), dan UMSK (sektoral). Lihat kotak jebakan di `sumber_data.md`
bagian A4b.

Untuk tiap PDF yang kamu unduh, catat di tabel ini:

| Nama file | Nomor SK | **Judul lengkap di halaman pertama** | Jumlah baris daerah | Tahun berlaku |
|---|---|---|---|---|
| | | | | |

Kolom "judul lengkap" dan "jumlah baris" itu yang membuktikan kamu mengambil dokumen
yang benar. Judulnya harus memuat frasa **"35 Kabupaten/Kota"** dan tahun berlakunya,
dan barisnya harus tepat 35.

---

## Catatan pencocokan BPS vs SK Gubernur

**Keputusan sumber:** tabel BPS dipakai sebagai sumber utama, SK Gubernur sebagai
penengah. Lihat `sumber_data.md` A4-v.

### Judul tiap PDF SK — diperiksa, keduanya benar

| Nama file | Nomor SK | Judul halaman pertama | Baris daerah | Berlaku |
|---|---|---|---|---|
| `SK_561-57_th_2023.pdf` | 561/57 Th 2023 | "UPAH MINIMUM PADA 35 (TIGA PULUH LIMA) KABUPATEN/KOTA DI PROVINSI JAWA TENGAH TAHUN 2024" | 35 | 2024 |
| `sk_561-45_th_2024.pdf` | 561/45 Th 2024 | "UPAH MINIMUM KABUPATEN/KOTA PADA 35 (TIGA PULUH LIMA) KABUPATEN/KOTA DAN UPAH MINIMUM SEKTORAL KABUPATEN/KOTA DI PROVINSI JAWA TENGAH TAHUN 2025" | 35 | 2025 |

Keduanya memuat frasa "35 Kabupaten/Kota" dan tahun berlakunya. SK 561/45 juga memuat
LAMPIRAN II berisi upah minimum **sektoral** — yang dipakai hanya LAMPIRAN I (UMK).

### UMK 2025 — nol selisih ✅

Ke-35 nilai cocok setelah SK dibulatkan ke rupiah terdekat. SK mencantumkan sen
(mis. Kabupaten Kebumen Rp2.259.873,**55**), BPS membulatkannya (2.259.874).
Pembulatan BPS benar; sepuluh "selisih Rp 1" yang muncul di percobaan pertama adalah
kesalahan pembacaan sen, bukan perbedaan data.

### UMK 2024 — SATU KESALAHAN DI TABEL BPS ⚠️

| Daerah | Tabel BPS 708 | SK 561/57 Th 2023 | Selisih |
|---|---|---|---|
| Kabupaten Klaten (3310) | 2.224.012 | **2.244.012** | Rp 20.000 |

Digit tertukar: 2.2**44**.012 menjadi 2.2**24**.012. Tiga puluh empat daerah lain cocok persis.

**Bukti bahwa SK yang benar, bukan BPS.** Kenaikan UMK 2025 ditetapkan seragam
+6,5% secara nasional, dan nilai BPS untuk Klaten 2025 adalah 2.389.873.

```
versi SK  2.244.012 x 1,065 = 2.389.872,78  -> dibulatkan 2.389.873  ✅ cocok
versi BPS 2.224.012 x 1,065 = 2.368.572,78  -> tidak cocok
```

Jadi angka BPS 2024 tidak konsisten dengan angka BPS 2025 sendiri, sementara angka SK
konsisten dengan keduanya. Nilai SK yang dipakai.

**Cara koreksinya diterapkan.** Berkas mentah `data/raw/umk/umk_jateng_2024.csv`
**tidak diubah** — ia harus tetap identik dengan unduhan BPS supaya bisa diulang dan
dicocokkan siapa pun. Koreksinya ada di `data/raw/umk_koreksi/koreksi_umk.csv` beserta
alasan dan tautan sumbernya, diterapkan oleh `_terapkan_koreksi()` di `src/ekstrak.py`,
dan dicetak sebagai `KOREKSI 3310/2024` setiap pipeline jalan.

Pengamannya: kalau suatu saat BPS memperbaiki tabelnya, nilai mentah tidak lagi sama
dengan `nilai_bps` yang tercatat, dan koreksi otomatis **dibatalkan** dengan peringatan
— bukan dipaksakan menimpa data yang sudah benar.

## Tahun yang tidak tersedia

**TPT dan TPAK kabupaten/kota 2016 tidak ada di BPS.** Tidak muncul di pemilih tahun
tabel A1 maupun A2. Akibatnya periode analisis dipersempit ke 2017–2025. Lihat
`docs/scope.md`.

Ini berlaku untuk data Sakernas saja. **UMK 2016 ada** dan bisa diunduh, tetapi sengaja
tidak dikumpulkan — lihat `keterbatasan.md` butir 10 untuk alasannya dan konsekuensinya.

Belum dicek apakah TPT/TPAK 2016 tersedia lewat jalur lain (publikasi *Keadaan
Ketenagakerjaan Jawa Tengah* atau Web API BPS). Kalau ternyata ada, periode bisa
dikembalikan ke 2015–2025.

---

## Catatan format sumber

**Tabel BPS Jateng, unduhan CSV (diverifikasi pada 10 file TPT dan 9 file TPAK):**

```
Jawa Tengah dan Kabupaten/Kota,
,Tingkat Pengangguran Terbuka (TPT) Menurut Kabupaten/Kota ... (Persen)
,2025
3300 PROVINSI JAWA TENGAH,4.66
3301 Kabupaten Cilacap,7.4
...
```

- Tiga baris header, lalu 36 baris data (1 provinsi + 35 kabupaten/kota)
- Kode wilayah dan nama menyatu di sel pertama, dipisah spasi — sehingga tidak ada
  pencocokan berbasis nama di mana pun dalam pipeline
- **Desimal memakai titik** di file unduhan, meskipun situs menampilkannya dengan koma.
  `utilitas.ke_angka()` menerima keduanya.
- Satu file = satu tahun. Tombol Unduh tidak mengekspor seluruh rentang.
- Tombol JSON memicu unduhan lewat JavaScript, tidak punya tautan langsung.

**URL PDF di JDIH Jateng:** kapitalisasinya tidak konsisten — ada `sk_561-...` dan ada
`SK_561-...`. Kalau satu gagal, coba yang lain.

---

## Yang sudah dipastikan

- [x] **Periode Sakernas = AGUSTUS.** Seluruh seri TPT dan TPAK adalah Sakernas Agustus.
      Dua bukti:
      1. Publikasi BPS *Keadaan Angkatan Kerja Provinsi Jawa Tengah Agustus 2024*
         menyebut TPT Jawa Tengah Agustus 2024 sebesar **4,78 persen**.
      2. Baris provinsi (3300) di `tpt_jateng_2024.csv` milik kita berisi **4,78**.
      Cocok persis, jadi tabel statistik yang dipakai project ini memang Sakernas
      Agustus, bukan Februari. [Pasti]
      Sumber: https://jateng.bps.go.id/id/publication/2025/05/16/fd0bd3edf755e7d2de58531a/keadaan-angkatan-kerja-provinsi-jawa-tengah-agustus-2024.html

- [x] **Properti kode wilayah di GeoJSON** — ada, tetapi memakai titik (`33.01`).
      Dinormalkan oleh `src/siapkan_geo.py`. Join ke panel cocok 35/35.

- [x] **Cakupan seri PDRB "Seri 2010"** — berhenti di 2023. 2024 didapat lewat
      perantaian laju pertumbuhan; 2025 tidak diambil. Lihat `keterbatasan.md` 13.

- [x] **Definisi laju inflasi yang dipakai** — inflasi **tahun kalender**
      (Januari–Desember), yang untuk bulan Desember identik dengan year-on-year.
      Konsisten untuk sembilan tahun, tidak dicampur dengan rata-rata tahunan.

- [x] **Verifikasi silang UMK ke SK Gubernur — SELESAI, dan menemukan satu kesalahan
      di tabel BPS.** Lihat bagian berikut.

## Yang masih harus dipastikan

- [ ] **Ketersediaan TPT/TPAK 2016** lewat jalur lain.
