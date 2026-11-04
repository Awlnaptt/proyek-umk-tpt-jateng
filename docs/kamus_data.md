# Kamus Data — Analisis UMK Riil & TPT Kabupaten/Kota Jawa Tengah

**Versi:** 0.1
**Terakhir diperbarui:** 2026-11-03
**Pemilik:** Lia

---

## 1. Ruang lingkup

| Item | Nilai |
|---|---|
| Unit analisis | Kabupaten/Kota di Provinsi Jawa Tengah |
| Jumlah unit | 35 |
| Periode | 2015–2025 (tahunan) |
| Perkiraan jumlah baris panel | 35 × 11 = 385 |
| Frekuensi | Tahunan |
| Bentuk akhir | Panel seimbang (balanced panel), format *long* |

**Pertanyaan yang dijawab:**
> Bagaimana perbedaan lintas 35 kabupaten/kota di Jawa Tengah antara pertumbuhan UMK riil dan pergerakan TPT selama 2015–2025, dan daerah mana yang menyimpang dari pola provinsi?

**Pertanyaan yang TIDAK dijawab:** apakah UMK *menyebabkan* perubahan TPT. Lihat `keterbatasan.md`.

---

## 2. Kunci (key) tabel panel

| Kolom | Tipe | Keterangan |
|---|---|---|
| `kode_wilayah` | string (4 digit) | Kode BPS kabupaten/kota, mis. `3374` = Kota Semarang. **Ini satu-satunya kunci join yang sah.** Simpan sebagai string agar nol di depan tidak hilang. |
| `tahun` | integer | 2015–2025 |

**Primary key panel:** (`kode_wilayah`, `tahun`) — wajib unik. Uji ini harus ada di skrip.

Kolom `nama_wilayah` boleh disimpan untuk keperluan tampilan, **tetapi tidak pernah dipakai untuk join.**

---

## 3. Variabel inti

### 3.1 `umk_nominal`
| Atribut | Isi |
|---|---|
| Definisi | Upah Minimum Kabupaten/Kota yang berlaku pada tahun berjalan |
| Satuan | Rupiah per bulan |
| Tipe | float |
| Sumber | SK Gubernur Jawa Tengah (JDIH Jateng); pembanding: tabel BPS Jateng |
| Cakupan | 35 unit, lengkap tiap tahun |
| Catatan penting | Nilai untuk tahun *t* ditetapkan lewat SK yang terbit pada November tahun *t−1*. Pastikan kamu mencatat **tahun berlakunya**, bukan tahun terbit SK. Kesalahan ini menggeser seluruh seri satu tahun. |
| Nilai hilang | Tidak diharapkan ada. Kalau ada → cek ulang sumber, jangan diimputasi. |

### 3.2 `ihk`
| Atribut | Isi |
|---|---|
| Definisi | Indeks Harga Konsumen, **dirantai sendiri dari laju inflasi tahunan** |
| Satuan | Indeks, 2017=100 |
| Cara dibangun | `ihk_2017 = 100`, lalu `ihk_t = ihk_(t-1) * (1 + inflasi_t/100)`. Dikerjakan di `ekstrak_ihk()`. Yang diunduh adalah sembilan angka laju inflasi, bukan level indeks. |
| Kenapa begitu | Tahun dasar IHK berganti dua kali dalam 2017–2025, **dan** cakupannya berganti dari "gabungan 6 kota" ke "provinsi". Merantai laju inflasi menghindari masalah tahun dasar sepenuhnya. Lihat `keterbatasan.md` butir 11. |
| Sumber | BPS Jateng, publikasi IHK & Inflasi tahunan — lihat `sumber_data.md` A5 |
| **Masalah cakupan** | IHK hanya dihitung untuk sebagian kota IHK di Jawa Tengah, bukan untuk 35 kabupaten/kota. Jadi deflator per-daerah **tidak tersedia lengkap**. |
| Keputusan yang diambil | Gunakan **IHK Provinsi Jawa Tengah** sebagai deflator tunggal untuk semua daerah. Konsekuensinya: perbedaan inflasi antar daerah diabaikan. Ini keterbatasan, bukan asumsi netral — wajib ditulis di `keterbatasan.md`. |
| Catatan | BPS pernah mengubah tahun dasar IHK. Kalau periodemu melewati perubahan tahun dasar, seri harus disambung (*splicing*) dulu, bukan ditempel begitu saja. |

### 3.3 `umk_riil` *(turunan)*
```
umk_riil = (umk_nominal / ihk_provinsi) * 100
```
| Atribut | Isi |
|---|---|
| Satuan | Rupiah pada harga tahun dasar |
| Alasan | UMK nominal lintas tahun tidak sebanding karena inflasi. Membandingkan nominal 2015 dan 2025 secara langsung adalah kesalahan dasar. |

### 3.4 `tpt`
| Atribut | Isi |
|---|---|
| Definisi | Tingkat Pengangguran Terbuka = persentase pengangguran terhadap angkatan kerja |
| Satuan | Persen |
| Tipe | float |
| Sumber | BPS Provinsi Jawa Tengah, hasil Sakernas |
| **Periode survei** | Sakernas dilaksanakan Februari dan Agustus. Rilis level kabupaten/kota umumnya memakai **Agustus**. Catat periode yang kamu pakai di kolom `periode_sakernas` dan **jangan mencampur Februari dengan Agustus antar tahun.** |
| **Presisi** | Estimasi berbasis survei sampel. Di level kabupaten, galat sampel relatif besar. Perubahan 0,1–0,3 poin persen antar tahun tidak dapat ditafsirkan sebagai perubahan nyata tanpa informasi galat baku. |
| Anomali yang diketahui | 2020–2021 terpengaruh pandemi. Jangan perlakukan sebagai tahun normal dalam perhitungan tren. |

### 3.5 `tpak`
| Atribut | Isi |
|---|---|
| Definisi | Tingkat Partisipasi Angkatan Kerja |
| Satuan | Persen |
| Sumber | sama dengan TPT (Sakernas) |
| Fungsi | Variabel kontrol konteks. TPT bisa turun semata-mata karena orang keluar dari angkatan kerja, bukan karena mereka mendapat pekerjaan. Tanpa TPAK, penurunan TPT bisa salah dibaca. |

### 3.6 `pdrb_per_kapita`
| Atribut | Isi |
|---|---|
| Definisi | PDRB atas dasar harga konstan dibagi jumlah penduduk |
| Satuan | Rupiah per kapita per tahun |
| Sumber | BPS Jateng |
| **Wajib** | Gunakan **harga konstan (ADHK)**, bukan harga berlaku (ADHB). ADHB mengandung inflasi dan akan menghasilkan tren pertumbuhan palsu. |
| Fungsi | Proksi tingkat kemajuan ekonomi daerah |

---

## 4. Variabel turunan

| Kolom | Rumus | Satuan | Catatan |
|---|---|---|---|
| `pertumbuhan_umk_riil` | `(umk_riil_t / umk_riil_{t-1} - 1) * 100` | persen | Kosong pada tahun pertama |
| `delta_tpt` | `tpt_t - tpt_{t-1}` | **poin persen** | TPT sudah berupa persentase, jadi selisihnya poin persen, bukan persen. Salah label di sini akan salah di seluruh laporan. |
| `rasio_umk_pdrb` | `(umk_riil * 12) / pdrb_per_kapita` | rasio | Indikator seberapa "mengikat" upah minimum relatif terhadap output daerah |
| `klaster_wilayah` | manual | kategori | Kota / kabupaten industri / kabupaten agraris. Diperlukan agar perbandingan tidak menyamakan Kota Semarang dengan Kabupaten Wonogiri. |

---

## 5. Konvensi

- **Nama kolom:** `snake_case`, bahasa Indonesia, tanpa singkatan ambigu
- **Nilai hilang:** `NaN`. **Jangan pernah mengisi 0.** Nol dan tidak-tersedia adalah dua hal berbeda.
- **Encoding:** UTF-8
- **Pemisah desimal:** titik (`.`) di file terproses, meskipun sumber BPS memakai koma
- **Format tanggal:** ISO `YYYY-MM-DD`
- **Format panel:** *long* — satu baris = satu (wilayah, tahun)

---

## 6. Jebakan kualitas data yang sudah diketahui

1. **"Kabupaten Semarang" ≠ "Kota Semarang".** Berlaku juga untuk Tegal, Pekalongan, Magelang, dan Pekalongan. Join berbasis nama akan menghasilkan duplikat atau baris hilang secara diam-diam.
2. **Baris agregat.** File BPS sering menyertakan baris "Jawa Tengah" di tengah atau akhir tabel. Baris ini bukan kabupaten dan akan merusak semua rata-rata kalau ikut terbawa.
3. **Header Excel berlapis.** Judul di baris 1–3, header dua tingkat. Perlu `skiprows` yang eksplisit dan diverifikasi per file, bukan asumsi tunggal untuk semua tahun.
4. **Format angka.** Pemisah ribuan titik, desimal koma, kadang ada "Rp" dan spasi non-breaking. Semua harus dibersihkan sebelum konversi ke float.
5. **Inkonsistensi antar sumber.** Nilai UMK di SK Gubernur dan di tabel BPS bisa berbeda pada beberapa daerah (pembulatan). Tentukan **satu sumber otoritatif** (disarankan: SK Gubernur) dan catat keputusannya.

---

## 7. Uji validasi wajib (jalankan di skrip, bukan manual)

```
assert panel.duplicated(["kode_wilayah", "tahun"]).sum() == 0
assert panel["kode_wilayah"].nunique() == 35
assert panel.groupby("tahun").size().eq(35).all()
assert panel["tpt"].between(0, 25).all()
assert panel["umk_nominal"].between(1_000_000, 10_000_000).all()
assert panel["kode_wilayah"].str.len().eq(4).all()
assert "Jawa Tengah" not in panel["nama_wilayah"].values
```

Kalau salah satu gagal, pipeline berhenti. Jangan dilewati.
