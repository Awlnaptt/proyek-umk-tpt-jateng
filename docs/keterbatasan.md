# Keterbatasan

**Terakhir diperbarui:** 2026-11-03
**Status:** draf — lengkapi saat analisis berjalan

Dokumen ini wajib dibaca sebelum menafsirkan hasil apa pun dari project ini.
Isinya juga ditampilkan sebagai panel permanen di dashboard, bukan disembunyikan di footer.

## 1. Tidak ada klaim kausal

UMK ditetapkan dengan mempertimbangkan kondisi ekonomi daerah. UMK dan TPT karena itu
sama-sama dipengaruhi faktor yang sama. Pola apa pun yang terlihat di sini **tidak boleh**
dibaca sebagai "UMK menyebabkan perubahan TPT".

## 2. Deflator tidak spesifik per daerah

IHK hanya dihitung untuk sebagian kota IHK di Jawa Tengah, bukan untuk 35 kabupaten/kota.
UMK riil dihitung memakai IHK tingkat provinsi sebagai deflator tunggal, sehingga
perbedaan laju inflasi antar daerah diabaikan. Daerah dengan inflasi di atas rata-rata
provinsi akan tampak punya UMK riil lebih tinggi daripada kenyataannya.

## 3. TPT adalah estimasi survei, bukan pencacahan lengkap

TPT berasal dari Sakernas, survei berbasis sampel. Di level kabupaten galat sampelnya
relatif besar. Perubahan 0,1–0,3 poin persen antar tahun tidak dapat dibedakan dari derau
tanpa informasi galat baku, yang tidak dipublikasikan bersama angka utamanya.

**Konsekuensi praktis:** jangan menyorot perubahan kecil antar tahun sebagai temuan.

## 4. TPT bisa turun karena alasan yang tidak diinginkan

TPT turun kalau orang mendapat pekerjaan, **tetapi juga** kalau orang berhenti mencari kerja
dan keluar dari angkatan kerja. Karena itu TPAK ikut disertakan sebagai konteks. TPT yang
turun bersamaan dengan TPAK yang turun bukan kabar baik.

## 5. Tahun 2016 tidak ada, dan periode dipersempit karenanya

TPT kabupaten/kota 2016 tidak tersedia di BPS. Akibatnya periode analisis dipersempit
menjadi 2017–2025 agar seluruh seri berurutan tanpa lubang. Data 2015 tetap tersimpan di
`data/raw/` tetapi tidak dipakai, karena terisolasi dari sisa seri.

Ini mengurangi periode pengamatan dari 11 tahun menjadi 9 tahun. Analisis per-subkelompok
(misalnya hanya kota, atau hanya pascapandemi) karena itu cepat kehabisan daya statistik.

Angka 2016 **tidak** diinterpolasi. Mengarang nilai untuk 35 daerah dari rata-rata tahun
di sekitarnya adalah fabrikasi data.

## 6. Periode 2020–2021 terdistorsi pandemi

Tidak boleh diperlakukan sebagai tahun normal dalam perhitungan tren atau rata-rata.
Dari sembilan tahun yang tersedia, dua di antaranya anomali — menyisakan tujuh tahun
"normal", yang sangat sedikit untuk menyimpulkan tren.

## 7. Periode Sakernas — TERSELESAIKAN, lihat butir 15

Butir ini semula berbunyi "periode Sakernas belum dipastikan": rilis kabupaten/kota
diduga memakai Agustus, tetapi belum diverifikasi dan tidak tercantum di file unduhan.

Status: **terselesaikan.** Periodenya terbukti Agustus — pembuktian dan konsekuensinya
ada di butir 15. Nomor butir ini tidak dihapus supaya penomoran butir lain (yang
dirujuk dari `kamus_data.md` dan notebook) tidak bergeser.

## 8. Pertanyaan ini sudah pernah dianalisis

BPS Provinsi Jawa Tengah telah menerbitkan analisis keterkaitan kebijakan upah minimum
dengan dinamika pengangguran di Jawa Tengah periode 2020–2024. Project ini bukan analisis
pertama atas pertanyaan serupa. Pembedanya: periode lebih panjang, fokus pada deteksi
daerah outlier, dan keluaran berupa dashboard interaktif.

## 9. Jumlah pengamatan kecil

315 baris (35 wilayah × 9 tahun), dengan variasi antar daerah yang jauh lebih besar
daripada variasi antar tahun.

## 10. Pertumbuhan UMK riil 2017 kosong

`pertumbuhan_umk_riil` adalah perbandingan dua tahun, jadi angka 2017 membutuhkan UMK
2016 sebagai pembanding. UMK 2016 **ada** di portal Open Data — ketiadaan data 2016 di
butir 5 hanya berlaku untuk TPT dan TPAK, yang berasal dari Sakernas, bukan untuk UMK
yang ditetapkan lewat SK Gubernur.

Keputusannya: **UMK 2016 tidak dikumpulkan.** Memasukkannya menuntut `src/gabung.py`
mengganti tabel kiri merge menjadi rangka (wilayah × tahun) 2016–2025 dan memakai merge
outer, lalu membatasi tahun setelah variabel turunan dihitung. Untungnya 35 baris dari
satu variabel; biayanya mengubah struktur penggabungan. Tidak sepadan untuk sekarang.

Konsekuensi yang harus dibaca bersama hasil: **analisis pertumbuhan UMK riil efektif
mulai 2018, bukan 2017.** Delapan tahun pertumbuhan, bukan sembilan.

## 11. Deflator berganti tahun dasar dua kali DAN berganti cakupan

Dalam 2017–2025 tahun dasar IHK berganti dua kali (menuju 2018=100, lalu menuju
2022=100). Lebih dari itu, cakupannya ikut berganti: publikasi BPS Jateng untuk 2022
berjudul *Gabungan 6 Kota di Jawa Tengah*, sedangkan untuk 2024 dan 2025 berjudul
*Provinsi Jawa Tengah*.

Artinya level indeksnya tidak sebanding karena dua alasan sekaligus, dan penyambungan
(*splicing*) hanya memperbaiki yang pertama. Deflator karena itu dibangun dengan
merantai **laju inflasi tahunan** (lihat `sumber_data.md` A5), yang menghindari masalah
tahun dasar sepenuhnya.

**Yang tidak bisa dihilangkan:** perubahan cakupan di sekitar 2024 mengotori laju
inflasinya sendiri. Tidak ada metode yang memperbaikinya dengan data publik. UMK riil
sebelum dan sesudah 2024 karena itu tidak sepenuhnya sebanding, dan perbandingan yang
melintasi batas itu harus disebut secara eksplisit.

## 12. Seri jumlah penduduk putus di 2020

Pertumbuhan penduduk Jawa Tengah dari data BPS yang dipakai project ini: +0,68% (2018),
+0,66% (2019), **+5,18% (2020)**, +0,62% (2021), +0,79% (2022), +1,37% (2023).

Jawa Tengah tidak mendapat 1,8 juta penduduk dalam satu tahun. Ini **patahan
metodologis**, dan BPS menyatakannya sendiri. Publikasi *Tinjauan PDRB Kabupaten/Kota
se-Jawa Tengah Menurut Lapangan Usaha 2024*, halaman 21, menulis:

> "Jumlah penduduk yang digunakan pada penghitungan ini terdiri dari hasil proyeksi
> SP2010 (tahun 2018), hasil SUPAS 2015 (tahun 2019), hasil proyeksi interim SP2020
> (tahun 2020), dan hasil proyeksi SP2020 (tahun 2021–2024)."

Jadi dasar proyeksinya berganti **empat kali** dalam rentang 2018–2024: SP2010, lalu
SUPAS 2015, lalu proyeksi interim SP2020, lalu proyeksi SP2020. Yang berganti dasar
penghitungannya, bukan penduduknya. [Pasti]

**Dampaknya.** `pdrb_per_kapita` memakai penduduk sebagai penyebut, jadi ia mewarisi
patahan itu. Dan patahannya **tidak seragam antar daerah** — Kota Semarang justru naik
per kapitanya di 2020, yang berarti penduduk kotanya direvisi turun sementara penduduk
provinsi naik. Jadi besar dan arah pencemaran berbeda-beda per kabupaten.
`rasio_umk_pdrb` ikut mewarisinya.

**Konsekuensi praktis:** jangan menafsirkan perubahan `pdrb_per_kapita` yang melintasi
2019→2020 sebagai perubahan ekonomi. Untuk perbandingan yang melintasi batas itu,
pakai **laju pertumbuhan PDRB** — pembilangnya konsisten dan tidak terpengaruh sensus.

PDRB totalnya sendiri bersih: kontraksi 2020 sebesar −2,63% yang dihitung dari 35
kabupaten/kota hampir identik dengan angka resmi BPS untuk Jawa Tengah.

## 13. PDRB 2024 adalah angka TURUNAN, dan 2025 tidak ada

**2017–2023 diunduh sebagai level.** Dari tabel statistik BPS 1741, apa adanya.

**2024 dihitung, bukan diunduh.** Tabel 1741 berhenti di 2023. Angka 2024 memang terbit,
di publikasi *Tinjauan PDRB Kabupaten/Kota se-Jawa Tengah Menurut Lapangan Usaha 2024*,
tetapi lampiran level ADHK-nya berupa **gambar** sehingga tidak bisa diurai sebagai teks.
Yang bisa diurai adalah Tabel 2.5, laju pertumbuhan ekonomi per kabupaten/kota. Level
2024 karena itu dirantai:

```
pdrb[2024] = pdrb[2023] × (1 + laju_2024 / 100)
```

Dikerjakan di `_rantai_pdrb_dari_laju()` pada `src/ekstrak.py`, dengan laju tersimpan di
`data/raw/pdrb_laju/laju_pdrb_2024.csv` beserta sumbernya per baris.

**Validasi:** pertumbuhan agregat 35 kabupaten/kota hasil perantaian ini **4,77 persen**,
sama dengan baris "35 Kab/Kota" di Tabel 2.5 publikasi yang sama — selisih 0,004 poin
persen. Perantaiannya benar.

**Tetapi tetap turunan.** Di mana pun `pdrb_per_kapita` 2024 dilaporkan, sebut bahwa
2024 dihitung dari laju pertumbuhan, bukan diunduh sebagai level. Pembulatan laju ke dua
desimal berarti level 2024 punya galat kecil yang tidak ada di tahun-tahun lain.

**2025 tidak diambil.** Hanya terbit sebagai 35 publikasi per kabupaten yang terpisah.
Biaya besar untuk satu tahun variabel konteks, pada variabel yang sudah punya patahan
sensus di butir 12. `pdrb_per_kapita` dan `rasio_umk_pdrb` 2025 dibiarkan kosong —
jangan ditutupi dengan interpolasi.

## 14. Satu nilai UMK dikoreksi terhadap tabel BPS

**Kabupaten Klaten 2024.** Tabel BPS 708 mencatat Rp 2.224.012; SK Gubernur 561/57
Tahun 2023 menetapkan Rp 2.244.012. Selisih Rp 20.000, digit tertukar.

Yang dipakai adalah nilai SK, karena nilai BPS 2024 tidak konsisten dengan nilai BPS
2025 sendiri: kenaikan UMK 2025 ditetapkan seragam +6,5% nasional, dan hanya
2.244.012 × 1,065 yang menghasilkan 2.389.873 — angka BPS untuk Klaten 2025. [Pasti]

Berkas mentah tidak diubah. Koreksinya ada di `data/raw/umk_koreksi/koreksi_umk.csv`
dan dicetak sebagai `KOREKSI 3310/2024` setiap pipeline jalan. Rincian lengkap beserta
buktinya di `log_unduhan.md`.

**Konsekuensi untuk pembaca hasil:** satu dari 315 nilai UMK dalam panel ini berbeda
dari tabel BPS. Angka Klaten 2024 dan semua turunannya — `umk_riil`,
`pertumbuhan_umk_riil` 2024 dan 2025, `rasio_umk_pdrb` — karena itu tidak akan sama
kalau direplikasi langsung dari tabel BPS tanpa menerapkan koreksi ini. Sebutkan di
tulisan akhir.

## 15. Periode Sakernas adalah Agustus, dan itu membatasi perbandingan

Seluruh seri TPT dan TPAK berasal dari **Sakernas Agustus**, dibuktikan dari dua arah:
publikasi BPS menyebut TPT Jawa Tengah Agustus 2024 sebesar 4,78 persen, dan baris
provinsi di data kita berisi 4,78. [Pasti]

Konsekuensinya: angka TPT di project ini **tidak bisa dibandingkan** dengan angka TPT
Sakernas Februari yang juga diterbitkan BPS. Keduanya beda periode pencacahan dan beda
musim — Februari dan Agustus punya pola ketenagakerjaan berbeda, terutama di daerah
agraris yang panennya musiman. Kalau menemukan angka TPT Jawa Tengah yang berbeda dari
yang ada di sini, periksa dulu periodenya sebelum menyebutnya tidak konsisten.

## 16. Konsep "menyimpang dari pola provinsi" hampir kosong secara statistik

Ini keterbatasan yang ditemukan **selama analisis berjalan**, dan yang paling serius dari
semuanya — karena yang dilemahkannya bukan satu metode, melainkan pertanyaan penelitian
project ini sendiri.

Judul dan pertanyaan penelitian menyebut "daerah mana yang menyimpang dari pola provinsi".
Rumusan itu mengandaikan ada pola untuk disimpangi. Ternyata nyaris tidak ada. [Pasti]

Regresi lintas daerah antara pertumbuhan UMK riil kumulatif dan perubahan TPT kumulatif
memberi:

| | |
|---|---|
| kemiringan | −0,069 poin persen per 1 persen pertumbuhan upah |
| **R²** | **0,0169** |
| SD residu | 1,010 poin persen |

Posisi sebuah daerah pada sumbu upah menjelaskan **1,7 persen** variasi perubahan
pengangguran. Sisanya 98,3 persen.

Konsekuensi yang lebih tajam, dan ini diuji bukan diduga: residu dari garis regresi
berkorelasi **0,9915** dengan simpangan sederhana dari rata-rata provinsi. Artinya garis
regresi itu praktis tidak melakukan apa pun selain memusatkan data. Mengganti definisinya
menjadi "simpangan dari rata-rata" tanpa regresi sama sekali menghasilkan 10 daerah, bukan
11 — bedanya hanya Sragen. [Pasti]

**Dampaknya terhadap kesimpulan.** Kalimat "daerah X menyimpang dari pola provinsi" tidak
boleh dipakai, karena mengesankan ada hubungan sistematis yang daerah itu melanggar.
Yang benar: "perubahan TPT daerah X jauh dari rata-rata provinsi" — pernyataan tentang
sebaran, bukan tentang hubungan. `docs/temuan.md` sudah memakai rumusan yang benar;
README dan `docs/scope.md` masih memakai kata "menyimpang" di judul karena mengubahnya
sekarang berarti mengubah pertanyaan penelitian setelah melihat hasil, dan itu praktik
yang lebih buruk daripada mencatat kelemahannya di sini.

**Kenapa ini tidak membuat analisisnya gugur.** Deteksi daerah yang jauh dari rata-rata
tetap sah dan tetap informatif — yang gugur hanya klaim bahwa ada *pola* yang disimpangi.
Dan R² yang mendekati nol itu sendiri temuan: ia menunjukkan variasi penetapan UMK antar
daerah terlalu kecil untuk menghasilkan perbedaan hasil ketenagakerjaan yang bisa diukur.
Lihat `docs/definisi_outlier.md` bagian 4 untuk klasifikasi kuadran, yang tidak memakai
asumsi linearitas dan memberi gambaran serupa.

**Catatan integritas.** Angka R² ini baru diketahui setelah definisi outlier dikunci dan
di-commit. Definisinya tidak diubah setelah angkanya keluar; kelemahannya dicatat. Kalau
definisinya digeser sekarang supaya hasilnya lebih rapi, seluruh nilai dari mengunci
definisi lebih dulu akan hilang.
