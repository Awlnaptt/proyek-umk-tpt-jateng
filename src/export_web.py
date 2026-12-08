"""Precompute semua spek Vega-Lite (lewat sajikan.py yang sudah diuji 62 tes)
jadi file JSON statis untuk docs/ — situs statis HTML/CSS/JS, pengganti
dashboard Streamlit. TIDAK menduplikasi logika: setiap spek dibuat oleh
fungsi sajikan.py yang sama persis dipakai dashboard, lalu geojson-nya
(1,2 MB) diganti jadi referensi url supaya tidak diulang di tiap file.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sajikan  # noqa: E402
from konfigurasi import AKAR, PANEL_FINAL  # noqa: E402

DOCS = AKAR / "docs"
DOCS_DATA = DOCS / "data"
DOCS_DATA.mkdir(parents=True, exist_ok=True)
(DOCS_DATA / "peta").mkdir(exist_ok=True)


def tempel_url_geo(spek: dict) -> dict:
    """Ganti geojson inline (data.values) jadi url ke data/geo.json.

    Isi & format lookup-nya tidak berubah, cuma sumbernya: dari "values" (array
    penuh, diulang di tiap spek) ke "url" (satu file, dipakai bareng semua
    peta). Vega-Lite memperlakukan keduanya identik saat merender.
    """
    spek["data"] = {"url": "data/geo.json", "format": spek["data"]["format"]}
    return spek


def main() -> None:
    panel, hasil, geo = sajikan.muat_panel(), sajikan.muat_hasil_outlier(), sajikan.muat_geojson()
    if geo is None:
        raise SystemExit("GeoJSON tidak ditemukan di data/raw/geo/kabkota_jateng.geojson")
    if hasil is None:
        raise SystemExit("data/processed/hasil_outlier.csv tidak ditemukan.")

    (DOCS_DATA / "geo.json").write_text(json.dumps(geo), encoding="utf-8")
    shutil.copy(PANEL_FINAL, DOCS_DATA / "panel.csv")

    # --- Peta: satu spek per (variabel, tahun) yang punya data ---------------
    peta_meta = {}
    for var, (label, tugas) in sajikan.VARIABEL_PETA.items():
        ada = sorted(int(t) for t in panel.loc[panel[var].notna(), "tahun"].unique())
        peta_meta[var] = {"label": label, "tugas": tugas, "tahun": ada}
        for tahun in ada:
            spek = tempel_url_geo(sajikan.spek_peta(geo, panel, var, tahun))
            (DOCS_DATA / "peta" / f"{var}_{tahun}.json").write_text(
                json.dumps(spek), encoding="utf-8"
            )
    (DOCS_DATA / "peta_meta.json").write_text(json.dumps(peta_meta), encoding="utf-8")

    # --- Perubahan kumulatif: scatter tetap, bar per variabel ----------------
    (DOCS_DATA / "scatter.json").write_text(
        json.dumps(sajikan.spek_scatter(hasil)), encoding="utf-8"
    )
    label_var = {
        "pertumbuhan_umk_riil": "Pertumbuhan UMK riil kumulatif (%)",
        "delta_tpt": "Perubahan TPT (poin persen)",
        "delta_tpak": "Perubahan TPAK (poin persen)",
    }
    for var, label in label_var.items():
        spek = sajikan.spek_batang_kumulatif(hasil, var, label)
        (DOCS_DATA / f"bar_{var}.json").write_text(json.dumps(spek), encoding="utf-8")

    from analisis import AMBANG_KEBISINGAN_PP, AMBANG_RESIDU_SD
    from konfigurasi import JUMLAH_WILAYAH, TAHUN_AWAL, TAHUN_AKHIR

    ringkasan = {
        "jumlah_wilayah": JUMLAH_WILAYAH,
        "n_simpang": int(hasil["menyimpang"].sum()),
        "n_bising": int(hasil["di_zona_kebisingan"].sum()),
        "ambang_kebisingan_pp": AMBANG_KEBISINGAN_PP,
        "ambang_residu_sd": AMBANG_RESIDU_SD,
        "tahun_awal": TAHUN_AWAL,
        "tahun_akhir": TAHUN_AKHIR,
    }
    (DOCS_DATA / "ringkasan.json").write_text(json.dumps(ringkasan), encoding="utf-8")

    # --- Tabel & unduh ---------------------------------------------------
    tabel = sajikan.tabel_hasil(hasil)
    tabel.to_json(DOCS_DATA / "tabel_hasil.json", orient="records")
    tabel.to_csv(DOCS_DATA / "hasil_outlier.csv", index=False)

    # --- Metadata untuk tab Tren (daerah, warna, dsb) -------------------
    meta_tren = {
        "semua_daerah": sorted(panel["nama_wilayah"].unique().tolist()),
        "seri": sajikan.SERI,
        "maks_seri": sajikan.MAKS_SERI,
        "tahun_awal": TAHUN_AWAL,
        "tahun_akhir": TAHUN_AKHIR,
    }
    (DOCS_DATA / "meta_tren.json").write_text(json.dumps(meta_tren), encoding="utf-8")

    n_peta = sum(len(v["tahun"]) for v in peta_meta.values())
    print(f"Selesai: {n_peta} spek peta, 1 scatter, {len(label_var)} bar, "
          f"1 tabel, 1 panel.csv -> {DOCS_DATA}")


if __name__ == "__main__":
    main()
