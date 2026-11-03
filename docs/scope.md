# Ruang Lingkup

**Terakhir diperbarui:** 2026-11-03

## Pertanyaan penelitian

> Bagaimana perbedaan lintas 35 kabupaten/kota di Jawa Tengah antara pertumbuhan UMK riil
> dan pergerakan TPT selama 2015–2025, dan daerah mana yang menyimpang dari pola provinsi?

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
3. **Ukuran dan presisi data.** 35 unit × 11 tahun = 385 baris, dengan TPT berasal dari
   survei sampel yang galat sampelnya besar di level kabupaten. Tidak memadai untuk
   identifikasi kausal.

## Batas

| Item | Nilai |
|---|---|
| Unit analisis | Kabupaten/kota di Provinsi Jawa Tengah |
| Jumlah unit | 35 |
| Periode | 2015–2025 |
| Frekuensi | Tahunan |
| Baris panel | 385 |

## Keluaran

1. Tabel panel bersih (`data/processed/panel_umk_tpt.csv`)
2. Dashboard Streamlit: peta, tren per daerah, scatter perubahan, panel keterbatasan
3. Tulisan 600–900 kata
4. `docs/keterbatasan.md` dengan minimal lima keterbatasan konkret

## Definisi "selesai"

- [ ] Repo bisa di-clone dan pipeline berjalan dari `data/raw/` sampai panel final
- [ ] Semua uji di `tests/` lolos
- [ ] Dashboard jalan
- [ ] `keterbatasan.md` terisi
- [ ] Tulisan selesai
