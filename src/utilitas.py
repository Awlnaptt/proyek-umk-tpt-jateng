"""Fungsi pembersihan yang dipakai berulang di beberapa tahap."""
import re
import pandas as pd


def ke_angka(nilai):
    """Ubah teks angka gaya Indonesia menjadi float.

    Menangani: 'Rp2.082.000,00', '1.234,5', spasi non-breaking, tanda '-' untuk kosong.
    Mengembalikan None (bukan 0) kalau tidak bisa diurai — nol dan tidak-tersedia
    adalah dua hal berbeda.
    """
    if nilai is None or (isinstance(nilai, float) and pd.isna(nilai)):
        return None
    if isinstance(nilai, (int, float)):
        return float(nilai)

    teks = str(nilai).replace("\xa0", " ").strip()
    if teks in {"", "-", "–", "...", "n/a", "NA"}:
        return None

    teks = re.sub(r"[Rr][Pp]\.?", "", teks).strip()
    teks = teks.replace(".", "").replace(",", ".")
    teks = re.sub(r"[^0-9.\-]", "", teks)
    try:
        return float(teks)
    except ValueError:
        return None


def normalkan_nama_wilayah(nama: str) -> str:
    """Normalisasi untuk PENCOCOKAN saja, bukan untuk join permanen.

    Join permanen selalu memakai kode_wilayah. Fungsi ini hanya dipakai sekali,
    saat membangun tabel master kode wilayah.
    """
    teks = str(nama).strip().lower()
    teks = re.sub(r"\s+", " ", teks)
    teks = teks.replace("kab.", "kabupaten").replace("kot.", "kota")
    return teks


def buang_baris_agregat(df: pd.DataFrame, kolom_nama: str = "nama_wilayah") -> pd.DataFrame:
    """Hapus baris provinsi/total yang sering ikut terbawa dari tabel BPS."""
    pola = r"^(jawa tengah|jateng|total|jumlah|provinsi)"
    mask = df[kolom_nama].astype(str).str.strip().str.lower().str.match(pola)
    return df.loc[~mask].copy()


def pastikan_kode_string(df: pd.DataFrame, kolom: str = "kode_wilayah") -> pd.DataFrame:
    """Kode wilayah harus string 4 digit; nol di depan tidak boleh hilang."""
    df = df.copy()
    df[kolom] = df[kolom].astype(str).str.extract(r"(\d+)")[0].str.zfill(4)
    return df
