"""Uji validasi panel final. Jalankan dengan: pytest tests/"""
import sys
from pathlib import Path

import pandas as pd
import pytest

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))

from konfigurasi import PANEL_FINAL, JUMLAH_WILAYAH, TAHUN_AWAL, TAHUN_AKHIR  # noqa: E402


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


def test_kode_wilayah_empat_digit(panel):
    assert panel["kode_wilayah"].str.len().eq(4).all()
    assert panel["kode_wilayah"].str.startswith("33").all()


def test_rentang_tahun(panel):
    assert panel["tahun"].between(TAHUN_AWAL, TAHUN_AKHIR).all()


def test_tpt_masuk_akal(panel):
    assert panel["tpt"].dropna().between(0, 25).all()


def test_umk_masuk_akal(panel):
    assert panel["umk_nominal"].dropna().between(1_000_000, 10_000_000).all()


def test_tanpa_baris_agregat(panel):
    assert not panel["nama_wilayah"].str.contains("Jawa Tengah", na=False).any()


def test_umk_riil_terhitung(panel):
    assert "umk_riil" in panel.columns
    assert panel["umk_riil"].notna().sum() > 0
