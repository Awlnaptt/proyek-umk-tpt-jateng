"""Uji validasi panel final dan fungsi turunan. Jalankan: pytest tests/"""
import sys
from pathlib import Path

import pandas as pd
import pytest

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))

from konfigurasi import (  # noqa: E402
    PANEL_FINAL, JUMLAH_WILAYAH, TAHUN_AWAL, TAHUN_AKHIR,
    TAHUN_DIHARAPKAN, KODE_PROVINSI,
)
from gabung import selisih, pertumbuhan, geser  # noqa: E402


# --------------------------------------------------------------------------
# Uji fungsi turunan — berjalan tanpa data asli, jadi selalu aktif.
# Ini uji yang paling penting di berkas ini: TPT 2016 tidak ada, sehingga
# .diff()/.pct_change() polos akan menghitung perubahan dua tahun dan
# mencatatnya sebagai perubahan satu tahun, tanpa error apa pun.
# --------------------------------------------------------------------------

@pytest.fixture
def panel_berlubang():
    """Panel tiruan dengan lubang di 2016, meniru data sebenarnya."""
    return pd.DataFrame(
        {
            "kode_wilayah": ["3301"] * 4 + ["3302"] * 4,
            "tahun": [2015, 2017, 2018, 2019] * 2,
            "tpt": [5.0, 7.0, 7.5, 8.0, 4.0, 6.0, 6.5, 7.0],
            "umk_riil": [100.0, 120.0, 132.0, 145.0, 200.0, 220.0, 231.0, 242.0],
        }
    ).sort_values(["kode_wilayah", "tahun"]).reset_index(drop=True)


def test_selisih_kosong_saat_tahun_bolong(panel_berlubang):
    hasil = selisih(panel_berlubang, "tpt")
    assert hasil[panel_berlubang["tahun"] == 2017].isna().all()


def test_selisih_terisi_saat_tahun_berurutan(panel_berlubang):
    hasil = selisih(panel_berlubang, "tpt")
    berurutan = panel_berlubang["tahun"].isin([2018, 2019])
    assert hasil[berurutan].notna().all()
    assert hasil[berurutan].round(2).eq(0.5).all()


def test_tidak_sama_dengan_diff_polos(panel_berlubang):
    """Pengaman regresi: kalau seseorang mengganti selisih() dengan .diff(),
    uji ini gagal."""
    polos = panel_berlubang.groupby("kode_wilayah")["tpt"].diff()
    sadar = selisih(panel_berlubang, "tpt")
    di2017 = panel_berlubang["tahun"] == 2017
    assert polos[di2017].notna().all(), "prasyarat uji: diff polos mengisi 2017"
    assert sadar[di2017].isna().all(), "selisih() seharusnya mengosongkan 2017"


def test_pertumbuhan_kosong_saat_bolong(panel_berlubang):
    assert pertumbuhan(panel_berlubang, "umk_riil")[
        panel_berlubang["tahun"] == 2017
    ].isna().all()


def test_geser_menghormati_jarak_tahun(panel_berlubang):
    hasil = geser(panel_berlubang, "tpt", 1)
    assert hasil[panel_berlubang["tahun"] == 2017].isna().all()
    assert hasil[panel_berlubang["tahun"] == 2018].notna().all()


# --------------------------------------------------------------------------
# Uji panel asli — dilewati sampai pipeline menghasilkan panel final.
# --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def panel():
    if not PANEL_FINAL.exists():
        pytest.skip("Panel final belum dibuat — jalankan src/gabung.py dulu")
    return pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})


def test_tidak_ada_duplikat(panel):
    assert panel.duplicated(["kode_wilayah", "tahun"]).sum() == 0


def test_jumlah_wilayah(panel):
    assert panel["kode_wilayah"].nunique() == JUMLAH_WILAYAH


def test_panel_seimbang(panel):
    assert panel.groupby("tahun").size().eq(JUMLAH_WILAYAH).all()


def test_tahun_sesuai_periode(panel):
    assert sorted(panel["tahun"].unique()) == TAHUN_DIHARAPKAN


def test_tahun_2016_tidak_ada(panel):
    """TPT kabupaten/kota 2016 tidak tersedia di BPS. Kalau tiba-tiba muncul,
    seseorang mengarang data atau sumbernya berubah — periksa dulu."""
    assert 2016 not in panel["tahun"].values


def test_kode_wilayah_empat_digit(panel):
    assert panel["kode_wilayah"].str.len().eq(4).all()
    assert panel["kode_wilayah"].str.startswith("33").all()


def test_tanpa_baris_provinsi(panel):
    assert (panel["kode_wilayah"] != KODE_PROVINSI).all()
    assert not panel["nama_wilayah"].str.contains("Jawa Tengah", na=False).any()


def test_tpt_masuk_akal(panel):
    assert panel["tpt"].dropna().between(0, 25).all()


def test_umk_masuk_akal(panel):
    assert panel["umk_nominal"].dropna().between(1_000_000, 10_000_000).all()


def test_umk_riil_terhitung(panel):
    assert "umk_riil" in panel.columns
    assert panel["umk_riil"].notna().sum() > 0


def test_delta_kosong_hanya_di_tahun_pertama(panel):
    """Dalam periode 2017-2025 tidak ada lubang, jadi delta_tpt hanya boleh
    kosong di tahun pertama."""
    kosong = panel[panel["delta_tpt"].isna()]
    assert set(kosong["tahun"].unique()) <= {TAHUN_AWAL}
    assert len(kosong) == JUMLAH_WILAYAH
