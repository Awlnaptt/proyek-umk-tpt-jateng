"""Konfigurasi jalur dan konstanta project."""
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
DATA_RAW = AKAR / "data" / "raw"
DATA_INTERIM = AKAR / "data" / "interim"
DATA_PROCESSED = AKAR / "data" / "processed"

# Periode analisis: 2017-2025.
# 2015 ikut diunduh dan tersimpan di data/raw/, tetapi TIDAK dipakai, karena
# TPT kabupaten/kota 2016 tidak tersedia di BPS. Dengan lubang di 2016, baris
# 2015 terisolasi dan tidak bisa dihubungkan ke 2017 sebagai perubahan tahunan.
# Lihat docs/scope.md dan docs/keterbatasan.md.
TAHUN_AWAL = 2017
TAHUN_AKHIR = 2025
TAHUN_DIHARAPKAN = list(range(TAHUN_AWAL, TAHUN_AKHIR + 1))

JUMLAH_WILAYAH = 35
PREFIKS_JATENG = "33"
KODE_PROVINSI = "3300"

# Kolom panel final
KOLOM_KUNCI = ["kode_wilayah", "tahun"]
KOLOM_INTI = ["umk_nominal", "ihk", "umk_riil", "tpt", "tpak", "pdrb_per_kapita"]

PANEL_FINAL = DATA_PROCESSED / "panel_umk_tpt.csv"
MASTER_WILAYAH = DATA_RAW / "master" / "kode_wilayah_jateng.csv"
