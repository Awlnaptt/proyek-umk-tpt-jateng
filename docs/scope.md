# Ruang Lingkup

**Terakhir diperbarui:** 2026-11-03

## Pertanyaan penelitian

> Bagaimana perbedaan lintas 35 kabupaten/kota di Jawa Tengah antara pertumbuhan UMK riil
> dan pergerakan TPT selama 2017–2025, dan daerah mana yang menyimpang dari pola provinsi?

Pertanyaan ini sengaja **deskriptif-komparatif**, bukan kausal.

## Mengapa bukan pertanyaan kausal

Rumusan awal project ini adalah "apakah kenaikan UMK berkorelasi dengan penurunan TPT
1–2 tahun kemudian". Rumusan itu ditolak karena tiga alasan:

1. **Arah teoritis ambigu.** Model pasar tenaga kerja kompetitif memprediksi kenaikan upah
   minimum menaikkan pengangguran; model monopsoni memprediksi sebaliknya. Merumuskan
   "penurunan pengangguran" sebagai ekspektasi default berarti menyelundupkan jawaban
   ke dalam pertanyaan.
2. **Endogenitas.** UMK tidak ditetapkan acak — penetapannya mempertimbangkan pertumbuhan
   ekonomi, inflasi, dan kebutuhan hidup layak daerah. UMK dan TPT sama-sama dipengaruhi
   kondisi ekonomi daerah, sehingga korelasi apa pun tidak dapat ditafsirkan sebagai efek kausal.
3. **Ukuran dan presisi data.** 315 baris, dengan TPT berasal dari survei sampel yang
   galat sampelnya besar di level kabupaten. Tidak memadai untuk identifikasi kausal.

## Periode: mengapa 2017–2025, bukan 2015–2025

**TPT kabupaten/kota tahun 2016 tidak tersedia di BPS.** Konsekuensinya:

- Dengan lubang di 2016, baris 2015 terisolasi — tidak bisa dihubungkan ke 2017 sebagai
  perubahan tahunan.
- pandas `.diff()` dan `.pct_change()` membandingkan baris dengan baris sebelumnya dalam
  urutan, bukan dengan tahun sebelumnya yang sebenarnya. Pada panel berlubang keduanya
  menghasilkan perubahan dua tahun yang tercatat sebagai perubahan satu tahun, **tanpa
  error dan tanpa peringatan**.

Dua langkah diambil:

1. Periode dipersempit ke 2017–2025, sembilan tahun berurutan tanpa lubang.
2. Semua variabel turunan tetap dihitung lewat fungsi yang sadar lubang tahun
   (`selisih`, `pertumbuhan`, `geser` di `src/gabung.py`), sebagai pengaman kalau
   variabel lain (UMK, IHK, PDRB) ternyata juga punya tahun yang bolong.

File TPT 2015 tetap disimpan di `data/raw/tpt/` — data mentah tidak dibuang. Yang
dibatasi adalah periode analisisnya, di `src/gabung.py`.

**Interpolasi 2016 tidak dilakukan.** Mengarang angka pengangguran untuk 35 daerah
dari rata-rata tahun di sekitarnya adalah fabrikasi data.

## Batas

| Item | Nilai |
|---|---|
| Unit analisis | Kabupaten/kota di Provinsi Jawa Tengah |
| Jumlah unit | 35 |
| Periode | 2017–2025 (9 tahun berurutan) |
| Baris panel | 315 |
| Frekuensi | Tahunan |

## Keluaran

1. Tabel panel bersih (`data/processed/panel_umk_tpt.csv`)
2. Dashboard: peta, tren per daerah, scatter perubahan, panel keterbatasan
3. Tulisan 600–900 kata
4. `docs/keterbatasan.md` dengan minimal lima keterbatasan konkret

## Definisi "selesai"

- [ ] Repo bisa di-clone dan pipeline berjalan dari `data/raw/` sampai panel final
- [ ] Semua uji di `tests/` lolos
- [ ] Dashboard jalan
- [ ] `keterbatasan.md` terisi
- [ ] Tulisan selesai

## Status akuisisi data

| Variabel | Status | Catatan |
|---|---|---|
| TPT | ✅ 2015, 2017–2025 | Unduhan CSV resmi BPS |
| TPAK | ⬜ belum | Tabel A2 |
| UMK | ⬜ belum | SK Gubernur / API BPS |
| IHK | ⬜ belum | Tahun dasar harus dicatat |
| PDRB ADHK | ⬜ belum | Jangan tertukar dengan ADHB |
| GeoJSON | ⬜ belum | Untuk peta |
