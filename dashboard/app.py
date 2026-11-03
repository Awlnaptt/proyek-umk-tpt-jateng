"""Dashboard Streamlit — UMK riil & TPT Jawa Tengah.

Jalankan: streamlit run dashboard/app.py
Status: KERANGKA. Panel keterbatasan sudah final dan TIDAK boleh dihapus.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))
from konfigurasi import PANEL_FINAL  # noqa: E402

st.set_page_config(page_title="UMK Riil & TPT Jawa Tengah", layout="wide")


@st.cache_data
def muat():
    if not PANEL_FINAL.exists():
        return None
    return pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})


st.title("UMK Riil & Tingkat Pengangguran Terbuka — Jawa Tengah, 2015–2025")

panel = muat()
if panel is None:
    st.warning("Panel final belum ada. Jalankan `python src/gabung.py` lebih dulu.")
    st.stop()

# --- Panel keterbatasan: permanen, di atas, tidak di footer ---
with st.container(border=True):
    st.markdown(
        "**Cara membaca dashboard ini.** Ini analisis deskriptif, bukan kausal. "
        "UMK ditetapkan dengan mempertimbangkan kondisi ekonomi daerah, sehingga UMK dan TPT "
        "sama-sama dipengaruhi faktor yang sama — pola di sini tidak boleh dibaca sebagai "
        "\"UMK menyebabkan perubahan TPT\". TPT berasal dari survei sampel, sehingga perubahan "
        "0,1–0,3 poin persen antar tahun tidak dapat dibedakan dari derau. "
        "UMK riil dideflasi dengan IHK provinsi, bukan IHK per daerah. "
        "Periode 2020–2021 terdistorsi pandemi."
    )

tab1, tab2, tab3 = st.tabs(["Peta", "Tren per daerah", "Perubahan UMK vs TPT"])

with tab1:
    st.info("TODO: choropleth dengan data/raw/geo/kabkota_jateng.geojson")

with tab2:
    daerah = st.multiselect(
        "Pilih kabupaten/kota",
        sorted(panel["nama_wilayah"].unique()),
        default=sorted(panel["nama_wilayah"].unique())[:3],
    )
    if daerah:
        subset = panel[panel["nama_wilayah"].isin(daerah)]
        kiri, kanan = st.columns(2)
        with kiri:
            st.subheader("UMK riil")
            st.line_chart(subset.pivot(index="tahun", columns="nama_wilayah", values="umk_riil"))
        with kanan:
            st.subheader("TPT (%)")
            st.line_chart(subset.pivot(index="tahun", columns="nama_wilayah", values="tpt"))

with tab3:
    st.info("TODO: scatter pertumbuhan_umk_riil vs delta_tpt, dengan slider tahun dan pilihan lag 0/1/2")
