"""Tahap 1 — Ekstraksi: data/raw/ -> data/interim/

Satu fungsi per sumber. Tiap fungsi membaca file mentah apa adanya dan
mengeluarkan CSV berformat long (kode_wilayah, nama_wilayah, tahun, <nilai>).

NAMA KOLOM NILAI HARUS SESUAI docs/kamus_data.md
-----------------------------------------------
    tpt   -> tpt            umk   -> umk_nominal
    tpak  -> tpak           pdrb  -> pdrb_per_kapita
    ihk   -> ihk

src/gabung.py memanggil kolom-kolom itu dengan nama persis seperti di atas.
Kalau sebuah fungsi ekstrak menamai kolomnya mengikuti nama sumbernya
(mis. "umk" bukan "umk_nominal"), pipeline gagal di tahap penggabungan
dengan KeyError yang penyebabnya ada di sini. Nama kunci tahapan di main()
juga harus cocok dengan SUMBER_WILAYAH/SUMBER_PROVINSI di src/bersihkan.py.

data/raw/ TIDAK PERNAH diubah oleh skrip ini.

Baris agregat 3300 (provinsi) sengaja TETAP disertakan di tahap ini agar file
interim jujur merekam isi sumber. Pembuangannya tugas src/bersihkan.py.
"""
import csv
import re
import sys
from pathlib import Path

import pandas as pd

from konfigurasi import DATA_RAW, DATA_INTERIM, JUMLAH_WILAYAH
from utilitas import ke_angka

# Baris data BPS: "3301 Kabupaten Cilacap" di sel pertama, nilai di sel kedua
POLA_BARIS = re.compile(r"^(\d{4})\s+(.+)$")


def _tahun_dari_header(baris: list[str]) -> int | None:
    """Tahun ada di salah satu baris header, sebagai satu-satunya isi sel."""
    for b in baris[:6]:
        for sel in b.split(","):
            sel = sel.strip().strip('"')
            if re.fullmatch(r"(19|20)\d{2}", sel):
                return int(sel)
    return None


def baca_csv_bps(path: Path, nama_kolom_nilai: str) -> pd.DataFrame:
    """Baca satu CSV unduhan BPS (tabel per kabupaten/kota, satu tahun).

    Format sumber, diverifikasi pada unduhan TPT 2025:
        baris 1 : "Jawa Tengah dan Kabupaten/Kota,"
        baris 2 : ",<judul tabel>"
        baris 3 : ",<tahun>"
        baris 4+: "<kode 4 digit> <nama wilayah>,<nilai>"

    Kode wilayah sudah tersedia di sumber, jadi tidak ada pencocokan
    berbasis nama di mana pun dalam pipeline ini.
    """
    teks = path.read_text(encoding="utf-8-sig")
    baris = teks.splitlines()

    tahun = _tahun_dari_header(baris)
    if tahun is None:
        raise ValueError(f"{path.name}: tahun tidak ditemukan di baris header")

    catatan = []
    for sel in csv.reader(baris):
        if not sel or not sel[0].strip():
            continue
        m = POLA_BARIS.match(sel[0].strip())
        if not m:
            continue  # baris judul
        catatan.append(
            {
                "kode_wilayah": m.group(1),
                "nama_wilayah": m.group(2).strip(),
                "tahun": tahun,
                nama_kolom_nilai: ke_angka(sel[1]) if len(sel) > 1 else None,
            }
        )

    df = pd.DataFrame(catatan)
    if df.empty:
        raise ValueError(f"{path.name}: tidak ada baris data yang terurai")

    wilayah = df[df["kode_wilayah"] != "3300"]
    if len(wilayah) != JUMLAH_WILAYAH:
        raise ValueError(
            f"{path.name}: diharapkan {JUMLAH_WILAYAH} kabupaten/kota, "
            f"terbaca {len(wilayah)}"
        )
    if wilayah["kode_wilayah"].duplicated().any():
        raise ValueError(f"{path.name}: ada kode wilayah duplikat")

    return df


def _gabung_folder(folder: Path, nama_kolom_nilai: str) -> pd.DataFrame:
    """Baca semua CSV di satu folder raw dan tumpuk jadi panel long."""
    berkas = sorted(folder.glob("*.csv"))
    if not berkas:
        raise FileNotFoundError(f"Tidak ada file CSV di {folder}")

    bagian = []
    for b in berkas:
        df = baca_csv_bps(b, nama_kolom_nilai)
        print(f"  {b.name}: {len(df)} baris, tahun {df['tahun'].iloc[0]}")
        bagian.append(df)

    gabungan = pd.concat(bagian, ignore_index=True)

    duplikat = gabungan.duplicated(["kode_wilayah", "tahun"])
    if duplikat.any():
        contoh = gabungan.loc[duplikat, ["kode_wilayah", "tahun"]].head()
        raise ValueError(f"Ada (kode_wilayah, tahun) duplikat:\n{contoh}")

    return gabungan.sort_values(["kode_wilayah", "tahun"]).reset_index(drop=True)


def ekstrak_tpt() -> pd.DataFrame:
    """Semua file TPT di data/raw/tpt/ -> satu panel long."""
    return _gabung_folder(DATA_RAW / "tpt", "tpt")


def ekstrak_tpak() -> pd.DataFrame:
    """Semua file TPAK di data/raw/tpak/ -> satu panel long."""
    return _gabung_folder(DATA_RAW / "tpak", "tpak")


def ekstrak_umk_dari_sk() -> pd.DataFrame:
    """Ekstrak tabel UMK dari PDF SK Gubernur di data/raw/umk/.

    Kolom keluaran: kode_wilayah, nama_wilayah, tahun, **umk_nominal**.

    PERINGATAN: nama file memakai TAHUN BERLAKU, bukan tahun terbit SK.
    SK terbit November tahun sebelumnya. Salah di sini menggeser seluruh
    seri UMK satu tahun, tanpa error apa pun.
    """
    raise NotImplementedError("Isi setelah PDF SK Gubernur terkumpul")


def ekstrak_ihk() -> pd.DataFrame:
    """IHK provinsi tahunan.

    Kolom keluaran: tahun, **ihk**. Tanpa kode_wilayah — ini tabel provinsi,
    satu nilai per tahun, dan src/bersihkan.py memperlakukannya terpisah.

    WAJIB: catat tahun dasar indeks. Kalau periode melewati pergantian tahun
    dasar, seri harus disambung (splicing) dulu, bukan ditempel begitu saja.
    """
    raise NotImplementedError("Isi setelah file IHK terkumpul")


def ekstrak_pdrb() -> pd.DataFrame:
    """PDRB atas dasar harga KONSTAN (ADHK) + jumlah penduduk.

    Kolom keluaran: kode_wilayah, nama_wilayah, tahun, **pdrb_per_kapita**.

    Jangan tertukar dengan ADHB (harga berlaku) — ADHB mengandung inflasi.
    """
    raise NotImplementedError("Isi setelah file PDRB terkumpul")


def main() -> int:
    DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    tahapan = {
        "tpt": ekstrak_tpt,
        "tpak": ekstrak_tpak,
        "umk": ekstrak_umk_dari_sk,
        "ihk": ekstrak_ihk,
        "pdrb": ekstrak_pdrb,
    }
    gagal = 0
    for nama, fungsi in tahapan.items():
        print(f"[{nama}]")
        try:
            df = fungsi()
        except NotImplementedError as e:
            print(f"  lewati — {e}")
            continue
        except FileNotFoundError as e:
            print(f"  lewati — {e}")
            continue
        except ValueError as e:
            print(f"  GAGAL — {e}")
            gagal += 1
            continue
        keluaran = DATA_INTERIM / f"{nama}.csv"
        df.to_csv(keluaran, index=False)
        tahun = sorted(df["tahun"].unique())
        print(f"  selesai: {len(df)} baris, tahun {tahun[0]}–{tahun[-1]} -> {keluaran.name}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
