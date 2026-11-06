"""Uji validasi panel final dan fungsi turunan. Jalankan: pytest tests/"""
import re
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
from gabung import selisih, pertumbuhan, geser, hanya_nilai  # noqa: E402
from bersihkan import SUMBER_WILAYAH, SUMBER_PROVINSI  # noqa: E402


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
# Pengaman dua bug pipeline yang pernah terjadi. Keduanya GAGAL SENYAP:
# tidak melempar error di tempat penyebabnya, hanya di tempat lain yang jauh.
# --------------------------------------------------------------------------

def test_nama_sumber_cocok_antara_ekstrak_dan_bersihkan():
    """bersihkan.py pernah mencari 'tpt_tpak' — sisa dari waktu TPT dan TPAK
    masih satu tabel BPS. ekstrak.py menulis 'tpt.csv' dan 'tpak.csv', jadi
    keduanya tidak pernah dibersihkan; bersihkan.py hanya mencetak '[lewati]',
    lalu gabung.py gagal dengan FileNotFoundError yang penyebabnya tidak
    terlihat di sana."""
    import ekstrak
    import inspect

    sumber_bersihkan = set(SUMBER_WILAYAH) | set(SUMBER_PROVINSI)
    # nama tahapan di ekstrak.main(), dibaca dari kode sumbernya
    kode = inspect.getsource(ekstrak.main)
    sumber_ekstrak = set(re.findall(r'"(\w+)":\s*ekstrak_', kode))

    assert sumber_ekstrak, "prasyarat uji: tahapan ekstrak tidak terbaca"
    assert sumber_ekstrak == sumber_bersihkan, (
        f"ekstrak.py menulis {sorted(sumber_ekstrak)} tetapi bersihkan.py "
        f"mencari {sorted(sumber_bersihkan)}"
    )


def test_hanya_nilai_membuang_nama_wilayah():
    """Sumber kedua dan seterusnya tidak boleh membawa nama_wilayah, kalau
    tidak merge akan membuat nama_wilayah_x dan nama_wilayah_y tanpa error."""
    df = pd.DataFrame({
        "kode_wilayah": ["3301"], "nama_wilayah": ["Kabupaten Cilacap"],
        "tahun": [2020], "tpak": [68.0],
    })
    hasil = hanya_nilai(df, "tpak")
    assert list(hasil.columns) == ["kode_wilayah", "tahun", "tpak"]


def test_hanya_nilai_menolak_sumber_tanpa_nilai():
    df = pd.DataFrame({"kode_wilayah": ["3301"], "tahun": [2020]})
    with pytest.raises(ValueError, match="kolom nilai"):
        hanya_nilai(df, "kosong")


def test_merge_dua_sumber_tidak_menabrakkan_nama_wilayah():
    """Reproduksi bug: dua sumber yang sama-sama membawa nama_wilayah.

    Bahayanya bukan error, melainkan NILAI YANG SALAH secara diam-diam.
    Setelah tabrakan, kolom `nama_wilayah` tetap ada — tetapi isinya berasal
    dari sumber terakhir yang membawanya, bukan dari master. Jadi kode yang
    membaca panel["nama_wilayah"] tetap jalan dan tetap mengembalikan sesuatu;
    yang dikembalikan saja yang salah.
    """
    master = pd.DataFrame({"kode_wilayah": ["3301"], "nama_wilayah": ["Kabupaten Cilacap"]})
    tpt = pd.DataFrame({"kode_wilayah": ["3301"], "nama_wilayah": ["Cilacap"],
                        "tahun": [2020], "tpt": [7.0]})
    tpak = pd.DataFrame({"kode_wilayah": ["3301"], "nama_wilayah": ["CILACAP"],
                         "tahun": [2020], "tpak": [68.0]})

    polos = tpt.merge(master, on="kode_wilayah").merge(tpak, on=["kode_wilayah", "tahun"])
    assert "nama_wilayah_x" in polos.columns, "prasyarat uji: merge polos menabrak"
    assert polos["nama_wilayah"].iloc[0] == "CILACAP", (
        "prasyarat uji: nilai yang bertahan berasal dari sumber terakhir"
    )
    assert polos["nama_wilayah"].iloc[0] != "Kabupaten Cilacap"

    benar = (hanya_nilai(tpt, "tpt")
             .merge(master, on="kode_wilayah")
             .merge(hanya_nilai(tpak, "tpak"), on=["kode_wilayah", "tahun"]))
    assert benar["nama_wilayah"].iloc[0] == "Kabupaten Cilacap"
    assert not [k for k in benar.columns
                if k.startswith("nama_wilayah") and k != "nama_wilayah"]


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


# --------------------------------------------------------------------------
# Normalisasi kode wilayah dari shapefile (src/siapkan_geo.py)
# Tidak butuh geopandas — fungsinya pure pandas, dan geopandas diimpor
# secara malas di dalam main().
# --------------------------------------------------------------------------

from siapkan_geo import normalkan_kode  # noqa: E402


def test_normalkan_kode_membuang_titik():
    """Shapefile memakai '33.01', project memakai '3301'. Tanpa normalisasi,
    join menghasilkan nol kecocokan — tanpa error, hanya peta kosong."""
    assert normalkan_kode("33.01") == "3301"
    assert normalkan_kode("33.74") == "3374"
    assert normalkan_kode("33.22") == "3322"


def test_normalkan_kode_menerima_yang_sudah_bersih():
    """Sumber geo yang berbeda bisa saja sudah memakai kode tanpa titik."""
    assert normalkan_kode("3301") == "3301"


@pytest.mark.parametrize("buruk", ["33.1", "3.301", "33", "33.011", "abcd", ""])
def test_normalkan_kode_menolak_yang_bukan_4_digit(buruk):
    with pytest.raises(ValueError, match="4 digit atau NN.NN"):
        normalkan_kode(buruk)


def test_normalkan_kode_pada_35_kode_asli():
    """Ke-35 kode Jawa Tengah seperti yang ditulis sumber geo (dengan titik),
    dicocokkan ke master. Sudah diverifikasi terhadap Kab_Kota.dbf dan terhadap
    GeoJSON yang benar-benar dipakai."""
    master = pd.read_csv(AKAR / "data/raw/master/kode_wilayah_jateng.csv",
                         dtype={"kode_wilayah": str})
    kode_shp = [f"33.{k[2:]}" for k in master["kode_wilayah"]]
    assert {normalkan_kode(k) for k in kode_shp} == set(master["kode_wilayah"])


def test_geojson_hasil_cocok_dengan_master():
    """GeoJSON yang sudah disiapkan harus bisa di-join ke panel lewat
    kode_wilayah. Kalau tidak, peta di dashboard akan bolong tanpa error."""
    import json
    berkas = AKAR / "data/raw/geo/kabkota_jateng.geojson"
    if not berkas.exists():
        pytest.skip("GeoJSON belum disiapkan — jalankan src/siapkan_geo.py")
    g = json.loads(berkas.read_text(encoding="utf-8"))
    kode_geo = {f["properties"]["kode_wilayah"] for f in g["features"]}
    master = pd.read_csv(AKAR / "data/raw/master/kode_wilayah_jateng.csv",
                         dtype={"kode_wilayah": str})
    assert kode_geo == set(master["kode_wilayah"])
    assert all("nama_wilayah" in f["properties"] for f in g["features"])
