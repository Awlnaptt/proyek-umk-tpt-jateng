# Daftar Sumber Data — Apa yang Harus Diunduh

**Terakhir diperbarui:** 2026-11-03

Status verifikasi tiap tautan ditandai:
- ✅ **Terverifikasi** — tautan muncul di hasil pencarian atau halamannya dibuka saat dokumen ini diperbarui
- ⚠️ **Perlu dicek sendiri** — polanya benar, URL persisnya atau isinya belum diverifikasi

> Catatan: BPS mengubah struktur URL tabelnya dari waktu ke waktu (id tabel ter-encode base64). Kalau tautan mati, cari lewat menu **Subjek** di situs BPS Jateng.

> **Dokumen ini satu-satunya daftar unduhan.** Jangan membuat daftar kedua di tempat lain. Dua daftar yang bisa menyimpang adalah penyebab bug nama sumber yang sempat membuat pipeline gagal senyap.

---

## A. Prioritas 1 — Variabel inti

### A1. TPT menurut Kabupaten/Kota ✅ SELESAI
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/NjQjMg==/tingkat-pengangguran-terbuka--tpt--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html
- **Terkumpul:** 2015, 2017–2025 (10 file CSV). 2016 tidak ada di BPS.
- **Tersimpan di:** `data/raw/tpt/tpt_jateng_<tahun>.csv`

### A2. TPAK menurut Kabupaten/Kota ✅ SELESAI
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/NjMjMg==/tingkat-partisipasi-angkatan-kerja-tpak-.html
- **Terkumpul:** 2017–2025 (9 file CSV). 2016 juga tidak ada di sini — konsisten dengan A1.
- **Tersimpan di:** `data/raw/tpak/tpak_jateng_<tahun>.csv`
- **Format identik dengan A1**, parser yang sama dipakai tanpa perubahan.

> **Tautan lama yang rusak.** Tabel gabungan "TPT dan TPAK menurut Kabupaten/Kota"
> (`statistics-table/3/V2pOVWJWcHJURGg0U2pONFJYaExhVXB0TUhacVFUMDkjMw==/...`) mengembalikan
> "Gagal Memuat Tabel". Tautan "Tabel Terkait" di halaman A1 yang menuju ke sana juga rusak
> di sisi BPS — href-nya terbentuk sebagai `statistics-tableundefined`. Jangan dipakai.

---

### A4. UMK menurut Kabupaten/Kota — BPS, format sama dengan A1 dan A2 ✅
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/NzA4IzI=/upah-minimum-kabupaten-kota-di-provinsi-jawa-tengah.html
- **Judul tabel:** Upah Minimum Kabupaten/Kota Menurut Kabupaten/Kota di Provinsi Jawa Tengah
- **Yang diambil:** UMK per kabupaten/kota, 2017–2025, satu file CSV per tahun
- **Simpan sebagai:** `data/raw/umk/umk_jateng_<tahun_berlaku>.csv`

**Ini tabel `statistics-table/2`, tipe yang sama dengan A1 dan A2.** Id tabelnya ter-encode
base64: `NzA4IzI=` = `708#2`, sebagaimana TPT `NjQjMg==` = `64#2` dan TPAK
`NjMjMg==` = `63#2`. Artinya formatnya identik — tiga baris header, 36 baris data, kode
wilayah menyatu dengan nama di sel pertama, desimal memakai titik. **`baca_csv_bps()`
di `src/ekstrak.py` jalan tanpa perubahan apa pun**, dan `ekstrak_umk()` tinggal
memanggil `_gabung_folder()` seperti `ekstrak_tpt()` dan `ekstrak_tpak()`.

- ⚠️ **Periksa pemilih tahunnya** saat membuka: pastikan 2017–2025 semuanya tersedia.
  Kalau ada tahun yang bolong, baru cari penggantinya di sumber verifikasi di bawah.
- ⚠️ **Periksa satuannya.** Rupiah per bulan, bukan ribuan rupiah. Validasi di
  `src/gabung.py` menguji rentang 1.000.000–10.000.000; kalau tabelnya dalam ribuan,
  uji itu akan gagal — dan memang harus gagal, jangan dilonggarkan, perbaiki satuannya.
- **Catat nama kolom keluarannya `umk_nominal`**, bukan `umk`, sesuai `kamus_data.md`.

**Cermin kalau tabel utama bermasalah:** beberapa situs BPS kabupaten memuat tabel yang
sama — mis. [BPS Kab. Semarang, tabel 731](https://semarangkab.bps.go.id/en/statistics-table/2/NzMxIzI=/upah-minimum-kabupaten-kota-di-jawa-tengah.html).
Isinya BPS juga, jadi provenance-nya tetap bersih.

**Seri historis sebagai konteks (opsional):**
[Kebutuhan Hidup Layak dan UMK menurut Kabupaten/Kota di Jawa Tengah 2000–2018](https://jateng.bps.go.id/en/statistics-table/1/MTQ1NCMx/kebutuhan-hidup-layak-dan-upah-minimum-kabupaten-kota-menurut-kabupaten-kota-di-jawa-tengah-tahun-2000---2018-rupiah-.html)
— tabel tipe 1, memuat UMK bersama KHL. Berguna untuk memeriksa tahun-tahun awal, bukan
sebagai sumber utama.

---

### A4-v. Verifikasi silang ke SK Gubernur — dua tahun saja ⚠️

BPS **menerbitkan ulang** angka UMK; yang **menetapkan**-nya adalah SK Gubernur. Jebakan
#5 di `kamus_data.md` meminta satu sumber otoritatif dipilih dan keputusannya dicatat.

**Keputusan yang diambil:** BPS dipakai sebagai sumber utama, SK Gubernur sebagai
penengah kalau ada keraguan. Alasannya konsistensi — satu format, satu parser, satu
provenance untuk seluruh project, dan kalimat sumber di tulisan akhir cukup berbunyi
"seluruh data dari BPS Provinsi Jawa Tengah". Harganya: kalau BPS membulatkan berbeda
dari SK, yang masuk panel adalah versi BPS.

Harga itu dibayar murah dengan **memeriksa dua tahun saja**, bukan sembilan:

| Berlaku | SK | PDF |
|---|---|---|
| 2024 | 561/57 Th 2023 | [JDIH](https://jdih.jatengprov.go.id/produk_hukum/kepgub/SK_561-57_th_2023.pdf) · [cermin jatengprov](https://jatengprov.go.id/wp-content/uploads/2023/11/SK-UMK-Jateng-2024.pdf) |
| 2025 | 561/45 Th 2024 | [JDIH](https://jdih.jatengprov.go.id/produk_hukum/kepgub/sk_561-45_th_2024.pdf) · [halaman detail](https://jdih.jatengprov.go.id/inventarisasi-hukum/detail/kepgub_561-45_th_2024) |

Kalau nol selisih di dua tahun itu, seri BPS dipakai apa adanya dan selesai. Kalau ada
selisih, catat besarnya di `log_unduhan.md`, tulis di `keterbatasan.md`, lalu putuskan
apakah perlu mengambil sembilan SK satu per satu.

Menelusuri SK lain kalau diperlukan:
[katalog Keputusan Gubernur per tahun](https://jdih.jatengprov.go.id/inventarisasi-hukum/katalog-pdf/Keputusan+Gubernur/2022)
(ganti tahun di ujung URL).

> ### ⚠️ JEBAKAN kalau kamu membuka SK: nomor tidak cukup untuk mengenali dokumennya
>
> Tiap November diterbitkan **beberapa SK upah minimum sekaligus**, nomornya berdekatan,
> isinya beda jenis:
>
> | Nomor | Isinya | Jumlah angka |
> |---|---|---|
> | 561/54 Th 2023 | Upah Minimum **Provinsi** 2024 | 1 |
> | 561/57 Th 2023 | Upah Minimum **35 Kabupaten/Kota** 2024 | 35 ← yang kamu mau |
> | 561/44 Th 2024 | Upah Minimum **Sektoral** Provinsi 2025 | sektoral |
> | 561/45 Th 2024 | **UMK 35 Kab/Kota** + UMSK 2025 | 35 ← yang kamu mau |
>
> Nomornya juga berulang antar tahun terbit — ada `sk_561-54_th_2022` **dan**
> `sk_561-54_th_2023`, dua dokumen berbeda. **Buka PDF-nya, baca judulnya, pastikan ada
> frasa "35 Kabupaten/Kota" dan tahun berlakunya, lalu hitung barisnya harus 35.**
>
> Kapitalisasi URL JDIH tidak konsisten — ada `sk_` dan ada `SK_`. Kalau satu gagal,
> coba yang lain. Mulai SK untuk UMK 2026 penomorannya berganti skema menjadi
> `100.3.3.1/<nomor>`; di luar periode analisismu.

---

### A5. Deflator — laju inflasi TAHUN KALENDER, satu angka per tahun ⚠️

**Yang diambil:** laju inflasi tahun kalender Provinsi Jawa Tengah, 2017–2025.
Sembilan angka.

**Simpan sebagai:** `data/raw/ihk/inflasi_jateng.csv`, kolom
`tahun, inflasi_persen, sumber_url, cakupan, tahun_dasar_sumber`.
Tiga kolom terakhir wajib — itu bukti yang dikutip di `keterbatasan.md`.

#### Sembilan tautan, satu angka per tautan

**Tidak ada yang diunduh di sini.** Buka tiap halaman, cari angka inflasi tahun
kalender (Januari–Desember) di dalamnya, ketik ke CSV. Di rilis bulan Desember,
"inflasi tahun kalender" dan "inflasi year-on-year" adalah angka yang sama.

| Tahun | Tautan rilis |
|---|---|
| 2017 | https://jateng.bps.go.id/en/pressrelease/2018/01/02/970/laju-inflasi-tahun-kalender-2017-jawa-tengah-sebesar-3-71-persen.html |
| 2018 | https://jateng.bps.go.id/en/pressrelease/2019/01/02/1058/desember-2018-di-jawa-tengah-terjadi-inflasi-sebesar-0-44-persen-dengan-indeks-harga-konsumen--ihk---sebesar--132-98.html |
| 2019 | https://jateng.bps.go.id/en/pressrelease/2020/01/02/1143/pada-bulan-desember-2019-jawa-tengah-inflasi-sebesar-0-45-persen.html |
| 2020 | https://jateng.bps.go.id/en/pressrelease/2021/01/04/1231/desember-2020-jawa-tengah-mengalami-inflasi-sebesar-0-46-persen--sehingga-inflasi-tahun-2020-mencapai-1-56-persen.html |
| 2021 | https://jateng.bps.go.id/en/pressrelease/2022/01/03/1312/perkembangan-indeks-harga-konsumen-jawa-tengah-desember-2021.html |
| 2022 | https://jateng.bps.go.id/en/pressrelease/2023/01/02/1387/perkembangan-indeks-harga-konsumen-gabungan-enam-kota-di-jawa-tengah-desember-2022.html |
| 2023 | https://wonosobokab.bps.go.id/id/pressrelease/2024/01/03/267/perkembangan-indeks-harga-konsumen--inflasi-jawa-tengah-desember-2023.html |
| 2024 | https://jateng.bps.go.id/en/pressrelease/2025/01/02/1545/perkembangan-indeks-harga-konsumen-provinsi-jawa-tengah-desember-2024.html |
| 2025 | https://jateng.bps.go.id/id/publication/2026/03/17/6921f9f21755b425e4a14628/indeks-harga-konsumen-dan-inflasi-provinsi-jawa-tengah--2022100--2025.html |

Catatan tiap baris:

- **2017 dan 2020** angkanya sudah ada di judul tautannya: **3,71%** dan **1,56%**.
  Tetap buka halamannya untuk memastikan.
- **2023** dilayani dari situs BPS Wonosobo. Isinya rilis provinsi yang sama — situs
  BPS kabupaten mencerminkan rilis provinsi. Kalau mau versi jateng.bps.go.id, cari di
  arsip rilis bulan Januari 2024.
- **2025** belum ada rilis Desember-nya di hasil pencarian, jadi dipakai publikasi
  tahunannya. Angka inflasi 2025 ada di dalamnya.

#### Kalau ada tautan yang mati

Arsip rilis: https://jateng.bps.go.id/id/pressrelease — saring tahunnya, cari rilis
awal Januari berjudul *Perkembangan Indeks Harga Konsumen … Desember &lt;tahun&gt;*.

Mesin pencari BPS, lebih cepat daripada menu Subjek:
https://searchengine.web.bps.go.id/search?content=all&from=all&mfd=3300&q=Indeks+Harga+Konsumen+dan+Inflasi+Provinsi+Jawa+Tengah&sort=relevansi&to=all
(`mfd=3300` menyaring ke Jawa Tengah; ganti `q=` untuk terbitan lain)

#### Publikasi tahunan sebagai pembanding

Tiga yang sudah terverifikasi — pakai untuk mencocokkan, bukan sebagai sumber utama:
[edisi 2025](https://jateng.bps.go.id/id/publication/2026/03/17/6921f9f21755b425e4a14628/indeks-harga-konsumen-dan-inflasi-provinsi-jawa-tengah--2022100--2025.html) ·
[edisi 2024](https://jateng.bps.go.id/id/publication/2025/03/17/19b6ecd61464cc405453c540/indeks-harga-konsumen-dan-inflasi-provinsi-jawa-tengah--2022100--2024.html) ·
[edisi 2022](https://jateng.bps.go.id/id/publication/2023/03/27/a27b9a1cdab3373322a4294f/indeks-harga-konsumen-dan-inflasi-gabungan-6-kota-di-jawa-tengah--2018100--2022.html) ·
[edisi 2019](https://jateng.bps.go.id/en/publication/2020/06/18/78d17a78e7ecdb602604f377/indeks-harga-konsumen-dan-inflasi-provinsi-jawa-tengah-2019.html) ·
[edisi 2018](https://jateng.bps.go.id/en/publication/2019/06/14/48d4052c8967a942d485e7e8/indeks-harga-konsumen-dan-inflasi-provinsi-jawa-tengah-2018.html)

#### Perantaian

```
ihk_2017 = 100
ihk_t    = ihk_(t-1) * (1 + inflasi_t / 100)
```

Dikerjakan di `ekstrak_ihk()`. `hitung_umk_riil()` di `src/gabung.py` tidak perlu diubah.

#### Koreksi: tahun kalender, bukan rata-rata tahunan

Versi sebelumnya dokumen ini menyuruh memakai **inflasi rata-rata tahunan**. Itu diubah
menjadi **tahun kalender (Desember ke Desember)** karena rata-rata tahunan tidak
diterbitkan sebagai satu angka — harus dihitung sendiri dari IHK bulanan di sembilan
publikasi PDF, sementara tahun kalender terbit sebagai satu angka resmi untuk tiap tahun.

**Konsekuensinya kecil, dan alasannya penting.** Deflator ini tingkat **provinsi** —
nilainya sama untuk ketiga puluh lima kabupaten/kota pada tahun yang sama. Jadi pilihan
deflator tidak memengaruhi perbandingan **antar daerah** sama sekali, yang merupakan
pertanyaan utama project ini. Yang terpengaruh hanya level seri waktunya, dan arah
biasnya sama setiap tahun. [Pasti]

Tetap catat pilihan ini di `keterbatasan.md`, dan **jangan mencampur** tahun kalender
dengan rata-rata tahunan antar tahun.

#### Yang tidak bisa diperbaiki

Tahun dasar IHK berganti dua kali dalam periode ini (menuju 2018=100, lalu 2022=100)
**dan** cakupannya berganti dari *Gabungan 6 Kota* ke *Provinsi Jawa Tengah*. Perantaian
laju inflasi menghindari masalah tahun dasar sepenuhnya, tetapi perubahan cakupan
mengotori laju inflasinya sendiri di sekitar 2024. Tidak ada metode yang memperbaikinya
dengan data publik. Lihat `keterbatasan.md` butir 11.

### A6a. PDRB atas dasar harga KONSTAN menurut Kabupaten/Kota ✅ 2017–2023
*(`statistics-table/2`, id `1741#2` — parser `baca_csv_bps()` jalan tanpa perubahan)*
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/MTc0MSMy/-seri-2010-pdrb-atas-dasar-harga-konstan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html
- **Judul tabel:** [Seri 2010] PDRB atas Dasar Harga Konstan menurut Kabupaten/Kota
- **Yang diambil:** PDRB ADHK **total** per kabupaten/kota, satuan **Juta Rupiah**
- **Simpan sebagai:** `data/raw/pdrb/pdrb_jateng_<tahun>.csv`
- **Status:** 2017–2023 terkumpul (7 file). **Pemilih tahun tabel ini berhenti di 2023.**

**Validasi yang sudah lolos:** total PDRB Jawa Tengah dari 35 kabupaten/kota
menghasilkan pertumbuhan +5,28% (2018), +5,23% (2019), **−2,63% (2020)**, +3,36%
(2021), +5,30% (2022), +4,99% (2023). Kontraksi 2020 hampir identik dengan angka resmi
BPS, jadi datanya benar dan satuannya terbaca tepat.

### A6a-lanjut. PDRB 2024 dan 2025 — ada, tapi bukan di tabel statistik ⚠️

Tabel 1741 berhenti di 2023, tetapi datanya **terbit lewat jalur publikasi**:

| Tahun | Ketersediaan | Sumber |
|---|---|---|
| **2024** | ✅ ada, satu publikasi untuk 35 kab/kota | [Tinjauan PDRB Kabupaten/Kota se-Jawa Tengah Menurut Lapangan Usaha 2024](https://jateng.bps.go.id/id/publication/2025/08/27/576dc2c1a8fcc3203233f8a3/tinjauan-pdrb-kabupatenkota-se-jawa-tengah-menurut-lapangan-usaha-2024.html) (terbit 27 Agu 2025) |
| **2025** | ⚠️ ada, tetapi hanya per kabupaten — 35 publikasi terpisah | Pola: "PDRB Kabupaten X Menurut Lapangan Usaha 2021–2025", terbit sekitar April 2026 di situs BPS masing-masing kabupaten |

Versi provinsi untuk 2025 (Tinjauan 2025) belum terbit saat dokumen ini dibuat
[Kemungkinan Besar]. Pola terbitnya: data 2022 → Sep 2023, data 2023 → Agu 2024,
data 2024 → Agu 2025. Jadi Tinjauan 2025 kemungkinan menyusul; **cek berkala**.

**Keputusan yang diambil: PDRB berhenti di 2024.** Alasannya ada tiga, dan semuanya
harus dicatat di `keterbatasan.md`:

1. `pdrb_per_kapita` adalah **variabel konteks**, bukan outcome maupun variabel
   penjelas utama. TPT, TPAK, dan UMK tetap lengkap 2017–2025.
2. Mengambil 2025 berarti 35 PDF terpisah dari 35 situs BPS kabupaten. Biaya besar
   untuk satu tahun variabel kontrol.
3. Variabel ini sudah punya cacat lebih serius — patahan penduduk 2020, lihat
   `keterbatasan.md`. Melengkapi 2025 tidak memperbaiki itu.

Ambil 2024 dari satu publikasi Tinjauan di atas (PDF, pakai `pdfplumber` yang sudah ada
di `requirements.txt`), biarkan 2025 kosong, dan catat alasannya.

⚠️ **Periksa tahun dasar publikasi Tinjauan 2024.** Tabel 1741 bertanda "Seri 2010".
Kalau publikasi 2024 memakai tahun dasar berbeda, angkanya tidak sebanding dan
**jangan ditempel** — masalahnya sama persis dengan IHK di A5.

### A6b. Jumlah penduduk menurut Kabupaten/Kota ✅ 2017–2025
*(`statistics-table/2`, id `2288#2` — parser yang sama)*
- **URL:** https://jateng.bps.go.id/id/statistics-table/2/MjI4OCMy/jumlah-penduduk-dan-rasio-jenis-kelamin-menurut-kabupaten-kota-di-provinsi-jawa-tengah--jiwa-.html
- **Yang diambil:** jumlah penduduk per kabupaten/kota, 2017–2025 (9 file)
- **Simpan sebagai:** `data/raw/penduduk/penduduk_jateng_<tahun>.csv`
- **Status:** terkumpul lengkap.

> ### ⚠️ Penduduk WAJIB di foldernya sendiri, bukan di `data/raw/pdrb/`
>
> Versi sebelumnya dokumen ini menyuruh menyimpannya sebagai
> `data/raw/pdrb/penduduk_kabkota.csv`. **Itu salah dan akan merusak pipeline.**
> `_gabung_folder()` di `src/ekstrak.py` membaca **semua** `*.csv` dalam satu folder
> dan menumpuknya sebagai satu variabel. Kalau penduduk dan PDRB ada di folder yang
> sama, `ekstrak_pdrb()` akan menumpuk jumlah penduduk ke dalam kolom PDRB —
> tanpa error, karena keduanya angka yang sah.
>
> Satu folder = satu variabel. Itu aturan yang dipegang `_gabung_folder()`.

> **Kenapa penduduk perlu diunduh sama sekali.** BPS memang punya tabel PDRB
> **per kapita** yang siap pakai, tetapi yang tersedia adalah **atas dasar harga
> BERLAKU (ADHB)** —
> https://jateng.bps.go.id/id/statistics-table/2/MTc0NiMy/-seri-2010--pdrb-per-kapita-atas-dasar-harga-berlaku-menurut-kabupaten-kota-di-provinsi-jawa-tengah--ribu-rupiah-.html
> ADHB mengandung inflasi dan dilarang oleh `kamus_data.md` butir 3.6. Tabel ADHK yang
> benar hanya ada sebagai PDRB total, jadi `pdrb_per_kapita` dihitung sendiri di
> `ekstrak_pdrb()`.
>
> **Satuannya harus diperhatikan:** PDRB dalam **Juta Rupiah**, penduduk dalam **Jiwa**.
>
> ```python
> pdrb_per_kapita = pdrb_adhk * 1_000_000 / penduduk
> ```
>
> Lupa mengalikan sejuta menghasilkan PDRB per kapita sekitar Rp 50 — bukan Rp 50 juta —
> dan tidak ada yang error.

### A7. Master kode wilayah BPS ✅ SELESAI
- **Tersimpan di:** `data/raw/master/kode_wilayah_jateng.csv` — 35 baris, kode 4 digit
- Semua join bergantung pada file ini.

---

## B. Prioritas 2 — Konteks & pembanding

### B1. Publikasi BPS: Analisis Upah Minimum Regional dan Pengangguran 2020–2024 ✅
- **URL:** https://jateng.bps.go.id/id/publication/2024/12/30/774b6be7fea31aae95a8821d/ringkasan--ekslusif--analisis--upah--minimum--regional--dan-pengangguran-2020-2024.html
- **Baca ini sebelum mulai menganalisis.** BPS Jateng sendiri sudah menerbitkan analisis
  keterkaitan kebijakan upah minimum dengan dinamika pengangguran di Jawa Tengah.
  Dampaknya: (a) kerangka dan definisi mereka bisa dipakai sebagai rujukan, (b) temuanmu
  bisa dibandingkan dengan temuan mereka, (c) kamu tidak boleh mengklaim ini pertanyaan
  yang belum pernah dilihat orang.

### B2. Open Data Jawa Tengah ✅
- **URL:** https://data.jatengprov.go.id
- Sudah dipakai sebagai sumber A4a. Berisi juga dataset ketenagakerjaan, industri, dan
  kemiskinan; kualitas bervariasi, periksa dulu sebelum dipakai.

### B3. Batas wilayah untuk peta ⚠️
- **Kandidat utama:** https://github.com/Alf-Anas/batas-administrasi-indonesia —
  folder `Kab_Kota`, 514 kabupaten/kota, format SHP/KML/GeoJSON/GPKG, pembaruan terakhir
  Juni 2023. File dipecah per 45 MB. Unduh satuan lewat https://batas-admin.geoit.dev/
- **Alternatif:** https://github.com/wabiwabo/geojson-political-indonesia
- **Simpan sebagai:** `data/raw/geo/kabkota_jateng.geojson`
- **PERIKSA PERTAMA, sebelum apa pun:** apakah properti GeoJSON-nya memuat **kode BPS
  4 digit**. README repo kandidat utama tidak menyebutkan nama propertinya, jadi ini
  belum dipastikan. Kalau kodenya tidak ada, buat tabel pemetaan manual ke
  `kode_wilayah` — **jangan memaksakan join berbasis nama.** "Kabupaten Semarang" dan
  "Kota Semarang" adalah dua wilayah berbeda, dan join nama akan menyatukannya diam-diam.

---

## C. Urutan pengerjaan

### Tahap 1 — murah, buka blokir dulu (±1,5 jam)

| # | Tugas | Keluaran |
|---|---|---|
| 1 | Pastikan periode Sakernas lewat publikasi *Keadaan Angkatan Kerja Jateng Agustus* | item terbuka di `log_unduhan.md` tertutup |
| 2 | Unduh satu GeoJSON kab/kota, periksa properti kodenya | tahu perlu tabel pemetaan atau tidak |

Untuk tugas 1: https://jateng.bps.go.id/id/publication/2025/05/16/fd0bd3edf755e7d2de58531a/keadaan-angkatan-kerja-provinsi-jawa-tengah-agustus-2024.html
Judul serinya menyebut **Agustus**, jadi kemungkinan besar itu jawabannya — tapi harus
dipastikan di dalam publikasinya, bukan dari judul.

### Tahap 2 — variabel inti (±3 jam)

| # | Tugas | Kode |
|---|---|---|
| 3 | UMK 2017–2025 dari tabel BPS 708, sembilan CSV, parser lama | A4 |
| 4 | Verifikasi silang dua tahun (2024, 2025) ke SK Gubernur | A4-v |
| 5 | Laju inflasi Jateng 2017–2025, sembilan angka | A5 |

### Tahap 3 — konteks (±1,5 jam)

| # | Tugas | Kode |
|---|---|---|
| 6 | PDRB ADHK total + jumlah penduduk — keduanya `statistics-table/2`, parser lama | A6a, A6b |
| 7 | Baca publikasi pembanding BPS | B1 |

### Tahap 4 — pipeline

| # | Tugas |
|---|---|
| 8 | Isi `ekstrak_umk()` dan `ekstrak_pdrb()` — keduanya cukup memanggil `_gabung_folder()` seperti `ekstrak_tpt()`. Isi `ekstrak_ihk()` dengan perantaian inflasi |
| 9 | `python src/bersihkan.py` → `python src/gabung.py` → `pytest tests/` |
| 10 | Dashboard, lalu tulisan |

**Total realistis: 1–1,5 hari kerja.** Turun dari perkiraan semula 2–3 hari karena UMK,
PDRB dan penduduk semuanya `statistics-table/2` dan memakai parser yang sudah ada —
tidak ada ekstraksi PDF sama sekali kecuali inflasi. Kalau estimasimu lebih cepat dari
ini, estimasimu belum memperhitungkan pekerjaan merapikan data.

---

## D. Log unduhan

Dicatat di `docs/log_unduhan.md`, bukan di sini. Isi **saat** mengunduh, bukan sesudahnya.

---

## Lampiran — UMK per tahun, sumber mana

Periode analisis 2017–2025, jadi dibutuhkan sembilan tahun UMK.

Semua dari **tabel BPS 708**, satu CSV per tahun, sama seperti TPT dan TPAK:
2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 — sembilan file.

Dua di antaranya diverifikasi silang ke SK Gubernur (A4-v): **2024 dan 2025**.

Tidak ada ekstraksi PDF untuk UMK. Versi sebelumnya dokumen ini menyuruh mengunduh satu
XLSX dari portal Kebumen dan empat PDF dari tiga domain berbeda; itu dibatalkan setelah
tabel BPS 708 ditemukan. Satu sumber, satu format, satu parser.

**UMK 2016 tidak dikumpulkan.** Konsekuensinya `pertumbuhan_umk_riil` untuk 2017 kosong,
karena pertumbuhan butuh pembanding tahun sebelumnya. Ini keputusan sadar — lihat
`keterbatasan.md` butir 10.
