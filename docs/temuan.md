# UMK Riil dan Penyerapan Tenaga Kerja di Jawa Tengah, 2017–2025

**Najwa Putri Aulia** · November 2026
Data: BPS Provinsi Jawa Tengah · Kode dan data: [github.com/Awlnaptt/proyek-umk-tpt-jateng](https://github.com/Awlnaptt/proyek-umk-tpt-jateng)

---

## Pertanyaan

Kenaikan UMK diperdebatkan tiap tahun dengan argumen yang sama, tetapi jarang
diperiksa apa yang terjadi pada data kabupaten/kota setelahnya. Tulisan ini
menjawab pertanyaan sempit: selama 2017–2025, bagaimana perbedaan lintas 35
kabupaten/kota antara pertumbuhan upah minimum riil dan pergerakan penyerapan
tenaga kerja, dan daerah mana yang perubahannya jauh dari rata-rata provinsi?

Yang **tidak** dijawab: apakah upah minimum *menyebabkan* perubahan pengangguran —
alasannya di bagian terakhir, dan alasan itu menentukan bentuk seluruh analisis.

## Data

Panel 315 baris — 35 kabupaten/kota × 9 tahun — seluruhnya dari BPS Jawa Tengah.
Tiga keputusan memengaruhi hasil.

**Periode mulai 2017** karena BPS tidak menerbitkan TPT dan TPAK kabupaten/kota untuk
2016. Interpolasi ditolak: mengarang angka untuk tahun yang tidak diukur membuat
seri tampak lebih mulus daripada kenyataannya.

**Deflatornya dirantai dari laju inflasi tahunan.** Tahun dasar IHK Jawa Tengah
berganti dua kali dalam periode ini, cakupannya ikut berganti dari "gabungan 6 kota"
ke "provinsi". Memakai level indeks langsung akan menghasilkan "deflasi 23 persen"
pada 2020 — artefak pergantian tahun dasar, bukan peristiwa ekonomi.

**Satu nilai dikoreksi.** Tabel BPS mencatat UMK Klaten 2024 sebesar Rp 2.224.012,
SK Gubernur Rp 2.244.012. Nilai SK dipakai karena angka BPS 2024 tidak konsisten
dengan angka BPS 2025-nya sendiri: kenaikan 2025 seragam 6,5 persen, dan hanya
2.244.012 × 1,065 menghasilkan 2.389.873 — nilai BPS untuk Klaten 2025 itu.

## Tingkat provinsi

Upah minimum riil rata-rata naik **27 persen**, dari Rp 1,55 juta ke Rp 1,97 juta per
bulan dalam harga 2017, sementara harga naik 23,9 persen.

Kenaikan itu tidak terjadi setiap tahun. **2022 satu-satunya tahun upah riil turun**:
UMK nominal naik 0,55 persen sementara inflasi 5,63 persen. Pekerja menerima lebih
banyak rupiah dan membawa pulang lebih sedikit barang.

TPT provinsi bergerak dari 4,54 persen (2017), memuncak **6,40 persen pada 2020**,
lalu kembali ke 4,41 persen pada 2025 — sedikit di bawah titik awal.

Angka itu mudah disalahbaca, dan satu angka lain mencegahnya: **TPAK naik 5,22 poin
persen di ke-35 daerah tanpa kecuali**. TPT bisa turun karena orang mendapat
pekerjaan, tetapi juga karena orang berhenti mencari kerja, dan dalam data tahunan
keduanya terlihat identik kalau hanya TPT yang dibaca. Karena TPAK naik di semua
daerah, setiap penurunan TPT di periode ini nyata.

## Perbedaan antar daerah sangat kecil

Pertumbuhan upah riil kumulatif berkisar **23,8 persen (Sragen) sampai 32,5 persen
(Pati)** — rentang hanya **8,7 poin persen selama sembilan tahun**.

Itu masuk akal: pada rezim PP 78/2015 kenaikan dihitung dari inflasi dan pertumbuhan
ekonomi *nasional*, sehingga seragam; UMK 2025 pun naik 6,5 persen secara seragam. Konsekuensinya bukan
catatan teknis: dengan variasi sesempit itu, data ini tidak punya daya statistik
untuk pertanyaan kausal, berapa pun metodenya.

## Pola provinsi hampir tidak ada

Hubungan lintas daerah antara pertumbuhan upah riil dan perubahan TPT memberi
kemiringan −0,069 poin persen per 1 persen pertumbuhan upah, dengan **R² = 0,017**:
posisi sebuah daerah pada sumbu upah menjelaskan **1,7 persen** variasi perubahan
pengangguran.

Itu melemahkan konsep "menyimpang dari pola", dan diuji: residu garis regresi
berkorelasi **0,9915** dengan simpangan sederhana dari rata-rata, jadi garis itu
praktis hanya memusatkan data. Yang benar dilaporkan adalah "perubahan TPT daerah ini
jauh dari rata-rata provinsi" — bukan menyimpang dari suatu hubungan, karena hubungan
itu terlalu lemah untuk disimpangi.

## Daerah yang perubahannya jauh dari rata-rata

Definisinya dikunci **sebelum** hasil dilihat, dengan dua syarat wajib: residu
melebihi satu simpangan baku, **dan** perubahan TPT minimal 0,5 poin persen — ambang
kedua perlu karena TPT berasal dari survei sampel.

Syarat itu menyingkirkan banyak: **16 dari 35 daerah ada di zona kebisingan** —
hampir separuh kabupaten/kota mengalami perubahan pengangguran yang tidak dapat
dibedakan dari nol selama sembilan tahun. Sebelas daerah memenuhi keduanya, hampir
seimbang.

**TPT lebih tinggi dari rata-rata:** Sukoharjo (+2,05 pp), Kab. Semarang (+1,85),
Banyumas (+1,64), Cilacap (+1,10), Kab. Magelang (+1,08), Pemalang (+1,02).

**TPT lebih rendah:** Kota Tegal (−2,37), Kota Magelang (−2,37), Jepara (−1,54),
Kab. Pekalongan (−1,15), Sragen (−1,06).

Klasifikasi kuadran tanpa asumsi linearitas sama saja: dari 19 daerah di luar zona
kebisingan, sebarannya 6–5–5–3, tanpa kuadran dominan.

Yang menonjol bukan daftarnya, melainkan lemahnya pola. Sukoharjo dan Kota Magelang
punya pertumbuhan upah riil nyaris sama (25,8 dan 26,7 persen) tetapi TPT-nya bergerak
berlawanan sejauh 4,4 poin persen. Apa pun yang memisahkan keduanya, upah minimum
bukan penjelasannya.

## Apa yang tidak boleh disimpulkan

**Penetapan UMK tidak acak.** Sejak PP 36/2021 formulanya memakai variabel ekonomi
daerah: daerah yang tumbuh cepat mendapat kenaikan lebih besar *dan* cenderung punya
penyerapan lebih baik — bukan karena yang satu menyebabkan yang lain.

**UMK aturan hukum, bukan upah yang dibayarkan.** Sektor informal Jawa Tengah besar
dan tidak terikat UMK, jadi yang terukur adalah pergerakan *penetapan*, bukan upah
yang benar-benar diterima.

**Datanya terlalu sedikit dan terlalu seragam.** Desain kausal yang dipertimbangkan —
efek tetap dua arah, studi peristiwa, estimator perlakuan bertahap — dievaluasi dan
**ditolak** karena efek minimum terdeteksi beberapa kali lipat lebih besar daripada
efek yang masuk akal; penolakan itu beserta angkanya tercatat di repositori.

Keterbatasan lain: TPT dan TPAK dari Sakernas **Agustus**, tidak sebanding dengan
angka Februari; deflator tingkat provinsi, bukan per daerah; 2020–2021 terdistorsi
pandemi. Enam belas keterbatasan didokumentasikan lengkap.

## Penutup

Upah minimum riil naik 27 persen dalam sembilan tahun, dengan satu pengecualian:
2022, ketika inflasi melampaui kenaikan nominal. Penyerapan tenaga kerja membaik
secara nyata — TPT kembali di bawah level 2017 sementara partisipasi naik di ke-35
daerah. Dan perbedaan antar daerah sangat kecil, sehingga hampir tidak ada hubungan
lintas daerah yang bisa ditemukan.

Temuan terakhir itu yang paling berguna. Perdebatan tahunan tentang UMK sering
dibawakan seolah-olah penetapan kabupaten/kota menghasilkan hasil ketenagakerjaan yang
berbeda antar daerah. Dalam data ini penetapan itu sendiri hampir tidak berbeda antar
daerah, dan yang membedakan hasil mereka terletak di tempat lain.

---

### Catatan metode

Pipeline dari berkas unduhan BPS sampai panel final dapat dijalankan ulang dengan tiga
perintah; 122 uji otomatis memverifikasi struktur data, aritmetika, dan aturan
pelaporan. Definisi "menyimpang" di-commit sebelum hasil pertama dijalankan, dan
riwayat Git-nya adalah buktinya. Semua keputusan data, keterbatasan, dan satu koreksi
nilai tercatat di `docs/`.
