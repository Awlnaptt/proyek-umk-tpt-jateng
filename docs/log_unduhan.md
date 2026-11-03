# Log Unduhan

Isi tabel ini **saat** mengunduh, bukan sesudahnya.

Kolom `periode_sakernas` wajib diisi. TPT dari Sakernas Februari dan Agustus
tidak boleh dicampur antar tahun.

| Tanggal | Kode | Sumber | Tahun | Nama file | Periode Sakernas | Catatan |
|---|---|---|---|---|---|---|
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2025 | `tpt_jateng_2025.csv` | BELUM DIPASTIKAN | Unduhan CSV resmi. Halaman menyatakan terakhir diperbarui 6 November 2025. Nilai dicocokkan dengan tampilan situs: nol selisih. |
| 2026-11-03 | A1 | BPS Jateng — Tabel Statistik TPT menurut Kabupaten/Kota | 2015, 2017–2024 | `tpt_jateng_<tahun>.csv` | BELUM DIPASTIKAN | Sembilan file, diunduh satu per satu. Semua lolos parser: 35 kabupaten/kota per tahun, nol nilai kosong. |

## Tahun yang tidak tersedia

**TPT kabupaten/kota 2016 tidak ada di BPS.** Tidak muncul di pemilih tahun tabel A1.
Akibatnya periode analisis dipersempit ke 2017–2025. Lihat `docs/scope.md`.

Belum dicek apakah 2016 tersedia lewat jalur lain (tabel TPT+TPAK gabungan, publikasi
*Keadaan Ketenagakerjaan Jawa Tengah*, atau Web API BPS). Kalau ternyata ada, periode
bisa dikembalikan ke 2015–2025.

## Catatan format sumber

**Tabel BPS Jateng, unduhan CSV (diverifikasi pada 10 file TPT):**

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

## Yang masih harus dipastikan

- [ ] **Periode Sakernas** untuk seluruh seri TPT dan TPAK (Februari atau Agustus).
      Tidak tercantum di tabel maupun di file unduhan. Cari di publikasi
      *Keadaan Ketenagakerjaan Jawa Tengah* atau tanyakan ke layanan data BPS.
- [ ] **Ketersediaan TPT 2016** lewat jalur lain.
- [ ] **Tahun dasar IHK** dan apakah ada pergantian tahun dasar dalam periode 2017–2025.
