"""Tahap 3 — Penggabungan: data/interim/*_bersih.csv -> data/processed/panel_umk_tpt.csv

Join SELALU memakai (kode_wilayah, tahun). Tidak pernah nama daerah.

PERHATIAN SOAL LUBANG TAHUN
---------------------------
Panel ini tidak dijamin punya tahun yang berurutan tanpa putus (TPT 2016 tidak
tersedia di BPS). pandas .diff() dan .pct_change() membandingkan baris dengan
baris SEBELUMNYA DALAM URUTAN, bukan dengan tahun sebelumnya yang sebenarnya.
Pada panel berlubang, keduanya menghasilkan perubahan dua tahun yang tercatat
sebagai perubahan satu tahun — tanpa error, tanpa peringatan.

Semua variabel turunan di bawah karena itu dihitung lewat fungsi yang sadar
lubang tahun. Jangan menggantinya dengan .diff()/.pct_change() polos.
"""
import sys

import pandas as pd

from konfigurasi import (
    DATA_INTERIM, DATA_PROCESSED, PANEL_FINAL, KOLOM_KUNCI,
    TAHUN_AWAL, TAHUN_AKHIR, TAHUN_DIHARAPKAN, JUMLAH_WILAYAH, KODE_PROVINSI,
)
from bersihkan import muat_master_wilayah


def _jarak_tahun(df: pd.DataFrame, k: int) -> pd.Series:
    """True kalau baris ini berjarak TEPAT k tahun dari baris ke-k sebelumnya."""
    sebelum = df.groupby("kode_wilayah", sort=False)["tahun"].shift(k)
    return (df["tahun"] - sebelum).eq(k)


def selisih(df: pd.DataFrame, kolom: str, k: int = 1) -> pd.Series:
    """Selisih absolut terhadap k tahun lalu, kosong kalau tahunnya bolong."""
    beda = df.groupby("kode_wilayah", sort=False)[kolom].diff(k)
    return beda.where(_jarak_tahun(df, k))


def pertumbuhan(df: pd.DataFrame, kolom: str, k: int = 1) -> pd.Series:
    """Pertumbuhan persen terhadap k tahun lalu, kosong kalau tahunnya bolong."""
    rasio = df.groupby("kode_wilayah", sort=False)[kolom].pct_change(k) * 100
    return rasio.where(_jarak_tahun(df, k))


def geser(df: pd.DataFrame, kolom: str, k: int) -> pd.Series:
    """Nilai k tahun lalu, kosong kalau tahunnya bolong."""
    nilai = df.groupby("kode_wilayah", sort=False)[kolom].shift(k)
    return nilai.where(_jarak_tahun(df, k))


def hitung_umk_riil(df: pd.DataFrame) -> pd.DataFrame:
    """UMK riil = (UMK nominal / IHK provinsi) * 100.

    Deflator yang dipakai IHK provinsi, bukan per daerah — lihat
    docs/keterbatasan.md butir 2.
    """
    df = df.copy()
    df["umk_riil"] = (df["umk_nominal"] / df["ihk"]) * 100
    return df


def tambah_variabel_turunan(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(KOLOM_KUNCI).reset_index(drop=True)

    df["pertumbuhan_umk_riil"] = pertumbuhan(df, "umk_riil")
    df["delta_tpt"] = selisih(df, "tpt")       # satuan: POIN PERSEN
    df["delta_tpak"] = selisih(df, "tpak")     # satuan: POIN PERSEN
    df["rasio_umk_pdrb"] = (df["umk_riil"] * 12) / df["pdrb_per_kapita"]

    # Lag 1 dan 2 dihitung dua-duanya dan DILAPORKAN dua-duanya.
    # Melaporkan hanya lag yang hasilnya paling bagus adalah p-hacking.
    for k in (1, 2):
        df[f"pertumbuhan_umk_riil_lag{k}"] = geser(df, "pertumbuhan_umk_riil", k)

    return df


def validasi(df: pd.DataFrame) -> None:
    """Uji wajib. Kalau gagal, pipeline berhenti — jangan dilewati."""
    assert df.duplicated(KOLOM_KUNCI).sum() == 0, "Ada duplikat (kode_wilayah, tahun)"
    assert df["kode_wilayah"].nunique() == JUMLAH_WILAYAH, \
        f"Harus {JUMLAH_WILAYAH} wilayah, ada {df['kode_wilayah'].nunique()}"
    assert df.groupby("tahun").size().eq(JUMLAH_WILAYAH).all(), \
        "Ada tahun yang tidak lengkap 35 wilayah"
    assert sorted(df["tahun"].unique()) == TAHUN_DIHARAPKAN, \
        f"Tahun tidak sesuai. Ada: {sorted(df['tahun'].unique())}"
    assert df["kode_wilayah"].str.len().eq(4).all(), "Kode wilayah bukan 4 digit"
    assert (df["kode_wilayah"] != KODE_PROVINSI).all(), "Baris provinsi ikut terbawa"
    assert df["nama_wilayah"].notna().all(), "Ada baris tanpa nama_wilayah dari master"
    tabrakan = [k for k in df.columns
                if k.startswith("nama_wilayah") and k != "nama_wilayah"]
    assert not tabrakan, f"Kolom nama_wilayah bertabrakan saat merge: {tabrakan}"
    # .dropna() membuang kosong SEBELUM diperiksa, dan .all() pada deret kosong
    # bernilai benar — jadi kolom yang 100% kosong lolos pemeriksaan rentang.
    for k in ("tpt", "tpak", "umk_nominal", "ihk", "umk_riil"):
        assert df[k].notna().all(), f"{k} kosong di {df[k].isna().sum()} baris"
    assert df["tpt"].dropna().between(0, 25).all(), "TPT di luar rentang masuk akal"
    assert df["umk_nominal"].dropna().between(1_000_000, 10_000_000).all(), \
        "UMK di luar rentang masuk akal"

    # Tahun pertama tidak punya tahun sebelumnya, jadi selisihnya memang kosong.
    kosong_wajar = JUMLAH_WILAYAH
    kosong_nyata = df["delta_tpt"].isna().sum()
    assert kosong_nyata == kosong_wajar, (
        f"delta_tpt kosong di {kosong_nyata} baris, diharapkan {kosong_wajar} "
        "(hanya tahun pertama). Jumlah berlebih menandakan ada lubang tahun."
    )
    print("Validasi lolos.")


def hanya_nilai(df: pd.DataFrame, nama_sumber: str) -> pd.DataFrame:
    """Sisakan (kode_wilayah, tahun, nilai) saja dari satu sumber.

    nama_wilayah SELALU diambil dari master, tidak pernah dari sumber. Kalau
    sumber kedua dan seterusnya ikut membawa nama_wilayah, merge menabrakkan
    kolom bernama sama dan pandas diam-diam mengubahnya jadi nama_wilayah_x
    dan nama_wilayah_y — tanpa error. Setelah itu panel["nama_wilayah"]
    melempar KeyError di tempat yang jauh dari penyebabnya.
    """
    nilai = [k for k in df.columns if k not in {"kode_wilayah", "tahun", "nama_wilayah"}]
    if not nilai:
        raise ValueError(f"{nama_sumber}: tidak ada kolom nilai selain kunci")
    return df[KOLOM_KUNCI + nilai]


def main() -> int:
    master = muat_master_wilayah()

    try:
        tpt = pd.read_csv(DATA_INTERIM / "tpt_bersih.csv", dtype={"kode_wilayah": str})
        tpak = pd.read_csv(DATA_INTERIM / "tpak_bersih.csv", dtype={"kode_wilayah": str})
        umk = pd.read_csv(DATA_INTERIM / "umk_bersih.csv", dtype={"kode_wilayah": str})
        ihk = pd.read_csv(DATA_INTERIM / "ihk_bersih.csv")
        pdrb = pd.read_csv(DATA_INTERIM / "pdrb_bersih.csv", dtype={"kode_wilayah": str})
    except FileNotFoundError as e:
        print(f"Belum bisa digabung — file interim belum lengkap: {e}")
        return 1

    panel = (
        hanya_nilai(tpt, "tpt")
        .merge(master[["kode_wilayah", "nama_wilayah"]], on="kode_wilayah",
               how="left", validate="many_to_one")
        .merge(hanya_nilai(tpak, "tpak"), on=KOLOM_KUNCI, how="left", validate="one_to_one")
        .merge(hanya_nilai(umk, "umk"), on=KOLOM_KUNCI, how="left", validate="one_to_one")
        .merge(ihk, on="tahun", how="left")          # IHK provinsi: satu nilai per tahun
        .merge(hanya_nilai(pdrb, "pdrb"), on=KOLOM_KUNCI, how="left", validate="one_to_one")
    )

    # Batasi ke periode analisis. 2015 sengaja dibuang: lihat konfigurasi.py
    panel = panel[panel["tahun"].between(TAHUN_AWAL, TAHUN_AKHIR)].copy()

    panel = hitung_umk_riil(panel)
    panel = tambah_variabel_turunan(panel)
    validasi(panel)

    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    panel.to_csv(PANEL_FINAL, index=False)
    print(f"Panel final: {len(panel)} baris, {TAHUN_AWAL}-{TAHUN_AKHIR} -> {PANEL_FINAL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
