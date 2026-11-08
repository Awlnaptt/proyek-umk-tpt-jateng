"""Dashboard Streamlit — UMK riil & penyerapan tenaga kerja Jawa Tengah.

Jalankan dari akar repo:  streamlit run dashboard/app.py

Berkas ini SENGAJA tipis. Semua penyiapan data dan spesifikasi grafik ada di
src/sajikan.py, yang diuji 62 tes di tests/test_sajikan.py. Streamlit tidak
bisa diuji otomatis, jadi apa pun yang bisa salah ditaruh di tempat yang bisa.

Kalau menambah grafik: tulis pembuat speknya di src/sajikan.py beserta tesnya,
lalu panggil dari sini. Jangan menulis spesifikasi grafik langsung di berkas ini.
"""
import sys
from pathlib import Path

import streamlit as st

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "src"))

from konfigurasi import TAHUN_AWAL, TAHUN_AKHIR, JUMLAH_WILAYAH  # noqa: E402
from analisis import AMBANG_KEBISINGAN_PP, AMBANG_RESIDU_SD  # noqa: E402
import sajikan  # noqa: E402

st.set_page_config(page_title="UMK Riil & Penyerapan Tenaga Kerja Jawa Tengah",
                   layout="wide")


@st.cache_data
def muat_semua():
    panel = sajikan.muat_panel()
    return panel, sajikan.muat_hasil_outlier(), sajikan.muat_geojson()


st.title("UMK Riil & Penyerapan Tenaga Kerja")
st.caption(f"{JUMLAH_WILAYAH} kabupaten/kota Jawa Tengah, {TAHUN_AWAL}–{TAHUN_AKHIR} "
           "· sumber: BPS Provinsi Jawa Tengah")

try:
    panel, hasil, geo = muat_semua()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

# ==========================================================================
# Panel keterbatasan — PERMANEN, di atas, bukan di footer.
# Pembaca yang hanya melihat grafik akan menyimpulkan sebab-akibat dari
# korelasi. Menaruh peringatan ini di footer berarti menaruhnya di tempat
# yang tidak dibaca.
# ==========================================================================
with st.container(border=True):
    st.markdown(
        f"""**Cara membaca dashboard ini — baca sebelum menafsirkan grafik apa pun.**

1. **Ini deskriptif, bukan kausal.** UMK ditetapkan dengan mempertimbangkan
   kondisi ekonomi daerah, sehingga UMK dan penyerapan tenaga kerja sama-sama
   dipengaruhi faktor yang sama. Pola di sini **tidak boleh** dibaca sebagai
   "UMK menyebabkan perubahan pengangguran".
2. **Pola provinsi hampir tidak ada.** Hubungan lintas daerah antara
   pertumbuhan UMK riil dan perubahan TPT hanya menjelaskan **1,7%** variasinya.
   Jadi "menyimpang" di sini berarti *perubahan TPT-nya jauh dari rata-rata
   provinsi* — bukan menyimpang dari suatu hubungan, karena hubungan itu
   terlalu lemah untuk disimpangi.
3. **TPT dari survei sampel.** Perubahan di bawah **{AMBANG_KEBISINGAN_PP} poin
   persen** tidak dapat dibedakan dari galat sampel Sakernas, dan digambar di
   pita kuning. Daerah di dalam pita tidak dibahas sebagai temuan.
4. **TPT turun belum tentu kabar baik.** TPT bisa turun karena orang berhenti
   mencari kerja. Karena itu TPAK selalu ditampilkan berdampingan. *(Pada
   periode ini TPAK naik di ke-{JUMLAH_WILAYAH} daerah, jadi setiap penurunan
   TPT nyata.)*
5. **Satu nilai dikoreksi.** UMK Kabupaten Klaten 2024 memakai SK Gubernur
   561/57 Th 2023 (Rp 2.244.012), bukan tabel BPS (Rp 2.224.012) yang tidak
   konsisten dengan angka BPS 2025-nya sendiri.
6. **2020–2021 terdistorsi pandemi** dan diarsir merah di setiap grafik tren.

Keterbatasan lengkap: `docs/keterbatasan.md` (16 butir) ·
definisi "menyimpang": `docs/definisi_outlier.md`"""
    )

semua_daerah = sorted(panel["nama_wilayah"].unique())
# Warna dihitung per grafik dari daerah yang dipilih, bukan sekali dari 35
# daerah: lihat sajikan.warna_seri() untuk alasannya.

tab_peta, tab_tren, tab_ubah, tab_tabel = st.tabs(
    ["Peta", "Tren per daerah", "Perubahan kumulatif", "Tabel & unduh"])

# --------------------------------------------------------------------------
with tab_peta:
    if geo is None:
        st.warning("GeoJSON belum disiapkan. Jalankan:\n\n"
                   "`python src/siapkan_geo.py \"<path>/kabkota_jateng.geojson\"`")
    else:
        kiri, kanan = st.columns([2, 1])
        with kiri:
            pilihan = {v: lbl for v, (lbl, _) in sajikan.VARIABEL_PETA.items()}
            var = st.selectbox("Variabel", list(pilihan),
                              format_func=lambda v: pilihan[v])
        with kanan:
            # st.stop() DILARANG di sini: ia menghentikan seluruh skrip, jadi
            # tab Tren, Perubahan kumulatif dan Tabel ikut hilang dari layar.
            ada = sorted(panel.loc[panel[var].notna(), "tahun"].unique())
            tahun = st.select_slider("Tahun", options=[int(t) for t in ada],
                                     value=int(ada[-1])) if ada else None

    if geo is not None and tahun is None:
        st.warning(f"Tidak ada data untuk {pilihan[var]}.")
    elif geo is not None:
        _, tugas = sajikan.VARIABEL_PETA[var]
        if tugas == "polaritas":
            st.caption("Skala biru–merah dengan abu-abu tepat di nol: abu-abu "
                       "berarti tidak ada perubahan, bukan perubahan sedang.")
        else:
            st.caption("Skala satu warna, terang ke gelap: makin gelap makin besar.")

        st.vega_lite_chart(sajikan.spek_peta(geo, panel, var, tahun),
                           use_container_width=True)

        kurang = sorted(set(panel["tahun"].unique()) - set(ada))
        if kurang:
            st.caption(f"Tahun tanpa data untuk variabel ini: "
                       f"{', '.join(map(str, kurang))}.")

# --------------------------------------------------------------------------
with tab_tren:
    daerah = st.multiselect(
        f"Pilih kabupaten/kota (maksimal {sajikan.MAKS_SERI})",
        semua_daerah,
        default=["Kota Semarang", "Kabupaten Klaten"]
        if "Kota Semarang" in semua_daerah else semua_daerah[:2],
        max_selections=sajikan.MAKS_SERI,
    )
    st.caption(
        f"Dibatasi {sajikan.MAKS_SERI} daerah karena palet warnanya divalidasi "
        f"untuk {sajikan.MAKS_SERI} seri. Seri keenam berarti membuat warna baru "
        "sendiri, dan itu merusak jaminan keterbacaannya bagi pembaca buta warna."
    )

    if not daerah:
        st.info("Pilih setidaknya satu daerah.")
    else:
        st.markdown(
            "**Tiga grafik terpisah, bukan satu grafik dua sumbu.** Grafik "
            "dua sumbu Y bisa dibuat menunjukkan hubungan apa pun hanya dengan "
            "menggeser salah satu skalanya, dan pembaca tidak punya cara "
            "mengetahui skala mana yang dipilih."
        )
        for var, label, satuan in [
            ("umk_riil", "UMK riil", f"Rp/bulan, harga {TAHUN_AWAL}"),
            ("tpt", "Tingkat Pengangguran Terbuka", "%"),
            ("tpak", "Tingkat Partisipasi Angkatan Kerja", "%"),
        ]:
            st.vega_lite_chart(
                sajikan.spek_tren(panel, daerah, var, label, satuan),
                use_container_width=True)

        st.caption(
            "Baca TPT dan TPAK bersama. TPT yang turun bersamaan dengan TPAK "
            "yang turun berarti orang berhenti mencari kerja, bukan mendapat "
            "pekerjaan — itu bukan perbaikan."
        )

# --------------------------------------------------------------------------
with tab_ubah:
    if hasil is None:
        st.warning("`data/processed/hasil_outlier.csv` belum ada. "
                   "Jalankan `notebooks/02_analisis.ipynb` lebih dulu.")
    else:
        n_simpang = int(hasil["menyimpang"].sum())
        n_bising = int(hasil["di_zona_kebisingan"].sum())
        a, b, c = st.columns(3)
        a.metric("Daerah dianalisis", JUMLAH_WILAYAH)
        b.metric("Menyimpang", n_simpang,
                 help=f"|residu| > {AMBANG_RESIDU_SD} SD DAN "
                      f"|ΔTPT| ≥ {AMBANG_KEBISINGAN_PP} pp")
        c.metric("Di zona kebisingan", n_bising,
                 help="Perubahan TPT tidak dapat dibedakan dari galat sampel")

        st.vega_lite_chart(sajikan.spek_scatter(hasil), use_container_width=True)
        st.caption(
            "Daerah di zona kebisingan tetap digambar tetapi tidak diberi nama. "
            "Membuangnya akan membuat sebaran data terlihat lebih informatif "
            "daripada kenyataannya; memberinya nama akan membuatnya ikut terbaca "
            "sebagai temuan."
        )

        st.divider()
        var = st.radio(
            "Peringkat 35 daerah",
            ["pertumbuhan_umk_riil", "delta_tpt", "delta_tpak"],
            format_func=lambda v: {
                "pertumbuhan_umk_riil": f"Pertumbuhan UMK riil kumulatif (%)",
                "delta_tpt": "Perubahan TPT (poin persen)",
                "delta_tpak": "Perubahan TPAK (poin persen)",
            }[v],
            horizontal=True,
        )
        st.vega_lite_chart(
            sajikan.spek_batang_kumulatif(
                hasil, var,
                {"pertumbuhan_umk_riil": "Pertumbuhan UMK riil kumulatif (%)",
                 "delta_tpt": "Perubahan TPT (poin persen)",
                 "delta_tpak": "Perubahan TPAK (poin persen)"}[var]),
            use_container_width=True)

# --------------------------------------------------------------------------
with tab_tabel:
    # Tampilan tabel BUKAN pelengkap. Tiga warna di palet berada di bawah
    # kontras 3:1 pada latar terang, dan aturan palet mewajibkan tabel atau
    # label terlihat sebagai gantinya. Pembaca yang tidak bisa membedakan
    # warna sama sekali tetap harus bisa mendapatkan seluruh isi grafik.
    if hasil is None:
        st.warning("Jalankan `notebooks/02_analisis.ipynb` lebih dulu.")
    else:
        st.markdown("**Seluruh isi grafik di atas, dalam bentuk angka.**")
        tabel = sajikan.tabel_hasil(hasil)
        st.dataframe(tabel, use_container_width=True, hide_index=True)
        st.download_button(
            "Unduh hasil deteksi (CSV)",
            tabel.to_csv(index=False).encode("utf-8"),
            file_name="hasil_outlier.csv", mime="text/csv")

        st.divider()
        st.markdown("**Panel lengkap 315 baris.**")
        st.dataframe(panel, use_container_width=True, hide_index=True,
                     height=300)
        st.download_button(
            "Unduh panel lengkap (CSV)",
            panel.to_csv(index=False).encode("utf-8"),
            file_name="panel_umk_tpt.csv", mime="text/csv")
