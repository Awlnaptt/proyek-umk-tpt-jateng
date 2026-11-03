"""Tahap 3 — Penggabungan: data/interim/*_bersih.csv -> data/processed/panel_umk_tpt.csv

Join SELALU memakai (kode_wilayah, tahun). Tidak pernah nama daerah:
"Kabupaten Semarang" dan "Kota Semarang" adalah dua entitas berbeda, dan join
berbasis nama gagal secara diam-diam.

Status: KERANGKA untuk bagian pembacaan; logika variabel turunan sudah final.
"""
import sys
import pandas as pd

from konfigurasi import (
    DATA_INTERIM, DATA_PROCESSED, PANEL_FINAL,
    KOLOM_KUNCI, TAHUN_AWAL, TAHUN_AKHIR,
)
from bersihkan import muat_master_wilayah


def hitung_umk_riil(df: pd.DataFrame) -> pd.DataFrame:
    """UMK riil = (UMK nominal / IHK provinsi) * 100.

    Membandingkan UMK nominal lintas tahun tanpa deflasi adalah kesalahan dasar.
    Deflator yang dipakai adalah IHK provinsi, bukan per daerah — lihat
    docs/keterbatasan.md butir 2.
    """
    df = df.copy()
    df["umk_riil"] = (df["umk_nominal"] / df["ihk"]) * 100
    return df


def tambah_variabel_turunan(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(KOLOM_KUNCI).copy()
    g = df.groupby("kode_wilayah", sort=False)

    # Pertumbuhan UMK riil, dalam PERSEN
    df["pertumbuhan_umk_riil"] = g["umk_riil"].pct_change() * 100

    # Perubahan TPT, dalam POIN PERSEN (bukan persen — TPT sudah persentase)
    df["delta_tpt"] = g["tpt"].diff()

    # Perubahan TPAK, poin persen
    df["delta_tpak"] = g["tpak"].diff()

    # Seberapa "mengikat" upah minimum relatif terhadap output daerah
    df["rasio_umk_pdrb"] = (df["umk_riil"] * 12) / df["pdrb_per_kapita"]

    # Lag untuk analisis — dilaporkan SEMUANYA, bukan hanya yang hasilnya bagus
    for k in (1, 2):
        df[f"pertumbuhan_umk_riil_lag{k}"] = g["pertumbuhan_umk_riil"].shift(k)

    return df


def validasi(df: pd.DataFrame) -> None:
    """Uji wajib. Kalau gagal, pipeline berhenti — jangan dilewati."""
    assert df.duplicated(KOLOM_KUNCI).sum() == 0, "Ada duplikat (kode_wilayah, tahun)"
    assert df["kode_wilayah"].nunique() == 35, f"Harus 35 wilayah, ada {df['kode_wilayah'].nunique()}"
    assert df.groupby("tahun").size().eq(35).all(), "Ada tahun yang tidak lengkap 35 wilayah"
    assert df["kode_wilayah"].str.len().eq(4).all(), "Kode wilayah bukan 4 digit"
    assert df["tahun"].between(TAHUN_AWAL, TAHUN_AKHIR).all(), "Tahun di luar rentang"
    assert df["tpt"].between(0, 25).all(), "TPT di luar rentang masuk akal"
    assert df["umk_nominal"].between(1_000_000, 10_000_000).all(), "UMK di luar rentang masuk akal"
    assert not df["nama_wilayah"].str.contains("Jawa Tengah", na=False).any(), \
        "Baris agregat provinsi ikut terbawa"
    print("Validasi lolos.")


def main() -> int:
    master = muat_master_wilayah()

    try:
        tpt = pd.read_csv(DATA_INTERIM / "tpt_tpak_bersih.csv", dtype={"kode_wilayah": str})
        umk = pd.read_csv(DATA_INTERIM / "umk_bersih.csv", dtype={"kode_wilayah": str})
        ihk = pd.read_csv(DATA_INTERIM / "ihk_bersih.csv")
        pdrb = pd.read_csv(DATA_INTERIM / "pdrb_bersih.csv", dtype={"kode_wilayah": str})
    except FileNotFoundError as e:
        print(f"Belum bisa digabung — file interim belum lengkap: {e}")
        return 1

    panel = (
        master
        .merge(tpt, on="kode_wilayah", how="left", validate="one_to_many")
        .merge(umk, on=KOLOM_KUNCI, how="left", validate="one_to_one")
        .merge(ihk, on="tahun", how="left")          # IHK provinsi: satu nilai per tahun
        .merge(pdrb, on=KOLOM_KUNCI, how="left", validate="one_to_one")
    )

    panel = hitung_umk_riil(panel)
    panel = tambah_variabel_turunan(panel)
    validasi(panel)

    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    panel.to_csv(PANEL_FINAL, index=False)
    print(f"Panel final: {len(panel)} baris -> {PANEL_FINAL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
