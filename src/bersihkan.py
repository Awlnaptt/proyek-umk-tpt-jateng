"""Tahap 2 — Pembersihan: data/interim/ -> data/interim/*_bersih.csv

Menyeragamkan tipe, membuang baris agregat, menormalkan kode wilayah.
Status: KERANGKA.
"""
import sys
import pandas as pd

from konfigurasi import DATA_INTERIM, MASTER_WILAYAH, JUMLAH_WILAYAH
from utilitas import ke_angka, buang_baris_agregat, pastikan_kode_string


def muat_master_wilayah() -> pd.DataFrame:
    """Tabel master 35 kabupaten/kota: kode_wilayah (4 digit) + nama_wilayah.

    File ini dibuat manual sekali dan di-commit ke repo. Semua join bergantung padanya.
    """
    if not MASTER_WILAYAH.exists():
        raise FileNotFoundError(
            f"{MASTER_WILAYAH} belum ada. Buat lebih dulu — ini file pertama project."
        )
    master = pd.read_csv(MASTER_WILAYAH, dtype={"kode_wilayah": str})
    assert len(master) == JUMLAH_WILAYAH, f"Master harus {JUMLAH_WILAYAH} baris, ada {len(master)}"
    assert master["kode_wilayah"].is_unique, "Kode wilayah duplikat di master"
    return master


def bersihkan_satu(nama: str) -> pd.DataFrame:
    berkas = DATA_INTERIM / f"{nama}.csv"
    df = pd.read_csv(berkas, dtype={"kode_wilayah": str})
    df = buang_baris_agregat(df)
    df = pastikan_kode_string(df)
    return df


def main() -> int:
    master = muat_master_wilayah()
    print(f"Master wilayah: {len(master)} baris")
    for nama in ["tpt_tpak", "umk", "ihk", "pdrb"]:
        berkas = DATA_INTERIM / f"{nama}.csv"
        if not berkas.exists():
            print(f"[lewati] {nama}: belum ada")
            continue
        df = bersihkan_satu(nama)
        keluaran = DATA_INTERIM / f"{nama}_bersih.csv"
        df.to_csv(keluaran, index=False)
        print(f"[selesai] {nama}: {len(df)} baris -> {keluaran}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
