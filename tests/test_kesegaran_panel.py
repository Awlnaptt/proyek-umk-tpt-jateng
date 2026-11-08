"""Uji kesegaran: panel yang di-commit harus masih mewakili data mentahnya.

`tests/test_panel.py` sudah menguji apakah panel itu SAH — 35 wilayah, tahun
lengkap, tidak ada duplikat, UMK riil terhitung benar. Semua uji itu tetap
lolos pada panel yang BASI, karena panel basi tetap sah bentuknya; yang salah
hanya isinya tidak lagi cocok dengan data mentah di sebelahnya.

Berkas ini menutup celah itu. Tiga arah pemeriksaan:

1. Data mentah tidak berubah sejak panel dibangun (sidik jari SHA-256).
2. Panel itu sendiri tidak diedit tangan setelah dibangun.
3. Nilai di panel benar-benar bisa dilacak kembali ke berkas mentahnya,
   termasuk koreksi UMK Klaten 2024.

Kalau salah satu gagal: JANGAN perbarui manifest supaya hijau. Jalankan ulang
`python src/gabung.py` lalu `python src/manifest.py`, dan periksa dulu apakah
perubahannya memang kamu kehendaki.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

AKAR_UJI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR_UJI / "src"))

from konfigurasi import AKAR, DATA_RAW, PANEL_FINAL, JUMLAH_WILAYAH  # noqa: E402
from manifest import MANIFEST, sidik, berkas_mentah  # noqa: E402
from ekstrak import baca_csv_bps  # noqa: E402

PESAN = ("Jalankan ulang: python src/gabung.py && python src/manifest.py — "
         "JANGAN perbarui manifest saja.")


@pytest.fixture(scope="module")
def m():
    if not MANIFEST.exists():
        pytest.skip(f"{MANIFEST.name} belum ada; jalankan python src/manifest.py")
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def panel():
    if not PANEL_FINAL.exists():
        pytest.skip("panel final belum ada; jalankan python src/gabung.py")
    return pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})


def test_panel_ikut_di_commit():
    """Dashboard di Streamlit Cloud membaca panel ini dari repo; tidak ada
    yang menjalankan pipeline di sana. Kalau panel hilang dari repo,
    aplikasinya mati di FileNotFoundError saat dibuka, bukan saat di-deploy —
    jadi kegagalannya baru terlihat oleh pengunjung."""
    assert PANEL_FINAL.exists(), (
        f"{PANEL_FINAL.name} tidak ada. File ini HARUS ikut di-commit; "
        "lihat pengecualian di .gitignore."
    )


def test_tidak_ada_berkas_mentah_yang_luput_dari_manifest(m):
    """Berkas mentah baru yang belum masuk manifest berarti panel dibangun
    sebelum berkas itu ada — jadi panelnya tidak memuatnya."""
    sekarang = set(berkas_mentah())
    tercatat = set(m["mentah"])
    baru = sorted(sekarang - tercatat)
    hilang = sorted(tercatat - sekarang)
    assert not baru, f"Berkas mentah baru, belum masuk panel: {baru}. {PESAN}"
    assert not hilang, f"Berkas mentah hilang dari data/raw/: {hilang}. {PESAN}"


def test_data_mentah_tidak_berubah_sejak_panel_dibangun(m):
    """Inti uji ini. Data mentah berubah tetapi panel tidak dibangun ulang
    adalah kegagalan paling senyap di repo ini: semua uji lain tetap lolos."""
    berubah = [
        j for j, s in m["mentah"].items()
        if (AKAR / j).exists() and sidik(AKAR / j) != s
    ]
    assert not berubah, (
        f"{len(berubah)} berkas mentah berubah setelah panel dibangun: "
        f"{berubah}. Panel di repo sudah basi. {PESAN}"
    )


def test_panel_tidak_diedit_tangan_setelah_dibangun(m):
    """Panel adalah keluaran pipeline, bukan berkas sumber. Mengeditnya
    langsung memutus jejak ke data mentah tanpa meninggalkan bekas."""
    assert sidik(PANEL_FINAL) == m["panel"]["sha256"], (
        f"Isi {PANEL_FINAL.name} tidak cocok dengan sidik jari di manifest. "
        f"{PESAN}"
    )


def test_bentuk_panel_sesuai_manifest(m, panel):
    assert len(panel) == m["panel"]["baris"], PESAN
    assert list(panel.columns) == m["panel"]["kolom"], PESAN


@pytest.mark.parametrize("tahun", [2017, 2020, 2023, 2025])
def test_umk_di_panel_bisa_dilacak_ke_berkas_mentah(panel, tahun):
    """Lacak balik dari panel ke CSV mentah BPS, tahun per tahun.

    Ini yang membedakan uji kesegaran dari uji sidik jari: sidik jari tahu
    sesuatu berubah, uji ini tahu nilainya masih BENAR. Klaten dikecualikan
    karena nilainya memang sengaja berbeda dari BPS — lihat uji berikutnya.
    """
    mentah = baca_csv_bps(DATA_RAW / "umk" / f"umk_jateng_{tahun}.csv", "umk_nominal")
    gabung = (
        panel[panel["tahun"] == tahun][["kode_wilayah", "umk_nominal"]]
        .merge(mentah[["kode_wilayah", "umk_nominal"]], on="kode_wilayah",
               suffixes=("_panel", "_mentah"), validate="one_to_one")
    )
    assert len(gabung) == JUMLAH_WILAYAH, (
        f"{tahun}: hanya {len(gabung)} wilayah cocok, harus {JUMLAH_WILAYAH}"
    )
    beda = gabung[
        (gabung["umk_nominal_panel"] != gabung["umk_nominal_mentah"])
        & (gabung["kode_wilayah"] != "3310")        # Klaten, dikoreksi
    ]
    assert beda.empty, f"{tahun}: nilai panel != mentah:\n{beda}. {PESAN}"


def test_koreksi_klaten_masih_terpasang(panel):
    """Koreksi UMK Klaten 2024 hanya hidup di data/raw/umk_koreksi/. Kalau
    berkas itu hilang saat clone, _terapkan_koreksi() membaca folder kosong
    dan MELANJUTKAN tanpa error — panelnya memakai nilai BPS yang salah dan
    angkanya beda dari docs/temuan.md tanpa tanda apa pun."""
    nilai = panel.loc[
        (panel["kode_wilayah"] == "3310") & (panel["tahun"] == 2024),
        "umk_nominal",
    ]
    assert len(nilai) == 1, "Baris Klaten 2024 tidak ada di panel"
    assert int(nilai.iloc[0]) == 2_244_012, (
        f"UMK Klaten 2024 = {int(nilai.iloc[0])}, seharusnya 2.244.012 "
        "(nilai SK Gubernur). Nilai 2.224.012 berarti koreksi tidak terpasang "
        "— periksa data/raw/umk_koreksi/koreksi_umk.csv ada di repo."
    )


def test_hasil_outlier_cocok_dengan_kode_yang_menghasilkannya(panel):
    """Dashboard dan docs/temuan.md membaca hasil_outlier.csv, bukan menghitung
    ulang. Manifest menjaga panel, tetapi TIDAK menjaga berkas ini: mengubah
    AMBANG_RESIDU_SD di analisis.py membuat kode dan CSV berbeda sementara
    seluruh uji lain tetap lolos, dan dashboard menampilkan hasil lama."""
    import analisis, sajikan
    csv = sajikan.muat_hasil_outlier()
    if csv is None:
        pytest.skip("hasil_outlier.csv belum ada — jalankan notebook 02")
    kode = analisis.jalankan(panel)
    k = kode.sort_values("kode_wilayah").reset_index(drop=True)
    c = csv.sort_values("kode_wilayah").reset_index(drop=True)
    assert list(k["kode_wilayah"]) == list(c["kode_wilayah"]), PESAN
    assert k["menyimpang"].tolist() == c["menyimpang"].tolist(), (
        f"Daerah menyimpang beda: kode={int(k['menyimpang'].sum())}, "
        f"csv={int(c['menyimpang'].sum())}. Jalankan ulang notebook 02."
    )
    for kol in ("pertumbuhan_umk_riil", "delta_tpt", "delta_tpak", "residu_sd"):
        assert (k[kol] - c[kol]).abs().max() < 1e-9, (
            f"Kolom {kol} beda antara analisis.py dan hasil_outlier.csv. "
            "Jalankan ulang notebook 02."
        )
