"""Uji modul deteksi outlier. Jalankan: pytest tests/

Uji di berkas ini memakai panel sintetis dengan jawaban yang sudah diketahui,
jadi selalu aktif tanpa data asli. Yang diuji bukan "apakah angkanya bagus"
tetapi "apakah aturan di docs/definisi_outlier.md dijalankan dengan benar".
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))

from analisis import (  # noqa: E402
    AMBANG_KEBISINGAN_PP, AMBANG_RESIDU_SD,
    perubahan_kumulatif, pola_provinsi, deteksi_menyimpang,
    klasifikasi_kuadran, tandai_tpak_turun, jalankan, ringkasan,
)
from konfigurasi import TAHUN_AWAL, TAHUN_AKHIR, JUMLAH_WILAYAH  # noqa: E402


def panel_buatan(spek):
    """spek: {kode: (umk_awal, umk_akhir, tpt_awal, tpt_akhir, tpak_awal, tpak_akhir)}"""
    baris = []
    for kode, (ua, uk, ta, tk, ka, kk) in spek.items():
        baris.append({"kode_wilayah": kode, "nama_wilayah": f"Daerah {kode}",
                      "tahun": TAHUN_AWAL, "umk_riil": ua, "tpt": ta, "tpak": ka})
        baris.append({"kode_wilayah": kode, "nama_wilayah": f"Daerah {kode}",
                      "tahun": TAHUN_AKHIR, "umk_riil": uk, "tpt": tk, "tpak": kk})
    return pd.DataFrame(baris)


# --------------------------------------------------------------------------
# perubahan_kumulatif
# --------------------------------------------------------------------------

def test_perubahan_kumulatif_hitung_benar():
    p = panel_buatan({"3301": (1_000_000, 1_250_000, 5.0, 4.0, 70.0, 68.0)})
    d = perubahan_kumulatif(p).iloc[0]
    assert np.isclose(d["pertumbuhan_umk_riil"], 25.0)
    assert np.isclose(d["delta_tpt"], -1.0)
    assert np.isclose(d["delta_tpak"], -2.0)


def test_perubahan_kumulatif_tidak_pakai_tahun_antara():
    """Perbandingan 2017 vs 2025 harus mengabaikan tahun di antaranya, supaya
    distorsi pandemi 2020-2021 tidak masuk perhitungan utama."""
    p = panel_buatan({"3301": (1_000_000, 1_200_000, 5.0, 4.0, 70.0, 70.0)})
    ekstrem = pd.DataFrame([{"kode_wilayah": "3301", "nama_wilayah": "Daerah 3301",
                             "tahun": 2020, "umk_riil": 99_000_000,
                             "tpt": 99.0, "tpak": 1.0}])
    d = perubahan_kumulatif(pd.concat([p, ekstrem], ignore_index=True)).iloc[0]
    assert np.isclose(d["pertumbuhan_umk_riil"], 20.0)
    assert np.isclose(d["delta_tpt"], -1.0)


def test_perubahan_kumulatif_menolak_kolom_kurang():
    p = panel_buatan({"3301": (1e6, 1.2e6, 5.0, 4.0, 70.0, 70.0)}).drop(columns="tpak")
    with pytest.raises(ValueError, match="kurang kolom"):
        perubahan_kumulatif(p)


def test_perubahan_kumulatif_menolak_tahun_tidak_ada():
    p = panel_buatan({"3301": (1e6, 1.2e6, 5.0, 4.0, 70.0, 70.0)})
    with pytest.raises(ValueError, match="tidak punya tahun"):
        perubahan_kumulatif(p, tahun_awal=1999, tahun_akhir=2000)


# --------------------------------------------------------------------------
# Ambang kebisingan — aturan yang paling mudah dilanggar
# --------------------------------------------------------------------------

@pytest.mark.parametrize("delta,bising", [
    (0.0, True), (0.3, True), (-0.3, True), (0.49, True),
    (0.5, False), (-0.5, False), (1.2, False), (-2.0, False),
])
def test_zona_kebisingan_pakai_ambang_yang_benar(delta, bising):
    p = panel_buatan({"3301": (1e6, 1.2e6, 5.0, 5.0 + delta, 70.0, 70.0)})
    assert bool(perubahan_kumulatif(p).iloc[0]["di_zona_kebisingan"]) is bising


def test_ambang_kebisingan_sesuai_dokumen():
    """Kalau angka ini berubah, docs/definisi_outlier.md bagian 2 harus diubah
    dulu beserta alasannya di Riwayat Revisi."""
    assert AMBANG_KEBISINGAN_PP == 0.5
    assert AMBANG_RESIDU_SD == 1.0


# --------------------------------------------------------------------------
# pola_provinsi
# --------------------------------------------------------------------------

def test_pola_menemukan_kemiringan_yang_benar():
    """Data dibuat tepat pada garis delta_tpt = -0,1 x pertumbuhan + 2."""
    spek = {}
    for i in range(10):
        g = 10 + i * 2
        spek[f"33{i:02d}"] = (1e6, 1e6 * (1 + g / 100), 5.0,
                              5.0 + (-0.1 * g + 2), 70.0, 70.0)
    pola = pola_provinsi(perubahan_kumulatif(panel_buatan(spek)))
    assert np.isclose(pola["kemiringan"], -0.1, atol=1e-6)
    assert np.isclose(pola["intersep"], 2.0, atol=1e-6)
    assert pola["sd_residu"] < 1e-6


def test_residu_berjumlah_nol():
    """Sifat kuadrat terkecil: residu selalu berjumlah nol."""
    rng = np.random.default_rng(0)
    spek = {f"33{i:02d}": (1e6, 1e6 * (1 + rng.uniform(.1, .4)), 5.0,
                           5.0 + rng.normal(0, 1), 70.0, 70.0) for i in range(20)}
    pola = pola_provinsi(perubahan_kumulatif(panel_buatan(spek)))
    assert abs(pola["residu"].sum()) < 1e-9


def test_pola_menolak_data_terlalu_sedikit():
    p = panel_buatan({"3301": (1e6, 1.2e6, 5.0, 4.0, 70.0, 70.0)})
    with pytest.raises(ValueError, match="terlalu sedikit"):
        pola_provinsi(perubahan_kumulatif(p))


# --------------------------------------------------------------------------
# deteksi_menyimpang — dua syarat, keduanya wajib
# --------------------------------------------------------------------------

def _spek_garis_plus(pengganggu):
    """19 daerah di garis datar, plus daerah 3399 dengan delta_tpt tertentu."""
    spek = {f"33{i:02d}": (1e6, 1e6 * (1 + (10 + i) / 100), 5.0, 5.0, 70.0, 70.0)
            for i in range(19)}
    spek["3399"] = (1e6, 1e6 * 1.20, 5.0, 5.0 + pengganggu, 70.0, 70.0)
    return spek


def test_residu_besar_saja_tidak_cukup():
    """Daerah dengan residu besar TETAPI delta_tpt di zona kebisingan tidak
    boleh disebut menyimpang. Ini syarat kedua definisi_outlier.md bagian 3,
    dan tanpanya daftar outlier akan penuh daerah yang perubahannya nol."""
    h = deteksi_menyimpang(perubahan_kumulatif(panel_buatan(_spek_garis_plus(0.3))))
    r = h[h.kode_wilayah == "3399"].iloc[0]
    assert r["lolos_syarat_residu"], "prasyarat: residunya memang besar"
    assert r["di_zona_kebisingan"]
    assert not r["menyimpang"], "zona kebisingan harus menggugurkannya"


def test_kedua_syarat_terpenuhi_jadi_menyimpang():
    h = deteksi_menyimpang(perubahan_kumulatif(panel_buatan(_spek_garis_plus(3.0))))
    r = h[h.kode_wilayah == "3399"].iloc[0]
    assert r["lolos_syarat_residu"] and not r["di_zona_kebisingan"]
    assert r["menyimpang"]
    assert r["arah"] == "TPT lebih tinggi dari pola"


def test_arah_negatif_terbaca_benar():
    h = deteksi_menyimpang(perubahan_kumulatif(panel_buatan(_spek_garis_plus(-3.0))))
    r = h[h.kode_wilayah == "3399"].iloc[0]
    assert r["menyimpang"]
    assert r["arah"] == "TPT lebih rendah dari pola"


def test_daerah_tidak_menyimpang_arahnya_kosong():
    h = deteksi_menyimpang(perubahan_kumulatif(panel_buatan(_spek_garis_plus(3.0))))
    assert (h.loc[~h["menyimpang"], "arah"] == "").all()


# --------------------------------------------------------------------------
# TPAK turun bersamaan — jangan disebut perbaikan
# --------------------------------------------------------------------------

def test_tpt_turun_tpak_turun_ditandai():
    """TPT turun karena orang berhenti mencari kerja, bukan karena dapat kerja."""
    p = panel_buatan({"3301": (1e6, 1.2e6, 6.0, 4.0, 70.0, 65.0)})
    h = tandai_tpak_turun(perubahan_kumulatif(p)).iloc[0]
    assert h["delta_tpt"] < 0 and h["delta_tpak"] < 0
    assert h["tpt_turun_tapi_tpak_turun"]


def test_tpt_turun_tpak_naik_tidak_ditandai():
    p = panel_buatan({"3301": (1e6, 1.2e6, 6.0, 4.0, 65.0, 70.0)})
    h = tandai_tpak_turun(perubahan_kumulatif(p)).iloc[0]
    assert not h["tpt_turun_tapi_tpak_turun"]


# --------------------------------------------------------------------------
# Kuadran
# --------------------------------------------------------------------------

def test_kuadran_dipotong_pada_median_bukan_rata_rata():
    """Satu daerah dengan pertumbuhan ekstrem tidak boleh menggeser pemotongan.
    Rata-rata akan tergeser olehnya; median tidak."""
    spek = {f"33{i:02d}": (1e6, 1e6 * (1 + (10 + i) / 100), 5.0, 3.0, 70.0, 70.0)
            for i in range(10)}
    spek["3399"] = (1e6, 1e6 * 10.0, 5.0, 3.0, 70.0, 70.0)   # +900%
    h = klasifikasi_kuadran(perubahan_kumulatif(panel_buatan(spek)))
    med = h.attrs["median_umk"]
    assert 10 < med < 25, f"median {med} seharusnya tidak tergeser pencilan"
    assert h["umk_di_atas_median"].sum() == 5


def test_kuadran_zona_kebisingan_tidak_diklasifikasi():
    p = panel_buatan({f"33{i:02d}": (1e6, 1.2e6, 5.0, 5.1, 70.0, 70.0)
                      for i in range(5)})
    h = klasifikasi_kuadran(perubahan_kumulatif(p))
    assert (h["kuadran"] == 0).all()
    assert (h["label_kuadran"] == "di zona kebisingan").all()


def test_label_kuadran_tidak_mengandung_klaim_kausal():
    """Label harus menggambarkan posisi, bukan mekanisme. Kata seperti
    'menyebabkan', 'akibat', 'dampak', 'pengaruh' tidak boleh muncul."""
    spek = {f"33{i:02d}": (1e6, 1e6 * (1 + (10 + i * 3) / 100), 5.0,
                           5.0 + (1.5 if i % 2 else -1.5), 70.0, 70.0)
            for i in range(8)}
    h = klasifikasi_kuadran(perubahan_kumulatif(panel_buatan(spek)))
    terlarang = ["sebab", "akibat", "dampak", "pengaruh", "menyebabkan", "efek"]
    for lab in h["label_kuadran"].unique():
        assert not any(t in lab.lower() for t in terlarang), lab


# --------------------------------------------------------------------------
# Pipeline dan pelaporan
# --------------------------------------------------------------------------

def test_jalankan_menghasilkan_semua_kolom_wajib():
    """definisi_outlier.md bagian 6 aturan 1: tiap daerah dilaporkan dengan
    empat angka — pertumbuhan UMK, delta TPT, delta TPAK, dan residu."""
    spek = {f"33{i:02d}": (1e6, 1e6 * (1 + (10 + i) / 100), 5.0,
                           5.0 + (i - 5) * 0.4, 70.0, 70.0) for i in range(12)}
    h = jalankan(panel_buatan(spek))
    for k in ("pertumbuhan_umk_riil", "delta_tpt", "delta_tpak", "residu",
              "residu_sd", "menyimpang", "label_kuadran",
              "tpt_turun_tapi_tpak_turun", "di_zona_kebisingan"):
        assert k in h.columns, k


def test_ringkasan_menyebut_nol_sebagai_temuan():
    """Aturan 4: kalau tidak ada yang menyimpang, itu temuan — bukan alasan
    melonggarkan ambang."""
    p = panel_buatan({f"33{i:02d}": (1e6, 1e6 * (1 + (10 + i) / 100), 5.0, 5.0,
                                     70.0, 70.0) for i in range(10)})
    teks = ringkasan(jalankan(p))
    assert "MENYIMPANG (kedua syarat)  : 0" in teks
    assert "TIDAK ADA" in teks and "melonggarkan ambang" in teks


# --------------------------------------------------------------------------
# Panel asli — dilewati kalau belum dibuat
# --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def panel_asli():
    from konfigurasi import PANEL_FINAL
    if not PANEL_FINAL.exists():
        pytest.skip("Panel final belum dibuat — jalankan src/gabung.py")
    return pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})


def test_panel_asli_menghasilkan_35_daerah(panel_asli):
    assert len(jalankan(panel_asli)) == JUMLAH_WILAYAH


def test_panel_asli_residu_berjumlah_nol(panel_asli):
    assert abs(jalankan(panel_asli)["residu"].sum()) < 1e-9


def test_panel_asli_menyimpang_selalu_di_luar_zona_kebisingan(panel_asli):
    h = jalankan(panel_asli)
    assert not (h["menyimpang"] & h["di_zona_kebisingan"]).any()
