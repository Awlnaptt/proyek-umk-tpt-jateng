# Log Unduhan

Isi tabel ini **saat** mengunduh, bukan sesudahnya.

Kolom `periode_sakernas` wajib diisi. TPT dari Sakernas Februari dan Agustus
tidak boleh dicampur antar tahun.

| Tanggal | Kode sumber | URL | Tahun | Nama file | Periode Sakernas | Catatan |
|---|---|---|---|---|---|---|
| 2026-11-03 | A1 | jateng.bps.go.id — Tabel Statistik TPT menurut Kabupaten/Kota | 2025 | `data/raw/tpt/tpt_jateng_2025.csv` | BELUM DIPASTIKAN | Unduhan resmi BPS, format CSV. Halaman menyatakan terakhir diperbarui 6 November 2025. Nilai sudah dicocokkan dengan isi tabel di situs: nol selisih. |

## Catatan format sumber

**Tabel BPS Jateng, unduhan CSV (diverifikasi pada TPT 2025):**

```
Jawa Tengah dan Kabupaten/Kota,
,Tingkat Pengangguran Terbuka (TPT) Menurut Kabupaten/Kota ... (Persen)
,2025
3300 PROVINSI JAWA TENGAH,4.66
3301 Kabupaten Cilacap,7.4
...
```

- Tiga baris header, lalu 36 baris data (1 provinsi + 35 kabupaten/kota)
- Kode wilayah dan nama menyatu di sel pertama, dipisah spasi
- **Desimal memakai titik** di file unduhan, meskipun situs menampilkannya
  dengan koma. `utilitas.ke_angka()` menerima keduanya.
- Satu file = satu tahun. Tombol Unduh tidak mengekspor seluruh rentang.

## Yang masih harus dipastikan

- [ ] **Periode Sakernas** untuk seluruh seri TPT dan TPAK (Februari atau Agustus).
      Tidak tercantum di tabel maupun di file unduhan. Cari di publikasi
      *Keadaan Ketenagakerjaan Jawa Tengah* atau tanyakan ke layanan data BPS.
- [ ] **Tahun dasar IHK** dan apakah ada pergantian tahun dasar dalam periode 2015–2025.
