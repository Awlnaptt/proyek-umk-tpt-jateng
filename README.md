# UMK Riil & Penyerapan Tenaga Kerja, Jawa Tengah 2017–2025

Analisis data mandiri atas **upah minimum kabupaten/kota (UMK) riil** dan
**penyerapan tenaga kerja** di 35 kabupaten/kota Jawa Tengah, seluruhnya dari
data Badan Pusat Statistik.

**[📊 Buka situs](https://awlnaptt.github.io/proyek-umk-tpt-jateng/)** · **[📄 Baca temuan lengkap (900 kata)](docs/temuan.md)** · **[⚠️ Keterbatasan (16 butir)](docs/keterbatasan.md)**

---

## Tiga temuan

**1. Upah minimum riil naik 27 persen, dan 2022 satu-satunya tahun ia turun.**
Dari Rp 1,55 juta ke Rp 1,97 juta per bulan dalam harga 2017, sementara harga
naik 23,9 persen. Pada 2022 UMK nominal naik 0,55 persen sementara inflasi 5,63
persen — pekerja menerima lebih banyak rupiah dan membawa pulang lebih sedikit
barang.

**2. Penyerapan tenaga kerja membaik, dan itu bisa dipastikan.** TPT provinsi
bergerak dari 4,54 persen (2017) ke 4,41 persen (2025), memuncak 6,40 persen
pada 2020. TPT yang turun bisa berarti orang mendapat pekerjaan **atau** orang
berhenti mencari kerja, dan dalam data tahunan keduanya terlihat identik. Yang
memutuskan: **TPAK naik 5,22 poin persen di ke-35 daerah tanpa kecuali**, jadi
penurunan TPT di periode ini nyata.

**3. Perbedaan antar daerah terlalu kecil untuk menghasilkan pola.**
Pertumbuhan upah riil kumulatif hanya berkisar 23,8 persen (Sragen) sampai 32,5
persen (Pati) — rentang **8,7 poin persen selama sembilan tahun**, karena
formula UMK mengacu variabel provinsi dan nasional. Akibatnya hubungan lintas
daerah antara upah dan pengangguran punya **R² = 0,017**: posisi sebuah daerah
pada sumbu upah menjelaskan 1,7 persen variasi perubahan pengangguran. Dan
**16 dari 35 daerah** perubahan pengangguran di dalamnya tidak dapat dibedakan
dari galat sampel survei.

Temuan ketiga yang paling berguna. Perdebatan tahunan tentang UMK sering
dibawakan seolah-olah penetapan kabupaten/kota menghasilkan hasil
ketenagakerjaan yang berbeda antar daerah. Dalam data ini penetapan itu sendiri
hampir tidak berbeda antar daerah.

## Yang TIDAK dijawab

Project ini **tidak** mengklaim hubungan sebab-akibat antara UMK dan penyerapan
tenaga kerja. Tiga alasan, dan ketiganya tidak bisa diakali dengan metode:

1. **Penetapan UMK tidak acak.** Sejak PP 36/2021 formulanya memakai variabel
   ekonomi daerah, jadi daerah yang tumbuh cepat mendapat kenaikan lebih besar
   *dan* cenderung punya penyerapan lebih baik.
2. **UMK adalah aturan hukum, bukan upah yang dibayarkan.** Sektor informal
   Jawa Tengah besar dan tidak terikat UMK.
3. **Datanya terlalu seragam.** Desain kausal — efek tetap dua arah, studi
   peristiwa, estimator perlakuan bertahap — dievaluasi dan **ditolak**, karena
   efek minimum yang bisa dideteksi beberapa kali lipat lebih besar daripada
   efek yang masuk akal.

Baca `docs/keterbatasan.md` sebelum menafsirkan angka apa pun di sini.

## Yang membuat angka di repo ini bisa dipercaya

- **Definisi "menyimpang" dikunci sebelum hasil dilihat.** `docs/definisi_outlier.md`
  ter-commit lebih dulu, dan riwayat Git-nya buktinya. Ambangnya tidak pernah
  digeser setelah angkanya keluar.
- **Kelemahan metodenya dicatat, bukan disembunyikan.** R² 0,017 membuat
  konsep "menyimpang dari pola" nyaris kosong; residu regresi berkorelasi
  0,9915 dengan simpangan sederhana dari rata-rata. Itu tertulis di dokumennya
  sendiri (butir 16).
- **Satu kesalahan di tabel resmi BPS ditemukan dan dikoreksi** — UMK Klaten
  2024 — dengan bukti dari konsistensi internal BPS sendiri, dan nilai aslinya
  tetap tercatat. Lihat `docs/keterbatasan.md` butir 14.
- **Data mentah ikut di-commit** (49 berkas, 65 KB), jadi siapa pun bisa clone
  dan memverifikasi angkanya tanpa mengunduh apa pun.
- **137 uji otomatis**, termasuk uji yang gagal kalau panel di repo tidak lagi
  cocok dengan data mentahnya.
- **Tanpa p-value dan tanpa selang kepercayaan**, karena ini populasi lengkap
  35 daerah, bukan sampel acak dari populasi yang lebih besar.

## Struktur

```
proyek-umk-tpt-jateng/
├── data/raw/          # unduhan asli BPS, read-only, IKUT di-commit (65 KB)
├── data/interim/      # hasil parsing per sumber (tidak di-commit)
├── data/processed/    # panel final + hasil + manifest (di-commit)
├── notebooks/         # 01_eksplorasi.ipynb, 02_analisis.ipynb
├── src/               # ekstrak, bersihkan, gabung, analisis, sajikan, manifest
├── dashboard/         # app.py (Streamlit, versi lama)
├── docs/              # situs statis (index.html, app.js, data/*.json) +
│                      #   scope, kamus_data, sumber_data, keterbatasan,
│                      #   definisi_outlier, temuan
└── tests/             # 137 uji
```

## Menjalankan

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows;  source .venv/bin/activate di Linux/mac
pip install -r requirements-dev.txt
```

`requirements.txt` hanya memuat runtime dashboard (pandas, numpy, streamlit),
karena Streamlit Cloud memasang semua isinya saat deploy. Untuk notebook,
pipeline dan uji, pakai `requirements-dev.txt` seperti di atas.

Data mentah sudah ada di `data/raw/`, **tidak perlu mengunduh apa pun.** Panel
final juga sudah di-commit, jadi dashboard bisa langsung dijalankan:

```bash
streamlit run dashboard/app.py
```

Di Windows bisa juga klik dua kali **`jalankan_dashboard.bat`**. Jendela hitam
yang muncul adalah server-nya, bukan error — biarkan terbuka selama memakai
dashboard.

Untuk membangun ulang panel dari data mentah:

```bash
python src/ekstrak.py
python src/bersihkan.py
python src/gabung.py
python src/manifest.py      # WAJIB setelah membangun ulang, lihat di bawah
pytest tests/
```

## Situs statis (pengganti dashboard Streamlit)

`docs/` berisi situs HTML/CSS/JS statis — semua grafiknya memakai spek
Vega-Lite yang SAMA PERSIS dipakai dashboard Streamlit (dibuat oleh fungsi di
`src/sajikan.py`, yang sama yang diuji 62 tes), jadi tidak ada logika grafik
yang ditulis ulang. `src/export_web.py` memanggil fungsi-fungsi itu dan
menyimpan hasilnya sebagai file JSON statis.

Untuk membangun ulang situsnya (perlu dijalankan lagi kalau data berubah):

```bash
python src/export_web.py
```

Lalu buka situsnya lewat server lokal (bukan dobel-klik `index.html`, karena
browser memblokir `fetch()` ke file JSON dari `file://`):

```bash
cd docs
python -m http.server
# buka http://localhost:8000
```

**Menerbitkan ke GitHub Pages** (gratis, repo harus public):

1. Push `docs/` ke GitHub
2. Buka repo → **Settings → Pages**
3. Source: **Deploy from a branch**, Branch `main`, folder **`/docs`**, **Save**
4. Tunggu 1-2 menit, link-nya muncul di halaman yang sama:
   `https://awlnaptt.github.io/proyek-umk-tpt-jateng/`

Dashboard Streamlit lama (`dashboard/app.py`, live di
<https://umk-tpt-jateng.streamlit.app>) tetap ada untuk eksplorasi cepat tanpa
build step.

## Aturan kerja

1. **`data/raw/` tidak pernah diedit manual.** Semua perubahan lewat skrip di
   `src/`. Koreksi nilai ditaruh di `data/raw/umk_koreksi/`, terpisah, dengan
   alasan dan sumbernya.
2. **Join selalu pakai `kode_wilayah` 4 digit**, tidak pernah nama daerah.
3. **Satu folder di `data/raw/` = satu variabel.** `src/ekstrak.py` membaca
   semua `*.csv` dalam satu folder sebagai satu variabel, jadi menaruh dua
   variabel berbeda di satu folder akan menumpuknya tanpa error.
4. **Jalankan `python src/manifest.py` setiap kali panel dibangun ulang.**
   Kalau uji kesegaran gagal, jangan perbarui manifest supaya hijau —
   bangun ulang panelnya dulu, periksa perubahannya memang dikehendaki, baru
   perbarui manifest. Memperbarui manifest saja hanya memadamkan alarmnya.
5. **Bersihkan output notebook sebelum commit.** Sebut nama filenya satu per
   satu:

   ```
   jupyter nbconvert --clear-output --inplace notebooks/01_eksplorasi.ipynb notebooks/02_analisis.ipynb
   ```

   Jangan pakai `notebooks/*.ipynb` di PowerShell: PowerShell tidak memperluas
   tanda bintang untuk program eksternal, jadi jupyter akan mencari file yang
   namanya benar-benar `*.ipynb` dan gagal. Di bash/WSL pola itu jalan, tetapi
   nama eksplisit aman di dua-duanya.

## Sumber data

Badan Pusat Statistik Provinsi Jawa Tengah dan JDIH Provinsi Jawa Tengah.
Daftar lengkap dengan status verifikasi tautan ada di `docs/sumber_data.md`;
riwayat unduhan di `docs/log_unduhan.md`.

TPT dan TPAK berasal dari **Sakernas Agustus**, jadi tidak sebanding dengan
angka Sakernas Februari yang juga diterbitkan BPS.

## Status

✅ **Selesai.** Tujuh butir "Definisi selesai" di `docs/scope.md` tercapai:
pipeline berjalan dari data mentah sampai panel, 137 uji lolos, 16 keterbatasan
terdokumentasi, definisi outlier terkunci sebelum hasil, dua notebook selesai,
dashboard jalan, tulisan 900 kata selesai.
