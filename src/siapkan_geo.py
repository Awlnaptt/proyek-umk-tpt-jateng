"""Sekali jalan: GeoJSON kabupaten/kota -> GeoJSON ringkas siap dashboard.

    python src/siapkan_geo.py "C:/Users/ASUS/Downloads/Provinsi Jawa Tengah-KAB_KOTA.geojson"

Tiga hal yang dikerjakan:

1. Saring ke Jawa Tengah (kode provinsi 33) kalau sumbernya se-Indonesia.
2. Normalkan kode wilayah. Sumbernya memakai "33.01"; project memakai "3301".
3. Perkecil berkas dengan MEMBULATKAN koordinat, bukan menyederhanakan garis.

KENAPA DIBULATKAN, BUKAN DISEDERHANAKAN
---------------------------------------
Penyederhanaan garis (Douglas-Peucker) memproses tiap poligon sendiri-sendiri,
sehingga dua kabupaten yang berbatasan bisa kehilangan titik yang berbeda di
batas bersamanya — hasilnya celah dan tumpang tindih di peta.

Pembulatan koordinat tidak punya masalah itu: titik yang sama persis di dua
poligon dibulatkan ke nilai yang sama persis, jadi batas bersama tetap
bertemu. Tiga desimal kira-kira 111 meter, jauh di bawah yang bisa dibedakan
mata pada peta seukuran provinsi.

Pada data Jawa Tengah: 337.807 titik / 12,1 MB menjadi 71.336 titik / 1,2 MB.
Dashboard Streamlit membaca ulang berkas ini setiap render, jadi selisih
12 MB vs 1,2 MB terasa langsung.

MASUKAN BERUPA SHAPEFILE
------------------------
Skrip ini hanya membaca GeoJSON, tanpa geopandas. Kalau yang kamu punya
shapefile (.shp), unduh versi GeoJSON-nya saja dari https://batas-admin.geoit.dev/
dengan memilih Jawa Tengah dan tingkat Kabupaten/Kota — jauh lebih ringan
daripada mengonversi SHP 340 MB se-Indonesia.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from konfigurasi import DATA_RAW, JUMLAH_WILAYAH, PREFIKS_JATENG
from bersihkan import muat_master_wilayah

KELUARAN = DATA_RAW / "geo" / "kabkota_jateng.geojson"
DESIMAL_BAWAAN = 3


def ambil_properti(prop: dict, *nama: str):
    """Ambil properti tanpa peduli huruf besar-kecil.

    Sumber yang berbeda memakai kapitalisasi berbeda untuk properti yang sama:
    shapefile aslinya memakai KODE_KK, hasil unduhan dari geoit.dev memakai
    kode_kk. Keduanya harus jalan.
    """
    kecil = {k.lower(): v for k, v in prop.items()}
    for n in nama:
        if n.lower() in kecil:
            return kecil[n.lower()]
    return None


# Dua bentuk yang sah di sumber geo: "33.01" (dengan titik) atau "3301" (tanpa).
# Polanya diperiksa SEBELUM titik dibuang, karena sesudahnya "3.301" dan "33.01"
# sama-sama menjadi "3301" — padahal yang pertama bentuknya salah dan menandakan
# sumbernya berubah. Validasi sesudah-strip tidak bisa membedakan keduanya.
POLA_KODE = re.compile(r"^\d{2}\.\d{2}$|^\d{4}$")


def normalkan_kode(kode) -> str:
    """'33.01' -> '3301'. Menerima juga '3301' yang sudah bersih."""
    teks = str(kode).strip()
    if not POLA_KODE.fullmatch(teks):
        raise ValueError(
            f"Kode wilayah bukan 4 digit atau NN.NN: {kode!r}. "
            "Sumber geo kemungkinan berubah formatnya — periksa manual."
        )
    return teks.replace(".", "")


def bulatkan(koordinat, desimal: int):
    """Bulatkan koordinat dan buang titik berurutan yang jadi identik."""
    if koordinat and isinstance(koordinat[0], (int, float)):
        return [round(koordinat[0], desimal), round(koordinat[1], desimal)]

    hasil = [bulatkan(c, desimal) for c in koordinat]

    # Kalau ini cincin (deret titik), rapatkan titik kembar dan tutup cincinnya.
    if hasil and isinstance(hasil[0], list) and hasil[0] \
            and isinstance(hasil[0][0], (int, float)):
        cincin = [hasil[0]]
        for t in hasil[1:]:
            if t != cincin[-1]:
                cincin.append(t)
        if len(cincin) < 4:
            return hasil                      # terlalu pendek, kembalikan apa adanya
        if cincin[0] != cincin[-1]:
            cincin.append(cincin[0])
        return cincin
    return hasil


def hitung_titik(geometri: dict) -> int:
    n = 0

    def rek(x):
        nonlocal n
        if x and isinstance(x[0], (int, float)):
            n += 1
            return
        for y in x:
            rek(y)

    rek(geometri["coordinates"])
    return n


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("geojson", help="path ke GeoJSON kabupaten/kota")
    p.add_argument("--desimal", type=int, default=DESIMAL_BAWAAN,
                   help=f"desimal koordinat (bawaan {DESIMAL_BAWAAN} ~ 111 m)")
    a = p.parse_args(argv)

    sumber = Path(a.geojson)
    if not sumber.exists():
        print(f"Tidak ada: {sumber}")
        return 1
    if sumber.suffix.lower() == ".shp":
        print("Masukan berupa shapefile. Skrip ini hanya membaca GeoJSON.\n"
              "Unduh GeoJSON Jawa Tengah tingkat Kabupaten/Kota dari "
              "https://batas-admin.geoit.dev/")
        return 1

    d = json.loads(sumber.read_text(encoding="utf-8"))
    fitur_asli = d.get("features", [])
    print(f"{sumber.name}: {len(fitur_asli)} fitur, "
          f"{sumber.stat().st_size / 1e6:.1f} MB")

    fitur = []
    for f in fitur_asli:
        prop = f.get("properties", {})
        kode_prov = ambil_properti(prop, "kode_prov", "KODE_PROV")
        if kode_prov is not None and str(kode_prov).strip() != PREFIKS_JATENG:
            continue
        kode_kk = ambil_properti(prop, "kode_wilayah", "kode_kk", "KODE_KK", "fid", "FID")
        if kode_kk is None:
            print(f"Fitur tanpa kode wilayah. Properti yang ada: {list(prop)}")
            return 1
        fitur.append({"kode_wilayah": normalkan_kode(kode_kk),
                      "geometry": f["geometry"]})

    print(f"  setelah disaring Jawa Tengah: {len(fitur)} fitur")
    if len(fitur) != JUMLAH_WILAYAH:
        print(f"Harus {JUMLAH_WILAYAH} wilayah, dapat {len(fitur)}. Berhenti.")
        return 1

    kode = [f["kode_wilayah"] for f in fitur]
    if len(set(kode)) != len(kode):
        print("Ada kode wilayah duplikat. Berhenti.")
        return 1

    # Cocokkan ke master. Kalau tidak cocok persis, peta akan bolong tanpa error.
    master = muat_master_wilayah()
    nama = dict(zip(master["kode_wilayah"], master["nama_wilayah"]))
    kurang = set(nama) - set(kode)
    lebih = set(kode) - set(nama)
    if kurang or lebih:
        print(f"Kode tidak cocok dengan master."
              f"\n  hanya di master: {sorted(kurang)}"
              f"\n  hanya di GeoJSON: {sorted(lebih)}\nBerhenti.")
        return 1
    print(f"  ke-{JUMLAH_WILAYAH} kode cocok persis dengan master")

    titik_sebelum = sum(hitung_titik(f["geometry"]) for f in fitur)
    keluar = []
    for f in sorted(fitur, key=lambda x: x["kode_wilayah"]):
        keluar.append({
            "type": "Feature",
            # nama_wilayah SELALU dari master. Nama di sumber geo tidak dipakai:
            # ia menulis "Cilacap", bukan "Kabupaten Cilacap", dan "Semarang"
            # tanpa awalan tidak bisa dibedakan antara kabupaten dan kota.
            "properties": {"kode_wilayah": f["kode_wilayah"],
                           "nama_wilayah": nama[f["kode_wilayah"]]},
            "geometry": {"type": f["geometry"]["type"],
                         "coordinates": bulatkan(f["geometry"]["coordinates"],
                                                 a.desimal)},
        })
    titik_sesudah = sum(hitung_titik(f["geometry"]) for f in keluar)

    isi = json.dumps({"type": "FeatureCollection", "features": keluar},
                     separators=(",", ":"))
    KELUARAN.parent.mkdir(parents=True, exist_ok=True)
    KELUARAN.write_text(isi, encoding="utf-8")

    print(f"  titik koordinat: {titik_sebelum:,} -> {titik_sesudah:,} "
          f"({titik_sesudah / titik_sebelum * 100:.1f}%)")
    print(f"\nSelesai: {KELUARAN}  ({KELUARAN.stat().st_size / 1e6:.2f} MB)")
    print("Di dashboard, join ke panel memakai `kode_wilayah` — jangan nama.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
