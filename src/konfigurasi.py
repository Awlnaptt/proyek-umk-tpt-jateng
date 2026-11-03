"""Konfigurasi jalur dan konstanta project."""
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
DATA_RAW = AKAR / "data" / "raw"
DATA_INTERIM = AKAR / "data" / "interim"
DATA_PROCESSED = AKAR / "data" / "processed"

TAHUN_AWAL = 2015
TAHUN_AKHIR = 2025
JUMLAH_WILAYAH = 35
PREFIKS_JATENG = "33"

# Kolom panel final
KOLOM_KUNCI = ["kode_wilayah", "tahun"]
KOLOM_INTI = ["umk_nominal", "ihk", "umk_riil", "tpt", "tpak", "pdrb_per_kapita"]

PANEL_FINAL = DATA_PROCESSED / "panel_umk_tpt.csv"
MASTER_WILAYAH = DATA_RAW / "master" / "kode_wilayah_jateng.csv"
