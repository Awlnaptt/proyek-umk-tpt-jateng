# Definisi "Menyimpang dari Pola Provinsi"

**Ditulis:** 2026-11-05
**Status:** DIKUNCI sebelum hasil dilihat

---

## Mengapa dokumen ini ada

Pertanyaan penelitian project ini berbunyi "daerah mana yang menyimpang dari pola
provinsi". Kata "menyimpang" tidak punya arti tunggal: ia bergantung pada ambang yang
dipilih peneliti. Kalau ambangnya ditetapkan **setelah** melihat daerah mana yang keluar,
yang dihasilkan bukan temuan melainkan pencarian pola — ambang digeser sampai daftar
daerahnya terasa menarik, lalu dilaporkan seolah-olah ambang itu ditetapkan lebih dulu.

Dokumen ini ditulis dan di-commit **sebelum** satu pun hasil deteksi dijalankan.
Komit Git-nya adalah buktinya. Kalau nanti definisi ini perlu diubah, perubahannya
dicatat di bagian Riwayat Revisi di bawah beserta alasannya — bukan diedit diam-diam.

---

## 1. Variabel yang dibandingkan

| Peran | Variabel | Satuan |
|---|---|---|
| Perubahan upah | `pertumbuhan_umk_riil` kumulatif 2017→2025 | persen |
| Perubahan penyerapan | `delta_tpt` kumulatif 2017→2025 | poin persen |
| Konteks wajib | `delta_tpak` kumulatif 2017→2025 | poin persen |

**Periode dasar 2017 dan periode akhir 2025.** Bukan rata-rata seluruh periode, karena
2020–2021 terdistorsi pandemi (`keterbatasan.md` butir 6) dan akan menarik rata-rata
tanpa alasan substantif.

**TPAK wajib dilaporkan berdampingan.** TPT bisa turun karena orang mendapat pekerjaan,
tetapi juga karena orang berhenti mencari kerja dan keluar dari angkatan kerja
(`keterbatasan.md` butir 4). Daerah yang TPT-nya turun sementara TPAK-nya juga turun
**tidak boleh** disebut membaik.

---

## 2. Ambang kebisingan: 0,5 poin persen

`keterbatasan.md` butir 3 menyatakan bahwa TPT berasal dari Sakernas, survei berbasis
sampel, dan di level kabupaten perubahan 0,1–0,3 poin persen antar tahun tidak dapat
dibedakan dari galat sampel.

**Aturan:** perubahan TPT dengan nilai absolut **di bawah 0,5 poin persen** diperlakukan
sebagai "tidak dapat dibedakan dari nol" dan **tidak dibahas sebagai temuan**, berapa pun
peringkatnya.

Angka 0,5 dipilih sebagai ambang konservatif: dua kali lipat batas atas rentang
kebisingan yang disebut di butir 3. Ini **bukan** uji signifikansi statistik — galat baku
Sakernas per kabupaten tidak diterbitkan BPS, sehingga uji formal tidak mungkin
dilakukan. Ambang ini adalah kehati-hatian, dan harus disebut demikian.

---

## 3. Definisi utama: residu dari pola provinsi

Tetapkan pola provinsi sebagai hubungan linear antara pertumbuhan UMK riil dan perubahan
TPT lintas 35 kabupaten/kota:

```
delta_tpt_i = a + b * pertumbuhan_umk_riil_i + residu_i
```

`residu_i` adalah selisih antara perubahan TPT yang teramati di daerah i dan perubahan
TPT yang diperkirakan dari posisinya pada pola provinsi.

**Daerah disebut menyimpang bila kedua syarat terpenuhi:**

1. `|residu_i| > 1,0 × simpangan baku residu`, DAN
2. `|delta_tpt_i| >= 0,5 poin persen` (ambang kebisingan bagian 2)

Syarat kedua mencegah daerah dengan perubahan TPT yang sebenarnya nol dilaporkan sebagai
menyimpang hanya karena residunya besar relatif terhadap sebaran yang sempit.

**Mengapa 1,0 simpangan baku, bukan 2,0.** Dengan N=35, ambang 2 simpangan baku
diperkirakan menyisakan satu atau dua daerah saja — terlalu sedikit untuk dibahas, dan
rapuh terhadap perubahan satu titik data. Ambang 1,0 diperkirakan menghasilkan sekitar
sepuluh daerah pada sebaran normal. Angkanya ditetapkan sekarang dan **tidak digeser
setelah hasil dilihat**.

**Peringatan interpretasi.** Koefisien `b` pada persamaan di atas adalah **kemiringan
deskriptif**, bukan efek kausal. Ia tidak boleh dilaporkan sebagai "pengaruh UMK terhadap
TPT". Alasannya ada di `keterbatasan.md` butir 1: UMK ditetapkan dengan mempertimbangkan
kondisi ekonomi daerah, sehingga UMK dan TPT sama-sama dipengaruhi faktor yang sama.
Yang dipakai dari regresi ini **hanya residunya**, sebagai alat menemukan daerah yang
posisinya tidak biasa — bukan koefisiennya.

---

## 4. Definisi pendamping: klasifikasi kuadran

Dilaporkan berdampingan dengan definisi utama, bukan sebagai pengganti. Tanpa asumsi
linearitas apa pun.

Dua sumbu, dipotong pada **median** 35 daerah (bukan rata-rata, karena median tahan
terhadap pencilan):

- Sumbu X: `pertumbuhan_umk_riil` kumulatif — di atas / di bawah median
- Sumbu Y: `delta_tpt` kumulatif — naik / turun

| Kuadran | UMK riil | TPT | Label |
|---|---|---|---|
| I | di atas median | turun | upah naik tinggi, pengangguran turun |
| II | di bawah median | turun | upah naik rendah, pengangguran turun |
| III | di atas median | naik | upah naik tinggi, pengangguran naik |
| IV | di bawah median | naik | upah naik rendah, pengangguran naik |

Dengan 35 daerah (jumlah ganjil), median **adalah** nilai salah satu daerah.
Daerah itu masuk sisi "di bawah median", karena pemotongnya `> median`, bukan
`>=`. Pembagiannya jadi 17 di atas dan 18 di bawah. Dicatat di sini supaya
aturannya tidak ditentukan setelah melihat hasil — bukan karena satu daerah
mengubah kesimpulan apa pun.

Label kuadran **tidak** mengandung klaim sebab-akibat. "Upah naik tinggi, pengangguran
turun" menggambarkan posisi, bukan mekanisme.

Daerah dengan `|delta_tpt| < 0,5` poin persen ditandai **"di zona kebisingan"** dan
posisi kuadrannya tidak dibahas.

---

## 5. Yang TIDAK dilakukan

- **Tidak melaporkan nilai p atau selang keyakinan** untuk kemiringan provinsi. Dengan
  35 observasi dan outcome bergalat sampel yang besarnya tidak diketahui, angka itu akan
  menyesatkan presisinya.
- **Tidak menguji lag.** `pertumbuhan_umk_riil_lag1` dan `_lag2` ada di panel, tetapi
  mencoba beberapa lag lalu melaporkan yang paling menarik adalah p-hacking. Kalau lag
  dianalisis, **semua** lag dilaporkan, dan itu di luar ruang lingkup definisi ini.
- **Tidak mengeluarkan 2020–2021.** Perbandingan 2017 vs 2025 tidak menyentuh tahun
  antara, jadi distorsi pandemi tidak masuk ke perhitungan utama. Tren tahunan tetap
  menandai dua tahun itu sebagai anomali di grafik.
- **Tidak memakai `pdrb_per_kapita` sebagai pembanding utama.** Variabel itu punya
  patahan sensus 2020 yang besarnya berbeda per daerah (`keterbatasan.md` butir 12), dan
  hanya tersedia sampai 2024.

---

## 6. Aturan pelaporan

1. Tiap daerah yang disebut menyimpang dilaporkan dengan **empat angka**: pertumbuhan
   UMK riil, delta TPT, delta TPAK, dan residunya.
2. Daerah yang TPT-nya turun bersamaan dengan TPAK yang turun diberi catatan eksplisit
   bahwa penurunan TPT-nya **tidak berarti perbaikan**.
3. Jumlah daerah yang masuk zona kebisingan dilaporkan sebagai angka, bukan disembunyikan.
4. Kalau ternyata **tidak ada** daerah yang memenuhi kedua syarat, itu dilaporkan sebagai
   temuan — bukan alasan untuk melonggarkan ambang.

---

## Riwayat Revisi

| Tanggal | Perubahan | Alasan |
|---|---|---|
| 2026-11-05 | Versi awal, dikunci sebelum hasil dilihat | — |
| 2026-11-05 | **Tidak ada perubahan aturan.** Catatan temuan ditambahkan di bawah. | Transparansi |

### Catatan setelah definisi dijalankan (bukan perubahan aturan)

Dicatat di sini, bukan dengan mengubah aturan di atas, supaya jelas bahwa ambang
tidak digeser setelah hasil dilihat.

**Pola provinsi hampir tidak ada.** Regresi lintas daerah menghasilkan:

| Ukuran | Nilai |
|---|---|
| Kemiringan deskriptif | −0,069 pp TPT per 1% pertumbuhan UMK riil |
| Korelasi | −0,130 |
| R² | **0,017** — pola provinsi menjelaskan 1,7% varians perubahan TPT |
| SD residu | 1,010 pp (SD `delta_tpt` mentah: 1,003 pp) |

Karena R²-nya sekecil itu, "residu dari pola provinsi" secara praktis hampir sama
dengan "simpangan dari rata-rata provinsi": korelasi antara keduanya **0,9915**, dan
SD residu hanya 0,8% lebih kecil daripada SD `delta_tpt` mentah.

Konsekuensinya diuji langsung: mengganti definisi utama dengan "simpangan dari
rata-rata" menghasilkan **10 daerah** alih-alih 11, dan daftar yang berbeda hanya
**satu daerah** (Kabupaten Sragen).

**Artinya untuk pelaporan.** Garis regresi di definisi bagian 3 tidak boleh
dipresentasikan seolah-olah menjelaskan sesuatu. Ia hanya memusatkan data. Kalimat
yang benar adalah *"daerah ini perubahan TPT-nya jauh dari rata-rata provinsi"*, bukan
*"daerah ini menyimpang dari hubungan antara UMK dan TPT"* — hubungan itu terlalu lemah
untuk disimpangi.

Definisi aslinya tetap dipakai apa adanya. Yang berubah hanya cara hasilnya dibahasakan.

**Temuan kedua: TPAK naik di ke-35 daerah** (+0,40 sampai +10,50 poin persen). Tidak ada
satu pun daerah yang TPT-nya turun karena orang keluar dari angkatan kerja. Aturan 2 di
bagian 6 karena itu tidak perlu dipakai untuk satu daerah pun — tetapi aturannya tetap
ada di kode, karena kalau periode diperluas keadaan itu bisa berubah.
