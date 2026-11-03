"""Fungsi pembersihan yang dipakai berulang di beberapa tahap."""
import re

import pandas as pd


def ke_angka(nilai):
    """Ubah teks angka menjadi float, menerima format Indonesia maupun internasional.

    Menangani:
      - 'Rp2.082.000,00'  (ribuan titik, desimal koma)  -> 2082000.0
      - '1.234,5'                                        -> 1234.5
      - '7.4'   (desimal titik, seperti CSV unduhan BPS) -> 7.4
      - '4,66'  (desimal koma, seperti tampilan situs)   -> 4.66
      - spasi non-breaking, tanda '-' untuk kosong

    Mengembalikan None (bukan 0) kalau tidak bisa diurai — nol dan tidak-tersedia
    adalah dua hal berbeda.

    CATATAN: jangan sederhanakan jadi replace('.','').replace(',','.').
    Itu mengubah '7.4' menjadi 74 dan merusak data secara diam-diam.
    """
    if nilai is None or (isinstance(nilai, float) and pd.isna(nilai)):
        return None
    if isinstance(nilai, (int, float)):
        return float(nilai)

    teks = str(nilai).replace("\xa0", " ").strip()
    if teks in {"", "-", "–", "...", "n/a", "NA"}:
        return None

    teks = re.sub(r"[Rr][Pp]\.?", "", teks).strip()

    if "," in teks and "." in teks:
        # Keduanya ada: yang muncul terakhir adalah pemisah desimal
        if teks.rfind(",") > teks.rfind("."):
            teks = teks.replace(".", "").replace(",", ".")
        else:
            teks = teks.replace(",", "")
    elif "," in teks:
        # Hanya koma. Dua digit di belakang koma = desimal; selain itu = ribuan
        if re.search(r",\d{1,2}$", teks):
            teks = teks.replace(",", ".")
        else:
            teks = teks.replace(",", "")
    # Hanya titik: biarkan apa adanya — diperlakukan sebagai desimal.
    # Ini asumsi yang benar untuk CSV unduhan BPS. Untuk sumber yang memakai
    # titik sebagai pemisah ribuan tanpa desimal, bersihkan sebelum memanggil ini.

    teks = re.sub(r"[^0-9.\-]", "", teks)
    try:
        return float(teks)
    except ValueError:
        return None


def normalkan_nama_wilayah(nama: str) -> str:
    """Normalisasi untuk PENCOCOKAN saja, bukan untuk join permanen.

    Join permanen selalu memakai kode_wilayah.
    """
    teks = str(nama).strip().lower()
    teks = re.sub(r"\s+", " ", teks)
    teks = teks.replace("kab.", "kabupaten").replace("kot.", "kota")
    return teks


def buang_baris_agregat(df: pd.DataFrame, kolom_nama: str = "nama_wilayah") -> pd.DataFrame:
    """Hapus baris provinsi/total yang ikut terbawa dari tabel BPS.

    Di tabel BPS Jateng baris ini muncul sebagai kode 3300 PROVINSI JAWA TENGAH.
    """
    pola = r"^(jawa tengah|jateng|total|jumlah|provinsi)"
    mask = df[kolom_nama].astype(str).str.strip().str.lower().str.match(pola)
    if "kode_wilayah" in df.columns:
        mask = mask | df["kode_wilayah"].astype(str).eq("3300")
    return df.loc[~mask].copy()


def pastikan_kode_string(df: pd.DataFrame, kolom: str = "kode_wilayah") -> pd.DataFrame:
    """Kode wilayah harus string 4 digit; nol di depan tidak boleh hilang."""
    df = df.copy()
    df[kolom] = df[kolom].astype(str).str.extract(r"(\d+)")[0].str.zfill(4)
    return df
