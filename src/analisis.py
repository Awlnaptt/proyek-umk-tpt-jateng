"""Deteksi daerah yang menyimpang dari pola provinsi.

Aturan di modul ini TIDAK ditentukan di sini — semuanya datang dari
docs/definisi_outlier.md, yang ditulis dan di-commit SEBELUM satu pun hasil
dijalankan. Modul ini hanya menjalankannya. Kalau ambang di sini berbeda dari
yang ada di dokumen itu, dokumennya yang benar dan kode ini yang salah.

Logikanya ditaruh di src/, bukan di dalam notebook, karena notebook tidak bisa
diuji otomatis. Lihat tests/test_analisis.py.
"""
import numpy as np
import pandas as pd

from konfigurasi import TAHUN_AWAL, TAHUN_AKHIR, JUMLAH_WILAYAH

# --------------------------------------------------------------------------
# Ambang — semuanya dari docs/definisi_outlier.md
# --------------------------------------------------------------------------

# Bagian 2: perubahan TPT di bawah ini tidak dapat dibedakan dari galat sampel
# Sakernas, jadi tidak dibahas sebagai temuan berapa pun peringkatnya.
AMBANG_KEBISINGAN_PP = 0.5

# Bagian 3: ambang residu, dalam satuan simpangan baku residu.
AMBANG_RESIDU_SD = 1.0


def perubahan_kumulatif(panel: pd.DataFrame,
                        tahun_awal: int = TAHUN_AWAL,
                        tahun_akhir: int = TAHUN_AKHIR) -> pd.DataFrame:
    """Bandingkan tahun awal dengan tahun akhir, satu baris per daerah.

    Dipakai, bukan rata-rata seluruh periode, karena 2020-2021 terdistorsi
    pandemi dan akan menarik rata-rata tanpa alasan substantif. Perbandingan
    2017 vs 2025 tidak menyentuh tahun antara.

    Keluaran per daerah:
        pertumbuhan_umk_riil  persen, kumulatif
        delta_tpt             poin persen
        delta_tpak            poin persen   <- WAJIB dibaca berdampingan
        di_zona_kebisingan    bool

    delta_tpak ada di keluaran karena docs/definisi_outlier.md bagian 1
    mewajibkannya: TPT yang turun bersamaan dengan TPAK yang turun bukan
    perbaikan, melainkan orang berhenti mencari kerja.
    """
    perlu = {"kode_wilayah", "nama_wilayah", "tahun", "tpt", "tpak", "umk_riil"}
    kurang = perlu - set(panel.columns)
    if kurang:
        raise ValueError(f"panel kurang kolom: {sorted(kurang)}")

    a = panel[panel["tahun"] == tahun_awal].set_index("kode_wilayah")
    b = panel[panel["tahun"] == tahun_akhir].set_index("kode_wilayah")
    if a.empty or b.empty:
        raise ValueError(f"panel tidak punya tahun {tahun_awal} atau {tahun_akhir}")
    if set(a.index) != set(b.index):
        raise ValueError("daerah di tahun awal dan akhir tidak sama")
    b = b.loc[a.index]

    d = pd.DataFrame({
        "nama_wilayah": b["nama_wilayah"],
        "umk_riil_awal": a["umk_riil"],
        "umk_riil_akhir": b["umk_riil"],
        "pertumbuhan_umk_riil": (b["umk_riil"] / a["umk_riil"] - 1) * 100,
        "tpt_awal": a["tpt"],
        "tpt_akhir": b["tpt"],
        "delta_tpt": b["tpt"] - a["tpt"],
        "tpak_awal": a["tpak"],
        "tpak_akhir": b["tpak"],
        "delta_tpak": b["tpak"] - a["tpak"],
    })
    d["di_zona_kebisingan"] = d["delta_tpt"].abs() < AMBANG_KEBISINGAN_PP
    return d.reset_index()


def pola_provinsi(d: pd.DataFrame) -> dict:
    """Kemiringan deskriptif lintas daerah, lewat kuadrat terkecil biasa.

    PERINGATAN YANG TIDAK BOLEH DIHAPUS. Kemiringan `b` di sini BUKAN efek
    kausal UMK terhadap TPT, dan tidak boleh dilaporkan sebagai "pengaruh".
    UMK ditetapkan dengan mempertimbangkan kondisi ekonomi daerah, sehingga
    UMK dan TPT sama-sama dipengaruhi faktor yang sama (keterbatasan.md 1).

    Yang dipakai dari regresi ini hanya RESIDUNYA, sebagai alat menemukan
    daerah yang posisinya tidak biasa relatif terhadap daerah lain.

    Nilai p dan selang keyakinan sengaja TIDAK dihitung: dengan 35 observasi
    dan outcome bergalat sampel yang besarnya tidak diterbitkan BPS, angka itu
    akan menyesatkan presisinya (definisi_outlier.md bagian 5).
    """
    x = d["pertumbuhan_umk_riil"].to_numpy(float)
    y = d["delta_tpt"].to_numpy(float)
    if len(x) < 3:
        raise ValueError("terlalu sedikit daerah untuk menghitung pola")

    b, a = np.polyfit(x, y, 1)
    perkiraan = a + b * x
    residu = y - perkiraan
    # ddof=2: dua parameter (a dan b) sudah diestimasi dari data yang sama.
    sd = float(np.std(residu, ddof=2))
    return {"intersep": float(a), "kemiringan": float(b),
            "sd_residu": sd, "perkiraan": perkiraan, "residu": residu,
            # Dihitung bersyarat: corrcoef pada data varians nol membagi dengan
            # nol, memunculkan RuntimeWarning dan mengembalikan NaN diam-diam.
            "korelasi": float(np.corrcoef(x, y)[0, 1])
            if x.std() > 0 and y.std() > 0 else float("nan")}


def deteksi_menyimpang(d: pd.DataFrame) -> pd.DataFrame:
    """Terapkan definisi utama: residu besar DAN di luar zona kebisingan.

    Dua syarat, keduanya wajib (definisi_outlier.md bagian 3):
      1. |residu| > AMBANG_RESIDU_SD x simpangan baku residu
      2. |delta_tpt| >= AMBANG_KEBISINGAN_PP

    Syarat kedua mencegah daerah yang perubahan TPT-nya sebenarnya nol
    dilaporkan menyimpang hanya karena sebaran residunya sempit.
    """
    pola = pola_provinsi(d)
    h = d.copy()
    h["tpt_perkiraan_dari_pola"] = pola["perkiraan"]
    h["residu"] = pola["residu"]
    h["residu_sd"] = h["residu"] / pola["sd_residu"] if pola["sd_residu"] > 0 else 0.0

    syarat_residu = h["residu"].abs() > AMBANG_RESIDU_SD * pola["sd_residu"]
    syarat_sinyal = h["delta_tpt"].abs() >= AMBANG_KEBISINGAN_PP
    h["menyimpang"] = syarat_residu & syarat_sinyal
    h["lolos_syarat_residu"] = syarat_residu

    # Arah penyimpangan. Residu positif = TPT lebih tinggi daripada yang
    # diperkirakan pola provinsi, yaitu penyerapan kerja lebih buruk.
    h["arah"] = np.where(h["residu"] > 0,
                         "TPT lebih tinggi dari pola",
                         "TPT lebih rendah dari pola")
    h.loc[~h["menyimpang"], "arah"] = ""
    return h


def tandai_tpak_turun(h: pd.DataFrame) -> pd.DataFrame:
    """Tandai daerah yang TPT turun BERSAMAAN dengan TPAK turun.

    docs/definisi_outlier.md bagian 6 aturan 2: daerah seperti ini harus diberi
    catatan eksplisit bahwa penurunan TPT-nya BUKAN perbaikan — orang keluar
    dari angkatan kerja, bukan mendapat pekerjaan.
    """
    h = h.copy()
    h["tpt_turun_tapi_tpak_turun"] = (h["delta_tpt"] < 0) & (h["delta_tpak"] < 0)
    return h


def klasifikasi_kuadran(d: pd.DataFrame) -> pd.DataFrame:
    """Definisi pendamping: empat kuadran, dipotong pada MEDIAN.

    Median, bukan rata-rata, karena median tahan terhadap pencilan
    (definisi_outlier.md bagian 4). Tanpa asumsi linearitas apa pun.

    Label kuadran menggambarkan POSISI, bukan mekanisme. "Upah naik tinggi,
    pengangguran turun" tidak berarti upah menyebabkan pengangguran turun.
    """
    h = d.copy()
    med_umk = h["pertumbuhan_umk_riil"].median()
    h["umk_di_atas_median"] = h["pertumbuhan_umk_riil"] > med_umk
    h["tpt_naik"] = h["delta_tpt"] > 0

    def label(r):
        if r["di_zona_kebisingan"]:
            return "di zona kebisingan"
        tinggi = "upah naik tinggi" if r["umk_di_atas_median"] else "upah naik rendah"
        peng = "pengangguran naik" if r["tpt_naik"] else "pengangguran turun"
        return f"{tinggi}, {peng}"

    def nomor(r):
        if r["di_zona_kebisingan"]:
            return 0
        if r["umk_di_atas_median"] and not r["tpt_naik"]:
            return 1
        if not r["umk_di_atas_median"] and not r["tpt_naik"]:
            return 2
        if r["umk_di_atas_median"] and r["tpt_naik"]:
            return 3
        return 4

    h["kuadran"] = h.apply(nomor, axis=1)
    h["label_kuadran"] = h.apply(label, axis=1)
    h.attrs["median_umk"] = float(med_umk)
    return h


def jalankan(panel: pd.DataFrame) -> pd.DataFrame:
    """Pipeline lengkap: perubahan kumulatif -> residu -> kuadran -> penanda."""
    d = perubahan_kumulatif(panel)
    d = deteksi_menyimpang(d)
    d = klasifikasi_kuadran(d)
    d = tandai_tpak_turun(d)
    return d.sort_values("residu_sd", ascending=False).reset_index(drop=True)


def ringkasan(h: pd.DataFrame) -> str:
    """Ringkasan teks yang menaati aturan pelaporan definisi_outlier.md bagian 6."""
    n_bising = int(h["di_zona_kebisingan"].sum())
    n_simpang = int(h["menyimpang"].sum())
    n_residu = int(h["lolos_syarat_residu"].sum())
    n_tpak = int(h["tpt_turun_tapi_tpak_turun"].sum())
    b = [
        f"Daerah dianalisis          : {len(h)}",
        f"Di zona kebisingan (<0,5pp): {n_bising}",
        f"Lolos syarat residu saja   : {n_residu}",
        f"MENYIMPANG (kedua syarat)  : {n_simpang}",
        f"TPT turun tapi TPAK turun  : {n_tpak}  <- penurunan TPT BUKAN perbaikan",
    ]
    if n_simpang == 0:
        b.append("")
        b.append("TIDAK ADA daerah yang memenuhi kedua syarat. Itu temuan, bukan")
        b.append("alasan melonggarkan ambang (definisi_outlier.md bagian 6 aturan 4).")
    return "\n".join(b)
