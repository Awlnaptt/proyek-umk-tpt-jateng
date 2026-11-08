"""Tahap 1 — Ekstraksi: data/raw/ -> data/interim/

Satu fungsi per sumber. Tiap fungsi membaca file mentah apa adanya dan
mengeluarkan CSV berformat long (kode_wilayah, nama_wilayah, tahun, <nilai>).

NAMA KOLOM NILAI HARUS SESUAI docs/kamus_data.md
-----------------------------------------------
    tpt   -> tpt            umk   -> umk_nominal
    tpak  -> tpak           pdrb  -> pdrb_per_kapita
    ihk   -> ihk

src/gabung.py memanggil kolom-kolom itu dengan nama persis seperti di atas.
Kalau sebuah fungsi ekstrak menamai kolomnya mengikuti nama sumbernya
(mis. "umk" bukan "umk_nominal"), pipeline gagal di tahap penggabungan
dengan KeyError yang penyebabnya ada di sini. Nama kunci tahapan di main()
juga harus cocok dengan SUMBER_WILAYAH/SUMBER_PROVINSI di src/bersihkan.py.

data/raw/ TIDAK PERNAH diubah oleh skrip ini.

Baris agregat 3300 (provinsi) sengaja TETAP disertakan di tahap ini agar file
interim jujur merekam isi sumber. Pembuangannya tugas src/bersihkan.py.
"""
import csv
import re
import sys
from pathlib import Path

import pandas as pd

from konfigurasi import DATA_RAW, DATA_INTERIM, JUMLAH_WILAYAH
from utilitas import ke_angka

# Baris data BPS: "3301 Kabupaten Cilacap" di sel pertama, nilai di sel kedua
POLA_BARIS = re.compile(r"^(\d{4})\s+(.+)$")


def _tahun_dari_header(baris: list[str]) -> int | None:
    """Tahun ada di salah satu baris header, sebagai satu-satunya isi sel."""
    for b in baris[:6]:
        for sel in b.split(","):
            sel = sel.strip().strip('"')
            if re.fullmatch(r"(19|20)\d{2}", sel):
                return int(sel)
    return None


def baca_csv_bps(path: Path, nama_kolom_nilai: str) -> pd.DataFrame:
    """Baca satu CSV unduhan BPS (tabel per kabupaten/kota, satu tahun).

    Format sumber, diverifikasi pada unduhan TPT 2025:
        baris 1 : "Jawa Tengah dan Kabupaten/Kota,"
        baris 2 : ",<judul tabel>"
        baris 3 : ",<tahun>"
        baris 4+: "<kode 4 digit> <nama wilayah>,<nilai>"

    Kode wilayah sudah tersedia di sumber, jadi tidak ada pencocokan
    berbasis nama di mana pun dalam pipeline ini.
    """
    teks = path.read_text(encoding="utf-8-sig")
    baris = teks.splitlines()

    tahun = _tahun_dari_header(baris)
    if tahun is None:
        raise ValueError(f"{path.name}: tahun tidak ditemukan di baris header")

    catatan = []
    for sel in csv.reader(baris):
        if not sel or not sel[0].strip():
            continue
        m = POLA_BARIS.match(sel[0].strip())
        if not m:
            continue  # baris judul
        catatan.append(
            {
                "kode_wilayah": m.group(1),
                "nama_wilayah": m.group(2).strip(),
                "tahun": tahun,
                nama_kolom_nilai: ke_angka(sel[1]) if len(sel) > 1 else None,
            }
        )

    df = pd.DataFrame(catatan)
    if df.empty:
        raise ValueError(f"{path.name}: tidak ada baris data yang terurai")

    wilayah = df[df["kode_wilayah"] != "3300"]
    if len(wilayah) != JUMLAH_WILAYAH:
        raise ValueError(
            f"{path.name}: diharapkan {JUMLAH_WILAYAH} kabupaten/kota, "
            f"terbaca {len(wilayah)}"
        )
    if wilayah["kode_wilayah"].duplicated().any():
        raise ValueError(f"{path.name}: ada kode wilayah duplikat")

    return df


def _gabung_folder(folder: Path, nama_kolom_nilai: str) -> pd.DataFrame:
    """Baca semua CSV di satu folder raw dan tumpuk jadi panel long."""
    berkas = sorted(folder.glob("*.csv"))
    if not berkas:
        raise FileNotFoundError(f"Tidak ada file CSV di {folder}")

    bagian = []
    for b in berkas:
        df = baca_csv_bps(b, nama_kolom_nilai)
        print(f"  {b.name}: {len(df)} baris, tahun {df['tahun'].iloc[0]}")
        bagian.append(df)

    gabungan = pd.concat(bagian, ignore_index=True)

    duplikat = gabungan.duplicated(["kode_wilayah", "tahun"])
    if duplikat.any():
        contoh = gabungan.loc[duplikat, ["kode_wilayah", "tahun"]].head()
        raise ValueError(f"Ada (kode_wilayah, tahun) duplikat:\n{contoh}")

    return gabungan.sort_values(["kode_wilayah", "tahun"]).reset_index(drop=True)


def ekstrak_tpt() -> pd.DataFrame:
    """Semua file TPT di data/raw/tpt/ -> satu panel long."""
    return _gabung_folder(DATA_RAW / "tpt", "tpt")


def ekstrak_tpak() -> pd.DataFrame:
    """Semua file TPAK di data/raw/tpak/ -> satu panel long."""
    return _gabung_folder(DATA_RAW / "tpak", "tpak")


def _terapkan_koreksi(umk: pd.DataFrame) -> pd.DataFrame:
    """Terapkan koreksi nilai UMK dari data/raw/umk_koreksi/*.csv.

    Kolom: kode_wilayah, tahun, nilai_bps, nilai_dipakai, alasan, sumber

    Tabel BPS adalah penerbit ulang; SK Gubernur yang menetapkan. Kalau
    keduanya berbeda, SK yang menang — keputusan itu ada di
    docs/kamus_data.md jebakan #5. Koreksi disimpan sebagai berkas terpisah
    supaya unduhan mentah di data/raw/umk/ TIDAK PERNAH diubah: berkas mentah
    harus tetap sama persis dengan yang diunduh dari BPS, supaya siapa pun
    bisa mengulang unduhan dan mencocokkannya.

    Tiap koreksi wajib menyertakan `nilai_bps` dan `alasan`. Tanpa keduanya,
    koreksi tidak bisa diaudit dan jadi sama saja dengan mengarang angka.

    Setiap koreksi dicetak saat pipeline jalan. Kalau nilai BPS di berkas
    mentah tidak lagi sama dengan `nilai_bps` yang dicatat, berarti BPS sudah
    memperbaiki tabelnya — koreksi dibatalkan dan diberi peringatan, bukan
    dipaksakan.
    """
    folder = DATA_RAW / "umk_koreksi"
    berkas = sorted(folder.glob("*.csv")) if folder.exists() else []
    if not berkas:
        return umk

    kor = pd.concat([pd.read_csv(b, dtype={"kode_wilayah": str}) for b in berkas],
                    ignore_index=True)
    for k in ("kode_wilayah", "tahun", "nilai_bps", "nilai_dipakai", "alasan"):
        if k not in kor.columns:
            raise ValueError(f"data/raw/umk_koreksi: kolom '{k}' tidak ada")

    hasil = umk.copy()
    for _, r in kor.iterrows():
        pilih = (hasil["kode_wilayah"] == r["kode_wilayah"]) & \
                (hasil["tahun"] == int(r["tahun"]))
        if not pilih.any():
            print(f"  koreksi dilewati: {r['kode_wilayah']}/{r['tahun']} "
                  "tidak ada di data mentah")
            continue
        sekarang = float(hasil.loc[pilih, "umk_nominal"].iloc[0])
        if abs(sekarang - float(r["nilai_bps"])) > 0.5:
            print(f"  PERINGATAN koreksi {r['kode_wilayah']}/{r['tahun']} DIBATALKAN: "
                  f"nilai mentah sekarang {sekarang:,.0f}, bukan "
                  f"{float(r['nilai_bps']):,.0f} seperti saat koreksi dicatat. "
                  "BPS kemungkinan sudah memperbaiki tabelnya — periksa manual.")
            continue
        hasil.loc[pilih, "umk_nominal"] = float(r["nilai_dipakai"])
        print(f"  KOREKSI {r['kode_wilayah']}/{r['tahun']}: "
              f"{sekarang:,.0f} -> {float(r['nilai_dipakai']):,.0f} (sumber: SK Gubernur)")
    return hasil


def ekstrak_umk() -> pd.DataFrame:
    """Semua file UMK di data/raw/umk/ -> satu panel long.

    Kolom keluaran: kode_wilayah, nama_wilayah, tahun, **umk_nominal**.

    Sumbernya tabel BPS 708 (`statistics-table/2`, id base64 `NzA4IzI=`),
    tipe yang sama dengan TPT (64#2) dan TPAK (63#2). Formatnya karena itu
    identik dan baca_csv_bps() dipakai tanpa perubahan — tidak ada ekstraksi
    PDF untuk UMK. Lihat docs/sumber_data.md A4.

    PERINGATAN: nama file memakai TAHUN BERLAKU. UMK tahun t ditetapkan lewat
    SK yang terbit November tahun t-1. Kalau suatu saat kamu mengambil dari
    SK Gubernur dan menamai filenya dengan tahun terbit, seluruh seri UMK
    bergeser satu tahun tanpa error apa pun.
    """
    return _terapkan_koreksi(_gabung_folder(DATA_RAW / "umk", "umk_nominal"))


def ekstrak_ihk() -> pd.DataFrame:
    """Deflator provinsi tahunan, DIRANTAI dari laju inflasi tahun kalender.

    Masukan : data/raw/ihk/inflasi_jateng.csv  (tahun, inflasi_persen, ...)
    Keluaran: tahun, **ihk**  dengan 2017 = 100

        ihk_2017 = 100
        ihk_t    = ihk_(t-1) * (1 + inflasi_t / 100)

    Tanpa kode_wilayah — ini seri provinsi, satu nilai per tahun, dan
    src/bersihkan.py memperlakukannya terpisah lewat SUMBER_PROVINSI.

    KENAPA DIRANTAI, BUKAN MEMAKAI LEVEL IHK DARI SUMBER
    ----------------------------------------------------
    Tahun dasar IHK berganti dua kali dalam 2017-2025, dan cakupannya ikut
    berganti:

        2017-2019  2012=100   gabungan 6 kota
        2020-2023  2018=100   gabungan 6 kota
        2024-2025  2022=100   provinsi

    Level indeksnya karena itu tidak sebanding, dan penyambungan hanya
    memperbaiki masalah tahun dasarnya. Merantai laju inflasi menghasilkan
    indeks konsisten 2017=100 tanpa peduli basis sumbernya.

    Kolom `inflasi_persen` adalah inflasi TAHUN KALENDER (Januari-Desember),
    yang untuk bulan Desember identik dengan inflasi year-on-year. Jangan
    dicampur dengan inflasi bulanan.

    hitung_umk_riil() di src/gabung.py tidak perlu diubah — ia hanya butuh
    kolom `ihk` yang konsisten antar tahun.

    Lihat docs/sumber_data.md A5 dan docs/keterbatasan.md butir 11.
    """
    berkas = DATA_RAW / "ihk" / "inflasi_jateng.csv"
    if not berkas.exists():
        raise FileNotFoundError(f"{berkas} belum ada — lihat docs/sumber_data.md A5")

    df = pd.read_csv(berkas)
    for k in ("tahun", "inflasi_persen"):
        if k not in df.columns:
            raise ValueError(f"{berkas.name}: kolom '{k}' tidak ada")

    df = df[["tahun", "inflasi_persen"]].dropna().sort_values("tahun")
    df["tahun"] = df["tahun"].astype(int)

    tahun = df["tahun"].tolist()
    if tahun != list(range(tahun[0], tahun[-1] + 1)):
        raise ValueError(
            f"{berkas.name}: tahun bolong. Perantaian butuh tahun berurutan "
            f"tanpa putus. Ada: {tahun}"
        )

    # Tahun pertama jadi dasar = 100. Laju inflasinya sendiri TIDAK dipakai:
    # ia menggambarkan kenaikan dari tahun sebelumnya, yang di luar periode.
    nilai, indeks = [], 100.0
    for i, laju in enumerate(df["inflasi_persen"].astype(float)):
        if i > 0:
            indeks *= 1 + laju / 100
        nilai.append(indeks)

    hasil = pd.DataFrame({"tahun": tahun, "ihk": nilai})
    print(f"  dirantai dari {berkas.name}: {tahun[0]}=100 -> "
          f"{tahun[-1]}={nilai[-1]:.2f}")
    return hasil


def _rantai_pdrb_dari_laju(pdrb: pd.DataFrame) -> pd.DataFrame:
    """Tambah tahun PDRB yang hanya terbit sebagai LAJU PERTUMBUHAN, bukan level.

    Masukan opsional: data/raw/pdrb_laju/*.csv dengan kolom
        kode_wilayah, tahun, laju_persen, sumber

        pdrb[t] = pdrb[t-1] * (1 + laju[t] / 100)

    Kenapa perlu. Tabel statistik BPS 1741 berhenti di 2023. Angka 2024 memang
    terbit, tetapi di dalam publikasi "Tinjauan PDRB Kabupaten/Kota se-Jawa
    Tengah Menurut Lapangan Usaha 2024" — dan lampiran level ADHK-nya berupa
    gambar, tidak bisa diurai sebagai teks. Yang bisa diurai adalah Tabel 2.5,
    laju pertumbuhan ekonomi per kabupaten/kota. Dari laju itu level 2024
    dihitung ulang terhadap level 2023 yang sudah terverifikasi.

    Hasilnya BUKAN angka unduhan. Ia turunan, dan harus disebut turunan di mana
    pun dilaporkan. Lihat docs/keterbatasan.md butir 13.

    Validasi yang sudah lolos: pertumbuhan agregat 35 kabupaten/kota yang
    dihasilkan perantaian ini 4,77 persen, sama dengan baris "35 Kab/Kota"
    di Tabel 2.5 publikasi yang sama (selisih 0,004 poin persen).

    Folder dipisah dari data/raw/pdrb/ dengan sengaja: _gabung_folder() membaca
    semua *.csv dalam satu folder sebagai satu variabel berformat tabel BPS,
    dan berkas laju ini bukan tabel BPS.
    """
    folder = DATA_RAW / "pdrb_laju"
    berkas = sorted(folder.glob("*.csv")) if folder.exists() else []
    if not berkas:
        return pdrb

    laju = pd.concat([pd.read_csv(b, dtype={"kode_wilayah": str}) for b in berkas],
                     ignore_index=True)
    for k in ("kode_wilayah", "tahun", "laju_persen"):
        if k not in laju.columns:
            raise ValueError(f"data/raw/pdrb_laju: kolom '{k}' tidak ada")
    laju["tahun"] = laju["tahun"].astype(int)

    hasil = pdrb.copy()
    for tahun in sorted(laju["tahun"].unique()):
        if tahun in set(hasil["tahun"]):
            print(f"  laju {tahun} dilewati: level {tahun} sudah ada dari sumber")
            continue
        dasar = hasil[hasil["tahun"] == tahun - 1]
        if dasar.empty:
            print(f"  laju {tahun} dilewati: level {tahun - 1} tidak ada sebagai dasar")
            continue
        g = laju[laju["tahun"] == tahun][["kode_wilayah", "laju_persen"]]
        baru = dasar.merge(g, on="kode_wilayah", how="inner", validate="one_to_one")
        if len(baru) != len(dasar):
            raise ValueError(
                f"laju {tahun}: {len(baru)} wilayah cocok dari {len(dasar)} yang "
                "ada di tahun dasar. Kode wilayah tidak lengkap."
            )
        baru["pdrb_adhk_juta"] = baru["pdrb_adhk_juta"] * (1 + baru["laju_persen"] / 100)
        baru["tahun"] = tahun
        agregat = (baru["pdrb_adhk_juta"].sum() / dasar["pdrb_adhk_juta"].sum() - 1) * 100
        print(f"  TURUNAN {tahun}: dirantai dari {tahun - 1} memakai laju "
              f"pertumbuhan, agregat {agregat:+.2f}%")
        hasil = pd.concat([hasil, baru.drop(columns="laju_persen")], ignore_index=True)

    return hasil.sort_values(["kode_wilayah", "tahun"]).reset_index(drop=True)


def ekstrak_pdrb() -> pd.DataFrame:
    """PDRB per kapita atas dasar harga KONSTAN, dari dua folder sumber.

    Masukan:
        data/raw/pdrb/      PDRB ADHK total, satuan JUTA RUPIAH   (tabel 1741#2)
        data/raw/penduduk/  jumlah penduduk, satuan JIWA          (tabel 2288#2)

    Keluaran: kode_wilayah, nama_wilayah, tahun, pdrb_adhk_juta,
              penduduk, **pdrb_per_kapita**

        pdrb_per_kapita = pdrb_adhk_juta * 1_000_000 / penduduk

    SATUAN ITU YANG PALING MUDAH SALAH. PDRB terbit dalam juta rupiah dan
    penduduk dalam jiwa. Lupa mengalikan sejuta menghasilkan PDRB per kapita
    sekitar Rp 50 - bukan Rp 50 juta - dan tidak ada yang error. Karena itu
    ada pemeriksaan rentang di bawah.

    JANGAN memakai tabel "PDRB per kapita" yang sudah jadi di BPS: yang
    tersedia atas dasar harga BERLAKU (ADHB), mengandung inflasi, dan
    dilarang docs/kamus_data.md butir 3.6.

    Dua folder terpisah itu disengaja: _gabung_folder() membaca SEMUA *.csv
    dalam satu folder sebagai satu variabel. Kalau PDRB dan penduduk
    dicampur dalam satu folder, keduanya ditumpuk jadi satu kolom tanpa error.

    Tahun yang hanya punya salah satu sumber dibuang (join inner) dan
    selisihnya dilaporkan. PDRB kabupaten/kota hanya terbit sampai 2024
    sementara penduduk sampai 2025 - lihat docs/keterbatasan.md butir 13.
    """
    pdrb = _gabung_folder(DATA_RAW / "pdrb", "pdrb_adhk_juta")
    pdrb = _rantai_pdrb_dari_laju(pdrb)
    penduduk = _gabung_folder(DATA_RAW / "penduduk", "penduduk")

    hilang_pdrb = sorted(set(penduduk["tahun"]) - set(pdrb["tahun"]))
    hilang_penduduk = sorted(set(pdrb["tahun"]) - set(penduduk["tahun"]))
    if hilang_pdrb:
        print(f"  tahun tanpa PDRB, dibuang: {hilang_pdrb}")
    if hilang_penduduk:
        print(f"  tahun tanpa penduduk, dibuang: {hilang_penduduk}")

    df = pdrb.merge(
        penduduk[["kode_wilayah", "tahun", "penduduk"]],
        on=["kode_wilayah", "tahun"], how="inner", validate="one_to_one",
    )
    df["pdrb_per_kapita"] = df["pdrb_adhk_juta"] * 1_000_000 / df["penduduk"]

    # Pemeriksaan satuan. PDRB per kapita kabupaten/kota di Jawa Tengah ada
    # di kisaran belasan sampai ratusan juta rupiah per tahun. Di luar itu,
    # satuan sumbernya berubah - berhenti, jangan diteruskan.
    wilayah = df[df["kode_wilayah"] != "3300"]
    lo, hi = wilayah["pdrb_per_kapita"].min(), wilayah["pdrb_per_kapita"].max()
    if not (5e6 < lo and hi < 5e8):
        raise ValueError(
            f"pdrb_per_kapita di luar rentang masuk akal: Rp {lo:,.0f} - "
            f"Rp {hi:,.0f} per tahun. Periksa satuan sumber: PDRB harus juta "
            "rupiah, penduduk harus jiwa."
        )
    print(f"  pdrb_per_kapita: Rp {lo/1e6:.1f} juta - Rp {hi/1e6:.1f} juta per tahun")
    return df


def main() -> int:
    DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    tahapan = {
        "tpt": ekstrak_tpt,
        "tpak": ekstrak_tpak,
        "umk": ekstrak_umk,
        "ihk": ekstrak_ihk,
        "pdrb": ekstrak_pdrb,
    }
    gagal = 0
    for nama, fungsi in tahapan.items():
        print(f"[{nama}]")
        try:
            df = fungsi()
        except NotImplementedError as e:
            print(f"  lewati — {e}")
            continue
        except FileNotFoundError as e:
            # Dihitung gagal: tanpa ini skrip keluar dengan kode 0 walau tidak
            # menghasilkan apa pun, dan gabung.py baru gagal dua tahap kemudian.
            print(f"  GAGAL — {e}")
            gagal += 1
            continue
        except ValueError as e:
            print(f"  GAGAL — {e}")
            gagal += 1
            continue
        keluaran = DATA_INTERIM / f"{nama}.csv"
        df.to_csv(keluaran, index=False)
        tahun = sorted(df["tahun"].unique())
        print(f"  selesai: {len(df)} baris, tahun {tahun[0]}–{tahun[-1]} -> {keluaran.name}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
