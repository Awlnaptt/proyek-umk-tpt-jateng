"""Uji spesifikasi grafik dashboard. Jalankan: pytest tests/

Yang diuji bukan "apakah grafiknya bagus" tetapi apakah ATURAN VISUAL
ditegakkan: tidak ada dua sumbu Y, warna sesuai tugasnya, tooltip selalu ada,
legenda muncul saat seri lebih dari satu, zona kebisingan digambar.

Streamlit tidak diimpor di sini. Itu disengaja: modul src/sajikan.py tidak
boleh bergantung pada Streamlit, supaya bisa diuji tanpanya.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))

import sajikan  # noqa: E402
from sajikan import (SERI, MAKS_SERI, RAMPA_BIRU, DIVERGING, VARIABEL_PETA,
                     spek_peta, spek_tren, spek_scatter, spek_batang_kumulatif,
                     tabel_hasil, muat_hasil_outlier, muat_geojson, warna_seri, singkat, tempatkan_label)  # noqa: E402
from analisis import AMBANG_KEBISINGAN_PP  # noqa: E402
from konfigurasi import TAHUN_AWAL, TAHUN_AKHIR, JUMLAH_WILAYAH  # noqa: E402


def panel_buatan(n_daerah=4, tahun=(2017, 2018, 2020, 2025)):
    b = []
    for i in range(n_daerah):
        for t in tahun:
            b.append({
                "kode_wilayah": f"33{i:02d}", "nama_wilayah": f"Daerah {i}",
                "tahun": t, "umk_riil": 1e6 * (1 + i * 0.1 + (t - 2017) * 0.03),
                "tpt": 5.0 + i * 0.3 - (t - 2017) * 0.1,
                "tpak": 68.0 + i, "delta_tpt": -0.1,
                "pertumbuhan_umk_riil": 3.0, "pdrb_per_kapita": 5e7,
            })
    return pd.DataFrame(b)


def hasil_buatan(n=6):
    b = []
    for i in range(n):
        b.append({
            "kode_wilayah": f"33{i:02d}", "nama_wilayah": f"Daerah {i}",
            "pertumbuhan_umk_riil": 25.0 + i, "delta_tpt": (i - 2) * 0.9,
            "delta_tpak": 2.0 + i, "residu": (i - 2) * 0.8,
            "residu_sd": (i - 2) * 0.8, "menyimpang": abs(i - 2) >= 2,
            "di_zona_kebisingan": abs((i - 2) * 0.9) < AMBANG_KEBISINGAN_PP,
            "label_kuadran": "upah naik tinggi, pengangguran turun",
        })
    return pd.DataFrame(b)


def geo_buatan(n=4):
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature",
         "properties": {"kode_wilayah": f"33{i:02d}",
                        "nama_wilayah": f"Daerah {i}"},
         "geometry": {"type": "Polygon",
                      "coordinates": [[[110 + i, -7], [111 + i, -7],
                                       [111 + i, -6], [110 + i, -6],
                                       [110 + i, -7]]]}}
        for i in range(n)]}


def semua_spek():
    """Setiap spesifikasi grafik yang dihasilkan modul ini."""
    p, h, g = panel_buatan(), hasil_buatan(), geo_buatan()
    s = [("peta-besaran", spek_peta(g, p, "umk_riil", 2025)),
         ("peta-polaritas", spek_peta(g, p, "delta_tpt", 2025)),
         ("tren-1", spek_tren(p, ["Daerah 0"], "tpt", "TPT", "%")),
         ("tren-3", spek_tren(p, ["Daerah 0", "Daerah 1", "Daerah 2"],
                              "umk_riil", "UMK riil", "Rp")),
         ("scatter", spek_scatter(h)),
         ("batang-polaritas", spek_batang_kumulatif(h, "delta_tpt", "Δ TPT")),
         ("batang-besaran", spek_batang_kumulatif(h, "pertumbuhan_umk_riil",
                                                  "UMK riil")),
         ]
    return s


def _lapisan(spek):
    return spek.get("layer", [spek])


def _encodings(spek):
    out = []
    for l in _lapisan(spek):
        if "encoding" in l:
            out.append(l["encoding"])
    return out


# --------------------------------------------------------------------------
# ATURAN 1 — tidak ada grafik dua sumbu Y
# --------------------------------------------------------------------------

@pytest.mark.parametrize("nama,spek", semua_spek())
def test_tidak_ada_dua_sumbu_y(nama, spek):
    """Grafik dua sumbu Y bisa dibuat menunjukkan hubungan apa pun hanya
    dengan menggeser salah satu skalanya, dan pembaca tidak punya cara
    mengetahui skala mana yang dipilih. Di Vega-Lite itu muncul sebagai
    resolve.scale.y = 'independent'."""
    resolve = spek.get("resolve", {})
    assert resolve.get("scale", {}).get("y") != "independent", nama
    for l in _lapisan(spek):
        assert l.get("resolve", {}).get("scale", {}).get("y") != "independent", nama


@pytest.mark.parametrize("nama,spek", semua_spek())
def test_satu_bidang_y_per_grafik(nama, spek):
    """Semua lapisan yang punya sumbu Y harus memakai bidang data yang sama,
    atau bidang bantu untuk arsiran/garis nol. Dua bidang data berbeda di
    sumbu Y adalah dua sumbu yang disamarkan."""
    bidang = set()
    for enc in _encodings(spek):
        y = enc.get("y")
        if isinstance(y, dict) and "field" in y:
            bidang.add(y["field"])
    bantu = {"bawah", "atas", "nol", "mulai", "akhir"}
    nyata = bidang - bantu
    assert len(nyata) <= 1, f"{nama}: sumbu Y memakai {nyata}"


# --------------------------------------------------------------------------
# ATURAN 2 — warna mengikuti tugasnya
# --------------------------------------------------------------------------

def test_peta_besaran_pakai_satu_hue():
    """Besaran: satu hue terang ke gelap. Bukan pelangi, bukan diverging."""
    s = spek_peta(geo_buatan(), panel_buatan(), "umk_riil", 2025)
    skala = s["encoding"]["color"]["scale"]
    assert skala["range"] == RAMPA_BIRU
    assert "domainMid" not in skala, "besaran tidak punya titik tengah bermakna"


def test_peta_polaritas_punya_tengah_di_nol():
    """Polaritas: dua hue + abu-abu netral, dan domainMid HARUS 0.

    Tanpa domainMid=0, skala diverging menempatkan tengahnya di tengah DATA.
    Akibatnya daerah yang tidak berubah bisa tergambar merah, dan pembaca
    menyimpulkan kenaikan di daerah yang sebenarnya diam."""
    s = spek_peta(geo_buatan(), panel_buatan(), "delta_tpt", 2025)
    skala = s["encoding"]["color"]["scale"]
    assert skala["domainMid"] == 0
    assert skala["range"] == DIVERGING
    assert skala["domain"][0] < 0 < skala["domain"][1], "domain harus simetris"
    assert abs(skala["domain"][0]) == abs(skala["domain"][1])


def test_diverging_tengahnya_abu_abu():
    """Titik tengah skala diverging tidak boleh berupa hue. Hue di tengah
    membuat 'tidak ada perubahan' terbaca sebagai sesuatu."""
    tengah = DIVERGING[len(DIVERGING) // 2]
    r, g, b = (int(tengah[i:i+2], 16) for i in (1, 3, 5))
    assert max(r, g, b) - min(r, g, b) < 20, f"{tengah} bukan netral"


def test_rampa_besaran_makin_gelap():
    """Ramp sekuensial harus monoton makin gelap, kalau tidak urutan
    besarannya tidak terbaca."""
    luminans = []
    for h in RAMPA_BIRU:
        r, g, b = (int(h[i:i+2], 16) for i in (1, 3, 5))
        luminans.append(0.2126 * r + 0.7152 * g + 0.0722 * b)
    assert luminans == sorted(luminans, reverse=True), luminans


def _peta_warna(s):
    sk = s["layer"][1]["encoding"]["color"]["scale"]
    return dict(zip(sk["domain"], sk["range"]))


def test_setiap_seri_dapat_warna_berbeda():
    """Tes ini menggantikan test_warna_seri_mengikuti_nama_bukan_urutan, yang
    menguji hal yang salah: ia memastikan warna sebuah daerah tidak bergeser,
    tetapi TIDAK memastikan dua daerah yang digambar bersama berbeda warna.
    Versi lama memetakan 35 daerah ke 5 warna dengan modulo, jadi lima daerah
    yang berjarak 5 di urutan abjad mendapat warna identik — dan tes lama
    lolos. Dua garis berwarna sama membuat grafiknya tidak bisa dibaca, jadi
    inilah sifat yang harus dijamin."""
    p = panel_buatan()
    nama = sorted(p["nama_wilayah"].unique())
    for n in range(1, min(MAKS_SERI, len(nama)) + 1):
        for mulai in range(0, len(nama) - n + 1):
            pilih = nama[mulai:mulai + n]
            warna = list(_peta_warna(spek_tren(p, pilih, "tpt", "TPT", "%")).values())
            assert len(set(warna)) == len(pilih), (
                f"{pilih} -> {warna}: ada warna kembar"
            )


def test_warna_seri_menolak_lebih_dari_palet():
    """Palet tidak boleh diperluas diam-diam dengan hue buatan; lebih baik
    gagal keras daripada menghasilkan warna yang belum lolos uji buta warna."""
    with pytest.raises(ValueError, match="palet"):
        warna_seri([f"D{i}" for i in range(MAKS_SERI + 1)])


def test_identitas_tidak_hanya_lewat_warna():
    """Karena warna seri bisa bergeser saat pilihan berubah, nama daerah harus
    ditulis langsung di grafik. Tanpa encoding kedua ini, pembaca hanya punya
    warna untuk mengenali garis — dan itu yang membuat pergeseran warna
    berbahaya, bukan cuma tidak konsisten."""
    p = panel_buatan()
    s = spek_tren(p, ["Daerah 0", "Daerah 1"], "tpt", "TPT", "%")
    teks = [l for l in s["layer"]
            if l.get("mark", {}).get("type") == "text"
            and l["encoding"].get("text", {}).get("field") == "label"]
    assert teks, "tidak ada label nama daerah di grafik tren"
    assert len(teks[0]["data"]["values"]) == 2, "label harus satu per daerah"


def test_singkat_tidak_membuat_dua_daerah_jadi_sama():
    """Memendekkan 'Kabupaten' boleh; MEMBUANG-nya tidak, karena Kota Magelang
    dan Kabupaten Magelang akan jadi label yang sama."""
    assert singkat("Kabupaten Magelang") == "Kab. Magelang"
    assert singkat("Kota Magelang") == "Kota Magelang"
    assert singkat("Kabupaten Magelang") != singkat("Kota Magelang")


def test_tooltip_tetap_pakai_nama_penuh():
    """Label dipendekkan hanya untuk ruang; tooltip harus tetap tidak ambigu."""
    p = panel_buatan()
    s = spek_tren(p, ["Daerah 0"], "tpt", "TPT", "%")
    tt = s["layer"][1]["encoding"]["tooltip"]
    assert any(x["field"] == "nama_wilayah" for x in tt), \
        "tooltip harus menyebut nama_wilayah penuh, bukan label singkat"


def test_label_ujung_punya_ruang_di_kanan():
    """Label di ujung garis terpotong kalau domain sumbu X berhenti di tahun
    terakhir. Ini pernah terjadi, jadi diuji."""
    p = panel_buatan()
    s = spek_tren(p, ["Daerah 0"], "tpt", "TPT", "%")
    atas = s["layer"][1]["encoding"]["x"]["scale"]["domain"][1]
    assert atas > TAHUN_AKHIR + 1, (
        f"domain X berhenti di {atas}; label nama daerah akan terpotong"
    )


def test_jumlah_slot_seri_tidak_melebihi_palet():
    """Palet divalidasi sebagai SET berurutan. Seri ke-6 bukan hue baru yang
    dibuat sendiri — itu akan merusak jaminan pemisahan buta warnanya."""
    assert len(SERI) == MAKS_SERI
    assert len(set(SERI)) == len(SERI), "ada hue duplikat di palet"


# --------------------------------------------------------------------------
# ATURAN 3 & 4 — tooltip dan legenda
# --------------------------------------------------------------------------

@pytest.mark.parametrize("nama,spek", semua_spek())
def test_setiap_grafik_punya_tooltip(nama, spek):
    """Grafik tanpa tooltip memaksa pembaca menebak nilai dari posisi piksel."""
    ada = any("tooltip" in enc for enc in _encodings(spek))
    assert ada, f"{nama} tidak punya tooltip"


@pytest.mark.parametrize("nama,spek", semua_spek())
def test_tooltip_menyebut_nama_daerah(nama, spek):
    """Tooltip yang hanya menunjukkan angka tidak berguna di peta berisi 35
    poligon yang mirip bentuknya."""
    for enc in _encodings(spek):
        if "tooltip" in enc:
            bidang = [t["field"] for t in enc["tooltip"]]
            assert "nama_wilayah" in bidang, f"{nama}: {bidang}"
            return


def test_legenda_ada_saat_banyak_seri():
    s = spek_tren(panel_buatan(), ["Daerah 0", "Daerah 1"], "tpt", "TPT", "%")
    assert s["layer"][1]["encoding"]["color"]["legend"] is not None


def test_legenda_tidak_ada_saat_satu_seri():
    """Satu seri tidak butuh kotak legenda — judulnya sudah menyebut apa itu."""
    s = spek_tren(panel_buatan(), ["Daerah 0"], "tpt", "TPT", "%")
    assert s["layer"][1]["encoding"]["color"]["legend"] is None


def test_scatter_legendanya_menjelaskan_kelompok():
    s = spek_scatter(hasil_buatan())
    dom = s["layer"][2]["encoding"]["color"]["scale"]["domain"]
    assert any("kebisingan" in d for d in dom)
    assert any("lebih tinggi" in d for d in dom)
    assert any("lebih rendah" in d for d in dom)


# --------------------------------------------------------------------------
# ATURAN 5 — zona kebisingan digambar, tidak disembunyikan
# --------------------------------------------------------------------------

def test_scatter_menggambar_pita_kebisingan():
    """Kalau pita kebisingan tidak digambar, pembaca akan menganggap semua
    pergeseran TPT bermakna — padahal hampir separuhnya tidak."""
    s = spek_scatter(hasil_buatan())
    pita = [l for l in s["layer"]
            if l.get("mark", {}).get("type") == "rect"
            and l.get("data", {}).get("values", [{}])[0].get("bawah") is not None]
    assert len(pita) == 1
    v = pita[0]["data"]["values"][0]
    assert v["bawah"] == -AMBANG_KEBISINGAN_PP
    assert v["atas"] == AMBANG_KEBISINGAN_PP


def test_scatter_tetap_menggambar_daerah_di_zona_kebisingan():
    """Daerah di zona kebisingan TIDAK dibuang dari grafik. Membuangnya akan
    membuat sebaran data terlihat lebih informatif daripada kenyataannya."""
    h = hasil_buatan()
    s = spek_scatter(h)
    assert len(s["data"]["values"]) == len(h)


def test_scatter_hanya_memberi_nama_yang_menyimpang():
    """35 label bertumpuk tidak terbaca, dan memberi nama daerah di zona
    kebisingan membuatnya ikut terbaca sebagai temuan.

    Diuji lewat nama yang BENAR-BENAR digambar, bukan lewat jumlah layer:
    labelnya kini dipecah ke dua layer (atas dan bawah titik) supaya tidak
    saling tindih, dan jumlah layer bukan sifat yang perlu dikunci."""
    h = hasil_buatan()
    s = spek_scatter(h)
    digambar = {v["label"]
                for l in s["layer"] if l.get("mark", {}).get("type") == "text"
                for v in l["data"]["values"]}
    seharusnya = {singkat(n) for n in h.loc[h["menyimpang"], "nama_wilayah"]}
    assert digambar == seharusnya, (
        f"diberi nama: {sorted(digambar)}, seharusnya: {sorted(seharusnya)}"
    )


def test_label_scatter_tidak_saling_tindih():
    """Dengan 11 daerah menyimpang, beberapa label jatuh bertindih kalau
    semuanya ditulis di sisi yang sama. Diuji pada data sungguhan, karena
    tabrakannya tergantung sebaran nilainya."""
    h = muat_hasil_outlier()
    if h is None:
        pytest.skip("hasil_outlier.csv belum ada")
    s = spek_scatter(h)
    # 16 px, bukan 12: tinggi teks 9,5 pt yang benar-benar dirender di
    # dashboard ternyata ~15 px. Diukur, bukan diduga.
    LEBAR, TINGGI, BARIS, LEBAR_LABEL = 660, 430, 16.0, 95.0
    titik = []
    for l in s["layer"]:
        if l.get("mark", {}).get("type") != "text":
            continue
        dy = l["mark"]["dy"]
        for v in l["data"]["values"]:
            titik.append((v["pertumbuhan_umk_riil"], v["delta_tpt"], dy,
                          v["label"]))
    assert titik, "tidak ada label sama sekali"
    xs = [p[0] for p in titik]; ys = [p[1] for p in titik]
    bx = (max(xs) - min(xs)) or 1.0; by = (max(ys) - min(ys)) or 1.0
    px = [((x - min(xs)) / bx * LEBAR,
           (y - min(ys)) / by * TINGGI + dy, nama)
          for x, y, dy, nama in titik]
    tabrakan = [
        (a[2], b[2]) for i, a in enumerate(px) for b in px[i + 1:]
        if abs(a[1] - b[1]) < BARIS and abs(a[0] - b[0]) < LEBAR_LABEL
    ]
    assert not tabrakan, f"label bertindih: {tabrakan}"


def test_tren_mengarsir_tahun_pandemi():
    s = spek_tren(panel_buatan(), ["Daerah 0"], "tpt", "TPT", "%")
    arsir = [l for l in s["layer"]
             if l.get("data", {}).get("values", [{}])[0].get("mulai") is not None]
    assert len(arsir) == 1
    v = arsir[0]["data"]["values"][0]
    assert v["mulai"] < 2020 and v["akhir"] > 2021


# --------------------------------------------------------------------------
# Tabel — relief kontras yang diwajibkan palet
# --------------------------------------------------------------------------

def test_tabel_memuat_tpak():
    """TPAK wajib ada di tabel. Tanpanya pembaca tidak bisa tahu apakah
    penurunan TPT berarti orang dapat kerja atau berhenti mencari."""
    t = tabel_hasil(hasil_buatan())
    assert any("TPAK" in c for c in t.columns)


def test_tabel_memuat_semua_daerah():
    h = hasil_buatan(6)
    assert len(tabel_hasil(h)) == len(h)


def test_tabel_diurutkan_bukan_alfabetis():
    t = tabel_hasil(hasil_buatan())
    assert t["residu / SD"].is_monotonic_decreasing


# --------------------------------------------------------------------------
# Struktur spesifikasi
# --------------------------------------------------------------------------

@pytest.mark.parametrize("nama,spek", semua_spek())
def test_spek_punya_schema_dan_judul(nama, spek):
    assert spek["$schema"].startswith("https://vega.github.io/schema/vega-lite/")
    assert spek["title"]["text"], nama


@pytest.mark.parametrize("nama,spek", semua_spek())
def test_spek_bisa_di_json(nama, spek):
    """st.vega_lite_chart mengirim spek sebagai JSON. Nilai numpy atau NaN
    akan gagal di sana, bukan di sini — jadi diperiksa sekarang."""
    import json
    json.dumps(spek, allow_nan=False)


def test_variabel_peta_semuanya_punya_tugas():
    for v, (label, tugas) in VARIABEL_PETA.items():
        assert label and tugas in ("besaran", "polaritas"), v


# --------------------------------------------------------------------------
# Data asli — dilewati kalau belum ada
# --------------------------------------------------------------------------

def test_geojson_asli_cocok_dengan_panel():
    g = muat_geojson()
    if g is None:
        pytest.skip("GeoJSON belum disiapkan")
    from sajikan import muat_panel
    kode_geo = {f["properties"]["kode_wilayah"] for f in g["features"]}
    assert len(kode_geo) == JUMLAH_WILAYAH
    assert kode_geo == set(muat_panel()["kode_wilayah"])


def test_spek_peta_asli_bisa_dibuat():
    g = muat_geojson()
    if g is None:
        pytest.skip("GeoJSON belum disiapkan")
    from sajikan import muat_panel
    import json
    p = muat_panel()
    for v in VARIABEL_PETA:
        if p[v].notna().any():
            tahun = int(p.loc[p[v].notna(), "tahun"].max())
            json.dumps(spek_peta(g, p, v, tahun), allow_nan=False)


def test_spek_scatter_asli_bisa_dibuat():
    h = muat_hasil_outlier()
    if h is None:
        pytest.skip("hasil_outlier.csv belum ada — jalankan notebook 02")
    import json
    json.dumps(spek_scatter(h), allow_nan=False)
    assert len(tabel_hasil(h)) == JUMLAH_WILAYAH


def _skala_per_layer(spek, sumbu):
    """{(indeks layer, mark): scale} untuk tiap layer yang memakai sumbu ini."""
    out = {}
    for i, l in enumerate(spek.get("layer", [])):
        e = l.get("encoding", {}).get(sumbu)
        if e and e.get("type") == "quantitative":
            m = l["mark"]["type"] if isinstance(l["mark"], dict) else l["mark"]
            out[(i, m)] = e.get("scale")
    return out


@pytest.mark.parametrize("sumbu", ["x", "y"])
def test_semua_layer_memakai_skala_yang_sama(sumbu):
    """Vega-Lite MENGGABUNGKAN skala antar layer jadi satu. Layer yang tidak
    menyebut skalanya menyumbang default-nya sendiri ke gabungan itu, dan mark
    `rect` default-nya zero:true.

    Itu bukan teori. Grafik tren pernah tayang dengan domain X melar jadi
    0-2027 karena arsiran pandemi (mark rect) tidak menyebut skalanya: sembilan
    tahun data terjepit jadi satu garis tegak di tepi kanan dan label sumbunya
    saling tumpang tindih. Seluruh uji lolos, termasuk uji serialisasi JSON,
    karena speknya memang tetap sah. Hanya mata yang bisa melihatnya — jadi
    sifatnya dikunci di sini."""
    p = panel_buatan()
    h = muat_hasil_outlier()
    spek = {"tren": spek_tren(p, ["Daerah 0", "Daerah 1"], "tpt", "TPT", "%")}
    if h is not None:
        spek["scatter"] = spek_scatter(h)

    for nama, s in spek.items():
        skala = _skala_per_layer(s, sumbu)
        if len(skala) < 2:
            continue
        nilai = list(skala.values())
        assert all(v == nilai[0] for v in nilai), (
            f"{nama}: skala sumbu {sumbu} berbeda antar layer -> {skala}. "
            "Pakai sajikan.samakan_skala() supaya semua layer identik."
        )
        assert nilai[0] is not None, (
            f"{nama}: tidak ada layer yang menyebut skala sumbu {sumbu}; "
            "default mark akan menentukan domainnya."
        )
