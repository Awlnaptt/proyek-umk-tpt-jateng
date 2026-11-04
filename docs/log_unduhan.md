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
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2025 | `tpt_jateng_2025.csv` | BELUM DIPASTIKAN | Unduhan CSV resmi. Halaman menyatakan terakhir diperbarui 6 November 2025. Nilai dicocokkan dengan tampilan situs: nol selisih. |
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2015, 2017–2024 | `tpt_jateng_<tahun>.csv` | BELUM DIPASTIKAN | Sembilan file, diunduh satu per satu. Semua lolos parser: 35 kabupaten/kota per tahun, nol nilai kosong. |
| 2026-11-03 | A2 | BPS Jateng — Tabel Statistik TPAK | 2017–2025 | `tpak_jateng_<tahun>.csv` | BELUM DIPASTIKAN | Sembilan file. Format identik dengan A1, parser yang sama dipakai tanpa perubahan. 2016 juga tidak tersedia di tabel ini. |

---

## Daftar tunggu

Centang saat selesai, lalu pindahkan barisnya ke tabel di atas dengan tanggalnya.

### Tahap 1 — murah, buka blokir

- [ ] Periode Sakernas dipastikan — PDF *Keadaan Angkatan Kerja Agustus 2024* sudah
      diunduh, tinggal dibaca
- [ ] GeoJSON kab/kota — zip 1,24 GB sudah diunduh tetapi **belum diekstrak**. Itu
      seluruh Indonesia, 4 level administrasi, 4 format. Ekstrak hanya `Kab_Kota`,
      filter kode `33xx`, lalu hapus zip-nya. Periksa properti kode BPS 4 digit.

### Tahap 2 — variabel inti

- [x] **UMK 2016–2025** — tabel BPS 708, 10 CSV di `data/raw/umk/`. Terverifikasi:
      350 baris, 35 wilayah, nol kosong, rentang Rp 1.341.000–3.454.827, satuan rupiah
      per bulan (tertulis "(rupiah)" di judul tabel). Kota Semarang 2025 = Rp 3.454.827,
      cocok dengan sumber independen; kenaikan 2024→2025 tepat 6,5%.
- [ ] Verifikasi silang UMK 2024 ke SK 561/57 Th 2023 — PDF sudah diunduh
- [ ] Verifikasi silang UMK 2025 ke SK 561/45 Th 2024 — PDF sudah diunduh
- [ ] **Laju inflasi Jateng 2017–2025 — sembilan angka. SATU-SATUNYA PEMBLOKIR TERSISA.**
      Tanpa ini `umk_riil` tidak bisa dihitung.

### Tahap 3 — konteks

- [x] **PDRB ADHK total 2017–2023** — 7 CSV di `data/raw/pdrb/`. Terverifikasi: 245 baris,
      nol kosong, satuan Juta Rupiah. Total provinsi menghasilkan pertumbuhan
      −2,63% (2020) yang cocok dengan angka resmi BPS.
- [x] **Deflator** — `data/raw/ihk/inflasi_jateng.csv`, 9 angka inflasi tahun kalender
      2017–2025. Tiga angka ditandai di kolom `status` sebagai belum dikonfirmasi:
      2019 dan 2021 dihitung dari rasio IHK Desember, 2025 dari sumber berita.
      Uji silang rasio IHK terhadap lima tahun yang angkanya terbit: selisih 0,00–0,01 pp.
- [ ] PDRB 2024 dari publikasi Tinjauan (PDF). 2025 tidak diambil — lihat
      `keterbatasan.md` butir 13.
- [x] **Jumlah penduduk 2017–2025** — 9 CSV di `data/raw/penduduk/`. Terverifikasi:
      315 baris setelah baris provinsi dibuang, nol kosong.
      ⚠️ Ada patahan sensus di 2020, lihat `keterbatasan.md` butir 12.
- [ ] Publikasi pembanding BPS (B1) dibaca

---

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

Isi setelah verifikasi silang dijalankan untuk 2024 dan 2025.

**Keputusan sumber:** BPS dipakai sebagai sumber utama, SK Gubernur sebagai penengah.
Lihat `sumber_data.md` A4-v untuk alasannya. Kalau ada selisih, catat besarnya di sini
dan tulis di `keterbatasan.md` — jangan diam-diam mengganti satu angka.

| Tahun | Daerah | UMK versi BPS | UMK versi SK | Selisih |
|---|---|---|---|---|
| | | | | |

---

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

## Yang masih harus dipastikan

- [ ] **Periode Sakernas** untuk seluruh seri TPT dan TPAK (Februari atau Agustus).
      Tidak tercantum di tabel maupun di file unduhan. Kandidat jawaban: seri publikasi
      *Keadaan Angkatan Kerja Provinsi Jawa Tengah Agustus* — judulnya menyebut Agustus,
      tetapi harus dipastikan **di dalam** publikasinya, bukan dari judulnya saja.
      https://jateng.bps.go.id/id/publication/2025/05/16/fd0bd3edf755e7d2de58531a/keadaan-angkatan-kerja-provinsi-jawa-tengah-agustus-2024.html
- [ ] **Ketersediaan TPT/TPAK 2016** lewat jalur lain.
- [ ] **Cakupan seri PDRB "Seri 2010"** — sampai tahun berapa? Kalau berhenti sebelum
      2025, jangan menempel dua seri tanpa penyambungan.
- [ ] **Properti kode wilayah di GeoJSON** — ada kode BPS 4 digit atau tidak.
- [ ] **Definisi laju inflasi** yang dipakai: rata-rata tahunan atau Desember-ke-Desember.
      Pilih rata-rata tahunan, catat pilihannya, jangan dicampur antar tahun.
