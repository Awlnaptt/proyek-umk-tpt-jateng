"""Penyiapan data dan spesifikasi grafik untuk dashboard.

Logikanya ditaruh di sini, BUKAN di dalam dashboard/app.py, karena Streamlit
tidak bisa diuji otomatis sementara fungsi dan dict di modul ini bisa.
dashboard/app.py hanya memanggil modul ini dan menyerahkan hasilnya ke
st.vega_lite_chart. Lihat tests/test_sajikan.py.

Grafik dibuat sebagai spesifikasi Vega-Lite berbentuk dict, bukan objek Altair,
supaya isinya bisa diperiksa tes: apakah ada tooltip, apakah legenda muncul saat
seri lebih dari satu, apakah skala warna sesuai tugasnya.

ATURAN VISUAL YANG DITEGAKKAN TES
--------------------------------
1. TIDAK ADA grafik dua sumbu Y. Dua ukuran berbeda skala dipisah jadi dua
   grafik, bukan ditumpuk dengan sumbu kanan-kiri. Grafik dua sumbu bisa
   dibuat menunjukkan hubungan apa pun hanya dengan menggeser skalanya.
2. Warna mengikuti TUGASNYA, bukan selera:
   - besaran (level UMK riil)        -> satu hue, terang ke gelap
   - polaritas (perubahan TPT)       -> dua hue berlawanan + abu-abu di tengah
   - identitas (daerah mana)         -> hue kategorikal berurutan tetap
3. Tiap grafik punya tooltip.
4. Legenda selalu ada kalau seri lebih dari satu.
5. Zona kebisingan Sakernas digambar eksplisit, bukan disembunyikan.
"""
import json

import pandas as pd

from konfigurasi import (AKAR, PANEL_FINAL, DATA_RAW, DATA_PROCESSED,
                         TAHUN_AWAL, TAHUN_AKHIR, JUMLAH_WILAYAH)
from analisis import AMBANG_KEBISINGAN_PP

GEOJSON = DATA_RAW / "geo" / "kabkota_jateng.geojson"
HASIL_OUTLIER = DATA_PROCESSED / "hasil_outlier.csv"

# --------------------------------------------------------------------------
# Palet — divalidasi dengan scripts/validate_palette.js dari skill dataviz.
# Jangan ganti satu hex pun tanpa menjalankan ulang validatornya: urutan ini
# lolos ambang pemisahan buta warna dan penglihatan normal sebagai satu set,
# bukan satu per satu.
# --------------------------------------------------------------------------

# Identitas (daerah mana) — kategorikal, urutan TETAP, tidak pernah didaur.
# Lolos pasangan-bersebelahan light & dark untuk 5 slot.
SERI = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
MAKS_SERI = len(SERI)

# Besaran (level) — satu hue biru, terang ke gelap.
RAMPA_BIRU = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#104281"]

# Polaritas (naik vs turun, nol berarti tidak ada perubahan) — dua hue
# berlawanan dengan abu-abu netral di tengah. Bukan pelangi: pelangi tidak
# punya "tengah" yang terbaca sebagai nol.
DIVERGING = ["#2a78d6", "#86b6ef", "#f0efec", "#ef9a99", "#e34948"]
POLE_BIRU, POLE_MERAH = "#2a78d6", "#e34948"

NETRAL = "#b8bec9"        # di zona kebisingan — tidak dibahas sebagai temuan
NETRAL_GELAP = "#4a5568"  # di dalam pola
TINTA = "#52514e"
PITA_KEBISINGAN = "#c9a227"

LEBAR = "container"
TINGGI = 380

VARIABEL_PETA = {
    "umk_riil": ("UMK riil (Rp/bulan, harga 2017)", "besaran"),
    "pertumbuhan_umk_riil": ("Pertumbuhan UMK riil tahunan (%)", "polaritas"),
    "tpt": ("TPT (%)", "besaran"),
    "delta_tpt": ("Perubahan TPT dari tahun lalu (poin persen)", "polaritas"),
    "tpak": ("TPAK (%)", "besaran"),
    "pdrb_per_kapita": ("PDRB per kapita (Rp/tahun)", "besaran"),
}


# --------------------------------------------------------------------------
# Pemuatan
# --------------------------------------------------------------------------

def muat_panel() -> pd.DataFrame:
    if not PANEL_FINAL.exists():
        raise FileNotFoundError(
            "Panel final belum ada. Jalankan: python src/gabung.py"
        )
    return pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})


def muat_hasil_outlier():
    """Hasil deteksi dari notebooks/02_analisis.ipynb, None kalau belum ada.

    Dashboard memakai berkas ini, BUKAN menghitung ulang, supaya angka yang
    tampil sama persis dengan yang ada di notebook. Menghitung ulang di dua
    tempat adalah cara paling mudah menghasilkan dua angka yang berbeda.
    """
    if not HASIL_OUTLIER.exists():
        return None
    return pd.read_csv(HASIL_OUTLIER, dtype={"kode_wilayah": str})


def muat_geojson():
    """GeoJSON 35 kabupaten/kota, None kalau belum disiapkan."""
    if not GEOJSON.exists():
        return None
    return json.loads(GEOJSON.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Spesifikasi grafik
# --------------------------------------------------------------------------

def _bersih(baris):
    """Ganti NaN dengan None supaya bisa di-JSON.

    st.vega_lite_chart mengirim spek sebagai JSON, dan JSON tidak punya NaN.
    Kolom teks yang kosong di CSV (mis. `arah` untuk daerah yang tidak
    menyimpang) dibaca pandas sebagai NaN, dan tanpa pembersihan ini dashboard
    gagal saat MERENDER, bukan saat spek dibuat — jadi error-nya muncul jauh
    dari penyebabnya.
    """
    return [{k: (None if isinstance(v, float) and v != v else v)
             for k, v in r.items()} for r in baris]


def singkat(nama: str) -> str:
    """'Kabupaten Banjarnegara' -> 'Kab. Banjarnegara' untuk label di grafik.

    Hanya awalannya yang dipendekkan, TIDAK dibuang. 'Kota Magelang' dan
    'Kabupaten Magelang' adalah dua daerah berbeda, jadi membuang awalannya
    membuat label dua daerah jadi identik — dan pembaca tidak punya cara tahu
    yang mana. Nama aslinya tetap dipakai di tooltip, tabel, dan unduhan.
    """
    return nama.replace("Kabupaten ", "Kab. ", 1)


def warna_seri(daerah) -> dict:
    """Pemetaan nama daerah -> warna untuk daerah YANG SEDANG DIGAMBAR.

    KENAPA DARI PILIHAN, BUKAN DARI SELURUH 35 DAERAH
    -------------------------------------------------
    Versi sebelumnya memetakan seluruh 35 daerah dengan SERI[i % 5] supaya
    warna sebuah daerah selalu sama. Alasannya benar, tetapi aritmetikanya
    salah: modulo itu dihitung atas 35 daerah, jadi setiap warna dipakai 7
    daerah. Membatasi pilihan ke 5 daerah TIDAK mencegah tabrakan, karena
    yang dibatasi jumlah pilihan, bukan jarak antar daerah di urutan abjad.
    Memilih Banjarnegara, Brebes, Karanganyar, Magelang dan Purworejo
    menghasilkan lima garis berwarna identik — grafiknya tidak bisa dibaca
    sama sekali, tanpa error apa pun.

    Dengan 35 daerah dan 5 warna, dua sifat ini tidak bisa dipenuhi bersama:
    (a) warna sebuah daerah tetap di semua grafik, dan (b) daerah yang
    digambar bersama selalu berbeda warna. Yang dipilih (b), karena warna
    yang sama untuk dua garis membuat grafiknya salah, sementara warna yang
    bergeser hanya membuatnya tidak konsisten antar tangkapan layar.

    Biaya dari pilihan itu dibayar dengan ENCODING KEDUA: nama daerah
    ditulis langsung di ujung garisnya (lihat spek_tren), jadi identitas
    tidak pernah bergantung pada warna sendirian.
    """
    d = sorted(daerah)
    if len(d) > MAKS_SERI:
        raise ValueError(
            f"{len(d)} daerah diminta, palet hanya punya {MAKS_SERI} warna "
            "yang lolos uji pemisahan buta warna. Menambah hue sendiri "
            "merusak jaminan itu — kurangi pilihan atau pakai panel terpisah."
        )
    return {x: SERI[i] for i, x in enumerate(d)}


# Offset tegak yang boleh dipakai label, dicoba berurutan. Nilai pertama
# posisi normal; sisanya makin jauh dari titik, bergantian atas dan bawah.
#
# Jarak antar offset minimal 18 px, bukan 13 px seperti versi pertama.
# Diukur di dashboard yang sudah tayang: dengan jarak 13 px, "Kab. Pemalang"
# dan "Kab. Magelang" masih bersenggolan 2 px, karena tinggi teks 9,5 pt yang
# dirender ternyata ~15 px, bukan 12 px seperti yang kuduga.
OFFSET_LABEL = (-10, 16, -28, 34, -46, 52)


def tempatkan_label(baris, kol_x, kol_y, lebar=660, tinggi=430,
                    tinggi_baris=16.0, lebar_label=95.0):
    """Kelompokkan label menurut offset tegak supaya tidak ada yang bertindih.

    Vega-Lite tidak punya penghindar tabrakan untuk mark teks. Dengan 11 label
    di satu bidang beberapa pasang jatuh persis bertindih — pada data ini
    Kab. Magelang dan Kab. Pemalang hanya terpisah 8 x 6 piksel, dan Kota Tegal
    dengan Kota Magelang sejajar sempurna.

    Tiap label dicoba pada offset pertama yang kosong. Memeriksa SEMUA label
    yang sudah ditempatkan, bukan hanya yang di offset yang sama: dua offset
    bisa berdekatan (-9 dan -22 terpaut 13 px) sehingga label di keduanya tetap
    bisa bersentuhan. Versi pertama fungsi ini hanya memeriksa satu sisi, dan
    uji tabrakan langsung menolaknya.

    Mengembalikan [(dy, [baris, ...]), ...] — satu layer teks per offset.

    Ukuran bidang hanya perkiraan: lebar sebenarnya mengikuti lebar kolom
    Streamlit. Perkiraan yang meleset sedikit cuma memindahkan satu-dua label
    yang sebetulnya tidak perlu dipindah.
    """
    if not baris:
        return []
    xs = [r[kol_x] for r in baris]
    ys = [r[kol_y] for r in baris]
    bx = (max(xs) - min(xs)) or 1.0
    by = (max(ys) - min(ys)) or 1.0

    ditempatkan = []          # (px, py_setelah_offset)
    kelompok = {}
    for r in baris:
        px = (r[kol_x] - min(xs)) / bx * lebar
        py = (r[kol_y] - min(ys)) / by * tinggi
        for dy in OFFSET_LABEL:
            calon = py + dy
            if not any(abs(calon - sy) < tinggi_baris and abs(px - sx) < lebar_label
                       for sx, sy in ditempatkan):
                ditempatkan.append((px, calon))
                kelompok.setdefault(dy, []).append(r)
                break
        else:
            # Semua offset penuh: pakai yang terjauh daripada membuang label.
            ditempatkan.append((px, py + OFFSET_LABEL[-1]))
            kelompok.setdefault(OFFSET_LABEL[-1], []).append(r)
    return sorted(kelompok.items())


def samakan_skala(spek: dict, sumbu: str, skala: dict) -> dict:
    """Pasang skala yang SAMA PERSIS ke setiap layer yang memakai sumbu ini.

    Vega-Lite menggabungkan skala antar layer jadi satu. Kalau hanya sebagian
    layer yang menyebut domainnya, layer lain menyumbang default-nya sendiri ke
    gabungan itu — dan mark `rect` memakai default `zero: true`. Akibatnya
    domain sumbu X grafik tren melar jadi 0-2027 dan sembilan tahun data
    terjepit jadi satu garis tegak di tepi kanan. Tidak ada error, tidak ada
    peringatan: speknya tetap JSON yang sah, jadi uji serialisasi pun lolos.
    Satu-satunya cara melihatnya adalah merender grafiknya.
    """
    for lapis in spek.get("layer", []):
        enc = lapis.get("encoding", {}).get(sumbu)
        if enc and enc.get("type") == "quantitative":
            enc["scale"] = dict(skala)
    return spek


def _dasar(judul: str, tinggi: int = TINGGI) -> dict:
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": {"text": judul, "anchor": "start", "fontSize": 13,
                  "fontWeight": 600, "color": "#0b0b0b"},
        "width": LEBAR, "height": tinggi,
        "config": {
            "view": {"stroke": None},
            "axis": {"labelColor": TINTA, "titleColor": TINTA,
                     "gridColor": "#e8e8e4", "domainColor": "#d5d5d0",
                     "tickColor": "#d5d5d0", "labelFontSize": 10,
                     "titleFontSize": 11},
            "legend": {"labelColor": TINTA, "titleColor": TINTA,
                       "labelFontSize": 10, "titleFontSize": 11},
        },
    }


def spek_peta(geo: dict, panel: pd.DataFrame, variabel: str, tahun: int) -> dict:
    """Choropleth 35 kabupaten/kota untuk satu variabel di satu tahun.

    Skala warna dipilih dari TUGAS variabelnya, bukan seragam:
      besaran   -> satu hue biru terang-ke-gelap, nol mendekati warna latar
      polaritas -> biru <-> merah dengan abu-abu netral di nol, domainMid=0

    domainMid=0 itu yang membuat abu-abu benar-benar jatuh di nol. Tanpanya,
    skala diverging akan menempatkan tengahnya di tengah data — sehingga
    "tidak ada perubahan" bisa tergambar merah, dan pembaca menyimpulkan
    kenaikan di daerah yang sebenarnya tidak berubah.
    """
    label, tugas = VARIABEL_PETA[variabel]
    d = panel[panel["tahun"] == tahun][
        ["kode_wilayah", "nama_wilayah", variabel]
    ].dropna(subset=[variabel])

    if tugas == "polaritas":
        # Bukan `max() or 1`: NaN bernilai benar di Python, jadi `or` tidak
        # pernah jalan dan domainnya jadi [nan, nan] — gagal saat merender.
        batas = float(d[variabel].abs().max()) if len(d) else 1.0
        skala = {"scheme": None, "range": DIVERGING,
                 "domain": [-batas, batas], "domainMid": 0, "type": "linear"}
    else:
        skala = {"range": RAMPA_BIRU, "type": "linear"}

    s = _dasar(f"{label} — {tahun}", tinggi=430)
    s["data"] = {"values": geo, "format": {"type": "json", "property": "features"}}
    s["transform"] = [{
        "lookup": "properties.kode_wilayah",
        "from": {"data": {"values": _bersih(d.to_dict("records"))},
                 "key": "kode_wilayah", "fields": ["nama_wilayah", variabel]},
    }]
    s["projection"] = {"type": "mercator"}
    s["mark"] = {"type": "geoshape", "stroke": "#fcfcfb", "strokeWidth": 0.6}
    s["encoding"] = {
        "color": {"field": variabel, "type": "quantitative",
                  "scale": skala, "legend": {"title": label, "orient": "right"}},
        "tooltip": [
            {"field": "nama_wilayah", "type": "nominal", "title": "Daerah"},
            {"field": variabel, "type": "quantitative", "title": label,
             "format": ",.2f"},
        ],
    }
    return s


def spek_tren(panel: pd.DataFrame, daerah: list[str], variabel: str,
              label: str, satuan: str, warna_daerah=None) -> dict:
    """Satu variabel, beberapa daerah, SATU sumbu Y.

    Satu variabel per grafik itu disengaja. UMK riil (juta rupiah) dan TPT
    (persen) tidak pernah digambar di grafik yang sama dengan dua sumbu:
    grafik dua sumbu bisa dibuat menunjukkan hubungan apa pun hanya dengan
    menggeser salah satu skalanya, dan pembaca tidak punya cara mengetahui
    skala mana yang dipilih.
    """
    d = panel[panel["nama_wilayah"].isin(daerah)][
        ["nama_wilayah", "tahun", variabel]
    ].dropna(subset=[variabel])

    # Warna dari daerah yang digambar, dijamin berbeda satu sama lain.
    # Lihat warna_seri() untuk alasan kenapa bukan dari seluruh 35 daerah.
    if warna_daerah is None:
        warna_daerah = warna_seri(daerah)
    domain = sorted(daerah)
    rentang = [warna_daerah[x] for x in domain]

    # 300 px terlalu mepet: sembilan tahun, legenda dua kolom di atas, dan
    # label di ujung garis semuanya berebut ruang vertikal yang sama.
    s = _dasar(f"{label} ({satuan})", tinggi=360)
    s["data"] = {"values": _bersih(d.to_dict("records"))}
    s["layer"] = [
        # Arsiran 2020-2021: dua tahun itu tidak boleh dibaca sebagai normal.
        {"data": {"values": [{"mulai": 2019.5, "akhir": 2021.5}]},
         "mark": {"type": "rect", "fill": "#e34948", "opacity": 0.07},
         "encoding": {"x": {"field": "mulai", "type": "quantitative"},
                      "x2": {"field": "akhir"}}},
        {"mark": {"type": "line", "strokeWidth": 2, "point": {"size": 45}},
         "encoding": {
             "x": {"field": "tahun", "type": "quantitative",
                   "axis": {"format": "d", "title": "tahun",
                            "values": list(range(TAHUN_AWAL, TAHUN_AKHIR + 1))},
                   "scale": {"domain": [TAHUN_AWAL - 0.3, TAHUN_AKHIR + 0.3],
                             "nice": False}},
             "y": {"field": variabel, "type": "quantitative",
                   "axis": {"title": satuan}, "scale": {"zero": False}},
             # Warna mengikuti NAMA daerah, bukan urutannya di daftar. Jadi
             # menghapus satu daerah dari pilihan tidak mengubah warna yang
             # tersisa.
             "color": {"field": "nama_wilayah", "type": "nominal",
                       "scale": {"domain": domain, "range": rentang},
                       "legend": {"title": "Daerah", "orient": "top",
                                  "columns": 2} if len(daerah) > 1 else None},
             "tooltip": [
                 {"field": "nama_wilayah", "type": "nominal", "title": "Daerah"},
                 {"field": "tahun", "type": "quantitative", "format": "d"},
                 {"field": variabel, "type": "quantitative", "title": label,
                  "format": ",.2f"},
             ],
         }},
        # ENCODING KEDUA. Nama daerah ditulis di ujung kanan garisnya, jadi
        # identitas tidak bergantung pada warna sendirian — perlu karena
        # warna seri bisa bergeser kalau pilihannya berubah (lihat
        # warna_seri), dan karena pembaca dengan buta warna tidak boleh
        # harus mencocokkan legenda.
        {"data": {"values": _bersih(
            d.sort_values("tahun").groupby("nama_wilayah", as_index=False).last()
             .assign(label=lambda x: x["nama_wilayah"].map(singkat))
             .to_dict("records"))},
         "mark": {"type": "text", "align": "left", "dx": 7, "fontSize": 10,
                  "fontWeight": 500},
         "encoding": {
             "x": {"field": "tahun", "type": "quantitative"},
             "y": {"field": variabel, "type": "quantitative",
                   "scale": {"zero": False}},
             "text": {"field": "label", "type": "nominal"},
             "color": {"field": "nama_wilayah", "type": "nominal",
                       "scale": {"domain": domain, "range": rentang},
                       "legend": None},
         }},
    ]
    # Ruang di kanan untuk label; tanpa ini nama daerah terpotong.
    # Dipasang ke SEMUA layer — lihat samakan_skala().
    samakan_skala(s, "x", {"domain": [TAHUN_AWAL - 0.3, TAHUN_AKHIR + 2.0],
                           "nice": False, "zero": False})
    return s


def spek_scatter(hasil: pd.DataFrame) -> dict:
    """Perubahan kumulatif: pertumbuhan UMK riil vs perubahan TPT.

    Warna mengikuti POLARITAS penyimpangan, bukan identitas daerah:
    merah = TPT lebih tinggi daripada pola, biru = lebih rendah, abu-abu =
    di dalam pola, abu-abu terang = di zona kebisingan Sakernas.

    Daerah di zona kebisingan tetap digambar supaya pembaca melihat berapa
    banyak — tetapi tidak diberi nama, supaya tidak ikut terbaca sebagai
    temuan. Jumlahnya besar, dan menyembunyikannya akan membuat sebaran data
    terlihat lebih informatif daripada kenyataannya.
    """
    d = hasil.copy()

    def kelompok(r):
        if r["di_zona_kebisingan"]:
            return "di zona kebisingan Sakernas"
        if not r["menyimpang"]:
            return "di dalam pola provinsi"
        return ("TPT lebih tinggi dari pola" if r["residu"] > 0
                else "TPT lebih rendah dari pola")

    d["kelompok"] = d.apply(kelompok, axis=1)
    urutan = ["TPT lebih tinggi dari pola", "TPT lebih rendah dari pola",
              "di dalam pola provinsi", "di zona kebisingan Sakernas"]
    warna = [POLE_MERAH, POLE_BIRU, NETRAL_GELAP, NETRAL]

    s = _dasar(f"Perubahan kumulatif {TAHUN_AWAL}–{TAHUN_AKHIR}, "
               "35 kabupaten/kota", tinggi=460)
    # Hanya kolom yang dipakai grafik dikirim. Mengirim seluruh kolom berarti
    # NaN dari kolom yang tidak dipakai pun ikut dan menggagalkan JSON.
    kol = ["nama_wilayah", "pertumbuhan_umk_riil", "delta_tpt", "delta_tpak",
           "residu_sd", "menyimpang", "kelompok"]
    s["data"] = {"values": _bersih(d[kol].to_dict("records"))}
    s["layer"] = [
        # Pita kebisingan Sakernas, digambar lebih dulu supaya di belakang titik.
        {"data": {"values": [{"bawah": -AMBANG_KEBISINGAN_PP,
                              "atas": AMBANG_KEBISINGAN_PP}]},
         "mark": {"type": "rect", "fill": PITA_KEBISINGAN, "opacity": 0.10},
         "encoding": {"y": {"field": "bawah", "type": "quantitative"},
                      "y2": {"field": "atas"}}},
        {"data": {"values": [{"nol": 0}]},
         "mark": {"type": "rule", "stroke": "#b0b0ab", "strokeWidth": 1},
         "encoding": {"y": {"field": "nol", "type": "quantitative"}}},
        {"mark": {"type": "point", "filled": True, "size": 110,
                  "stroke": "#fcfcfb", "strokeWidth": 1.2},
         "encoding": {
             "x": {"field": "pertumbuhan_umk_riil", "type": "quantitative",
                   "title": f"pertumbuhan UMK riil kumulatif (%)",
                   "scale": {"zero": False, "nice": True}},
             "y": {"field": "delta_tpt", "type": "quantitative",
                   "title": "perubahan TPT (poin persen)",
                   "scale": {"zero": False, "nice": True}},
             "color": {"field": "kelompok", "type": "nominal",
                       "scale": {"domain": urutan, "range": warna},
                       "legend": {"title": None, "orient": "top",
                                  "columns": 1, "labelLimit": 300}},
             "tooltip": [
                 {"field": "nama_wilayah", "type": "nominal", "title": "Daerah"},
                 {"field": "pertumbuhan_umk_riil", "type": "quantitative",
                  "title": "UMK riil (%)", "format": ",.2f"},
                 {"field": "delta_tpt", "type": "quantitative",
                  "title": "perubahan TPT (pp)", "format": ",.2f"},
                 {"field": "delta_tpak", "type": "quantitative",
                  "title": "perubahan TPAK (pp)", "format": ",.2f"},
                 {"field": "residu_sd", "type": "quantitative",
                  "title": "residu / SD", "format": ",.2f"},
             ],
         }},
    ]

    # Nama daerah HANYA untuk yang menyimpang. Memberi nama semuanya akan
    # membuat 35 label bertumpuk dan tidak terbaca. Yang 11 pun masih bisa
    # bertabrakan, jadi dipisah ke atas dan bawah titik — lihat tempatkan_label().
    tampil = d[d["menyimpang"]].copy()
    tampil["label"] = tampil["nama_wilayah"].map(singkat)
    baris = _bersih(tampil[["pertumbuhan_umk_riil", "delta_tpt", "label"]]
                    .to_dict("records"))
    for dy, kelompok in tempatkan_label(baris, "pertumbuhan_umk_riil",
                                        "delta_tpt"):
        s["layer"].append(
            {"data": {"values": kelompok},
             "mark": {"type": "text", "align": "left", "dx": 8, "dy": dy,
                      "fontSize": 9.5, "color": TINTA},
             "encoding": {
                 "x": {"field": "pertumbuhan_umk_riil", "type": "quantitative"},
                 "y": {"field": "delta_tpt", "type": "quantitative"},
                 "text": {"field": "label", "type": "nominal"},
             }})
    # Pita kebisingan dan garis nol memakai mark rect/rule, yang menyumbang
    # default zero:true ke skala gabungan dan menggeser seluruh sumbu Y.
    samakan_skala(s, "x", {"zero": False, "nice": True})
    samakan_skala(s, "y", {"zero": False, "nice": True})
    return s


def spek_batang_kumulatif(hasil: pd.DataFrame, variabel: str,
                          label: str) -> dict:
    """Peringkat 35 daerah untuk satu variabel kumulatif.

    Batang, bukan titik, karena yang dibandingkan adalah besaran dengan dasar
    nol yang bermakna. Diurutkan nilainya, bukan menurut nama daerah: pembaca
    mencari "siapa tertinggi", bukan "di mana Cilacap secara alfabetis".
    """
    d = hasil[["nama_wilayah", variabel, "di_zona_kebisingan"]].dropna().copy()
    # Sumbu Y dipendekkan jadi "Kab. X" seperti di grafik lain; nama penuh
    # tetap dipakai di tooltip supaya tidak ada yang hilang.
    d["label"] = d["nama_wilayah"].map(singkat)
    polaritas = d[variabel].min() < 0

    if polaritas:
        batas = float(d[variabel].abs().max() or 1)
        skala = {"range": DIVERGING, "domain": [-batas, batas],
                 "domainMid": 0, "type": "linear"}
    else:
        skala = {"range": RAMPA_BIRU, "type": "linear"}

    # 22 px per baris. Angka ini dari pengukuran di dashboard yang tayang,
    # bukan perkiraan: pada 17 px, tinggi total 595 px menyisakan 465 px untuk
    # 35 baris setelah judul dan sumbu, jadi jaraknya 13,8 px untuk teks
    # setinggi 13 px — celah 0,8 px, dan satu pasang label bertindih.
    # 22 px memberi sekitar 18 px per baris, celah 5 px.
    s = _dasar(label, tinggi=max(360, 22 * len(d)))
    s["data"] = {"values": _bersih(d.to_dict("records"))}
    s["mark"] = {"type": "bar", "cornerRadiusEnd": 4, "height": {"band": 0.72}}
    s["encoding"] = {
        "y": {"field": "label", "type": "nominal", "title": None,
              "sort": {"field": variabel, "order": "descending"},
              "axis": {"labelFontSize": 9.5, "labelLimit": 200}},
        "x": {"field": variabel, "type": "quantitative", "title": label},
        "color": {"field": variabel, "type": "quantitative",
                  "scale": skala, "legend": None},
        "tooltip": [
            {"field": "nama_wilayah", "type": "nominal", "title": "Daerah"},
            {"field": variabel, "type": "quantitative", "title": label,
             "format": ",.2f"},
            {"field": "di_zona_kebisingan", "type": "nominal",
             "title": "Di zona kebisingan"},
        ],
    }
    return s


def tabel_hasil(hasil: pd.DataFrame) -> pd.DataFrame:
    """Tampilan tabel — WAJIB ada, bukan pelengkap.

    Dua alasan. Pertama, tiga warna di palet kategorikal berada di bawah
    kontras 3:1 pada latar terang, dan aturan palet mewajibkan "relief"
    berupa label terlihat atau tampilan tabel. Kedua, pembaca yang tidak
    bisa membedakan warna sama sekali tetap harus bisa mendapatkan seluruh
    isi grafik.
    """
    kol = {
        "nama_wilayah": "Daerah",
        "pertumbuhan_umk_riil": "UMK riil (%)",
        "delta_tpt": "Δ TPT (pp)",
        "delta_tpak": "Δ TPAK (pp)",
        "residu_sd": "residu / SD",
        "label_kuadran": "Posisi",
        "menyimpang": "Menyimpang",
    }
    d = hasil[list(kol)].rename(columns=kol).copy()
    for c in ["UMK riil (%)", "Δ TPT (pp)", "Δ TPAK (pp)", "residu / SD"]:
        d[c] = d[c].round(2)
    return d.sort_values("residu / SD", ascending=False).reset_index(drop=True)
