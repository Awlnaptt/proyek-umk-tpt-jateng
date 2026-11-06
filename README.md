# Analisis UMK Riil & TPT Kabupaten/Kota Jawa Tengah, 2015–2025

Project analisis data mandiri. Membandingkan pergerakan **Upah Minimum Kabupaten/Kota (UMK) riil**
dengan **Tingkat Pengangguran Terbuka (TPT)** di 35 kabupaten/kota Provinsi Jawa Tengah,
lalu mengidentifikasi daerah yang menyimpang dari pola provinsi.

## Pertanyaan penelitian

> Bagaimana perbedaan lintas 35 kabupaten/kota di Jawa Tengah antara pertumbuhan UMK riil
> dan pergerakan TPT selama 2015–2025, dan daerah mana yang menyimpang dari pola provinsi?

## Yang TIDAK dijawab project ini

Project ini **tidak** mengklaim hubungan sebab-akibat antara UMK dan TPT. Penetapan UMK
mempertimbangkan kondisi ekonomi daerah, sehingga UMK dan TPT sama-sama dipengaruhi faktor
yang sama (endogenitas). Lihat `docs/keterbatasan.md` sebelum menafsirkan hasil apa pun.

## Struktur

```
proyek-umk-tpt-jateng/
├── data/raw/          # unduhan asli BPS, read-only, IKUT di-commit (65 KB)
├── data/interim/      # hasil parsing per sumber
├── data/processed/    # satu tabel panel final
├── notebooks/         # 01_eksplorasi.ipynb, 02_analisis.ipynb
├── src/               # ekstrak.py, bersihkan.py, gabung.py
├── dashboard/         # app.py (Streamlit)
├── docs/              # scope.md, kamus_data.md, sumber_data.md, keterbatasan.md
└── tests/             # uji validasi panel
```

## Menjalankan

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Data mentah sudah ada di data/raw/, tidak perlu mengunduh apa pun.
# (Kalau ingin mengunduh sendiri dari BPS: docs/sumber_data.md)

# 1. Jalankan pipeline:
python src/ekstrak.py
python src/bersihkan.py
python src/gabung.py

# 2. Validasi
pytest tests/

# 3. Dashboard
streamlit run dashboard/app.py
```

## Aturan kerja

1. **`data/raw/` tidak pernah diedit manual.** Semua perubahan lewat skrip di `src/`.
2. **Join selalu pakai `kode_wilayah` 4 digit**, tidak pernah nama daerah.
3. **Isi `docs/log_unduhan.md` saat mengunduh**, bukan sesudahnya.
4. **Bersihkan output notebook sebelum commit.** Sebut nama filenya satu per satu:

   ```
   jupyter nbconvert --clear-output --inplace notebooks/01_eksplorasi.ipynb notebooks/02_analisis.ipynb
   ```

   Jangan pakai `notebooks/*.ipynb` di PowerShell: PowerShell tidak memperluas
   tanda bintang untuk program eksternal, jadi jupyter akan mencari file yang
   namanya benar-benar `*.ipynb` dan gagal. Di bash/WSL pola itu jalan, tetapi
   nama eksplisit aman di dua-duanya.

## Sumber data

Badan Pusat Statistik Provinsi Jawa Tengah dan JDIH Provinsi Jawa Tengah.
Daftar lengkap dengan status verifikasi tautan ada di `docs/sumber_data.md`.

## Status

🚧 Fase akuisisi data.
