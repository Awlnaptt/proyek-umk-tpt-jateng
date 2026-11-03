"""Tahap 1 — Ekstraksi: data/raw/ -> data/interim/

Satu fungsi per sumber. Tiap fungsi membaca file mentah apa adanya dan
mengeluarkan CSV rapi berformat long (kode_wilayah, tahun, nilai).

data/raw/ TIDAK PERNAH diubah oleh skrip ini.

Status: KERANGKA. Isi setelah file mentah terkumpul — parameter skiprows dan
nama kolom harus diverifikasi per file, bukan diasumsikan sama untuk semua tahun.
"""
import sys
import pandas as pd

from konfigurasi import DATA_RAW, DATA_INTERIM
from utilitas import ke_angka, buang_baris_agregat, pastikan_kode_string


def ekstrak_tpt_tpak() -> pd.DataFrame:
    """Baca tabel TPT & TPAK per kabupaten/kota dari data/raw/tpt dan data/raw/tpak.

    PERIKSA SAAT MENGISI:
      - skiprows per file (header BPS berlapis, judul di baris 1-3)
      - periode Sakernas (Februari vs Agustus) — catat di kolom periode_sakernas
        dan jangan mencampur antar tahun
    """
    raise NotImplementedError("Isi setelah file TPT/TPAK terkumpul")


def ekstrak_umk_dari_sk() -> pd.DataFrame:
    """Ekstrak tabel UMK dari PDF SK Gubernur di data/raw/umk/.

    PERINGATAN: nama file memakai TAHUN BERLAKU, bukan tahun terbit SK.
    SK terbit November tahun sebelumnya. Salah di sini menggeser seluruh seri satu tahun.

    Disarankan pdfplumber.extract_table(); verifikasi hasilnya ada 35 baris per PDF.
    """
    raise NotImplementedError("Isi setelah 11 PDF SK terkumpul")


def ekstrak_ihk() -> pd.DataFrame:
    """IHK provinsi tahunan.

    WAJIB: catat tahun dasar indeks. Kalau periode melewati pergantian tahun dasar,
    seri harus disambung (splicing) dulu, bukan ditempel begitu saja.
    """
    raise NotImplementedError("Isi setelah file IHK terkumpul")


def ekstrak_pdrb() -> pd.DataFrame:
    """PDRB atas dasar harga KONSTAN (ADHK) + jumlah penduduk.

    Jangan tertukar dengan ADHB (harga berlaku) — ADHB mengandung inflasi.
    """
    raise NotImplementedError("Isi setelah file PDRB terkumpul")


def main() -> int:
    DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    tahapan = {
        "tpt_tpak": ekstrak_tpt_tpak,
        "umk": ekstrak_umk_dari_sk,
        "ihk": ekstrak_ihk,
        "pdrb": ekstrak_pdrb,
    }
    for nama, fungsi in tahapan.items():
        try:
            df = fungsi()
        except NotImplementedError as e:
            print(f"[lewati] {nama}: {e}")
            continue
        keluaran = DATA_INTERIM / f"{nama}.csv"
        df.to_csv(keluaran, index=False)
        print(f"[selesai] {nama}: {len(df)} baris -> {keluaran}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
