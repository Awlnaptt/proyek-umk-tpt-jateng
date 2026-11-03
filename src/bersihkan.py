"""Tahap 2 — Pembersihan: data/interim/<nama>.csv -> data/interim/<nama>_bersih.csv

Menyeragamkan tipe, membuang baris agregat, menormalkan kode wilayah.
Status: KERANGKA.

NAMA SUMBER HARUS SAMA DI TIGA TEMPAT
-------------------------------------
Nama di SUMBER_WILAYAH / SUMBER_PROVINSI di bawah harus sama persis dengan
nama file yang ditulis src/ekstrak.py dan nama yang dibaca src/gabung.py.
Kalau tidak cocok, tahap ini hanya mencetak "[lewati]" — bukan error — dan
src/gabung.py gagal dengan FileNotFoundError yang penyebabnya ada di sini,
bukan di sana.
"""
import sys
import pandas as pd

from konfigurasi import DATA_INTERIM, MASTER_WILAYAH, JUMLAH_WILAYAH
from utilitas import buang_baris_agregat, pastikan_kode_string

# Sumber per kabupaten/kota: punya kode_wilayah dan nama_wilayah.
SUMBER_WILAYAH = ["tpt", "tpak", "umk", "pdrb"]
# Sumber tingkat provinsi: satu nilai per tahun, tanpa kode wilayah.
# IHK dipisah karena buang_baris_agregat() dan pastikan_kode_string()
# memerlukan kolom yang memang tidak ada di tabel provinsi.
SUMBER_PROVINSI = ["ihk"]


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


def bersihkan_satu(nama: str, master: pd.DataFrame) -> pd.DataFrame:
    """Bersihkan satu sumber per kabupaten/kota."""
    berkas = DATA_INTERIM / f"{nama}.csv"
    df = pd.read_csv(berkas, dtype={"kode_wilayah": str})
    df = buang_baris_agregat(df)
    df = pastikan_kode_string(df)

    # Kode yang tidak ada di master berarti sumbernya berubah atau salah urai.
    # Lebih baik berhenti di sini daripada kehilangan baris diam-diam saat join.
    asing = set(df["kode_wilayah"]) - set(master["kode_wilayah"])
    if asing:
        raise ValueError(f"{nama}: kode wilayah tidak ada di master: {sorted(asing)}")
    return df


def bersihkan_provinsi(nama: str) -> pd.DataFrame:
    """Bersihkan satu sumber tingkat provinsi (satu nilai per tahun)."""
    df = pd.read_csv(DATA_INTERIM / f"{nama}.csv")
    if "tahun" not in df.columns:
        raise ValueError(f"{nama}: kolom 'tahun' tidak ada")
    if df["tahun"].duplicated().any():
        raise ValueError(f"{nama}: ada tahun duplikat — harusnya satu nilai per tahun")
    return df


def main() -> int:
    master = muat_master_wilayah()
    print(f"Master wilayah: {len(master)} baris")

    gagal = 0
    for nama in SUMBER_WILAYAH + SUMBER_PROVINSI:
        berkas = DATA_INTERIM / f"{nama}.csv"
        if not berkas.exists():
            print(f"[lewati] {nama}: {berkas.name} belum ada")
            continue
        try:
            if nama in SUMBER_PROVINSI:
                df = bersihkan_provinsi(nama)
            else:
                df = bersihkan_satu(nama, master)
        except ValueError as e:
            print(f"[GAGAL]  {nama}: {e}")
            gagal += 1
            continue
        keluaran = DATA_INTERIM / f"{nama}_bersih.csv"
        df.to_csv(keluaran, index=False)
        print(f"[selesai] {nama}: {len(df)} baris -> {keluaran.name}")

    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
