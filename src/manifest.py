"""Catat sidik jari data mentah dan panel final ke data/processed/manifest_panel.json.

KENAPA FILE INI ADA
-------------------
`data/processed/panel_umk_tpt.csv` ikut di-commit, supaya dashboard bisa
dijalankan di Streamlit Cloud tanpa ada yang menjalankan pipeline di sana.

Masalahnya: file turunan yang di-commit bisa BASI. Seseorang mengubah data
mentah atau rumus di `src/gabung.py`, lupa menjalankan ulang pipeline, dan
panel di repo diam-diam tidak lagi mewakili data mentah di sebelahnya. Tidak
ada error, tidak ada peringatan — dashboard dan `docs/temuan.md` cuma
menampilkan angka dari masa lalu.

Manifest ini mengubah kegagalan senyap itu menjadi uji yang gagal. Isinya
sidik jari SHA-256 setiap berkas mentah dan panelnya sendiri, dan
`tests/test_kesegaran_panel.py` membandingkan sidik jari itu dengan keadaan
sekarang.

CARA PAKAI
----------
Jalankan SETELAH pipeline, bukan sebelum:

    python src/gabung.py
    python src/manifest.py

Kalau uji kesegaran gagal, itu bukan alasan menjalankan ulang skrip ini
supaya hijau lagi. Urutannya: jalankan ulang pipeline dulu, periksa panelnya
benar, BARU perbarui manifest. Memperbarui manifest tanpa membangun ulang
panel hanya memadamkan alarmnya, bukan memperbaiki penyebabnya.
"""
import hashlib
import json
import sys
from datetime import date

from konfigurasi import AKAR, DATA_RAW, DATA_PROCESSED, PANEL_FINAL

MANIFEST = DATA_PROCESSED / "manifest_panel.json"


def sidik(berkas) -> str:
    """SHA-256 dari isi berkas, dibaca sebagai biner.

    Dibaca biner, bukan teks, supaya akhiran baris CRLF dan LF menghasilkan
    sidik jari berbeda — kalau tidak, berkas yang berubah akhiran barisnya di
    Windows akan lolos sebagai 'tidak berubah'.
    """
    h = hashlib.sha256()
    with open(berkas, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            h.update(blok)
    return h.hexdigest()


def berkas_mentah() -> list:
    """Semua CSV di data/raw/, diurutkan, sebagai jalur relatif ke akar repo.

    Diurutkan supaya manifest-nya stabil: urutan glob berbeda antar sistem
    operasi, dan manifest yang urutannya berubah-ubah menghasilkan diff palsu
    setiap kali dijalankan di mesin lain.
    """
    return sorted(
        p.relative_to(AKAR).as_posix()
        for p in DATA_RAW.rglob("*.csv")
    )


def susun() -> dict:
    if not PANEL_FINAL.exists():
        raise FileNotFoundError(
            f"{PANEL_FINAL} belum ada. Jalankan dulu: python src/gabung.py"
        )
    import pandas as pd
    panel = pd.read_csv(PANEL_FINAL, dtype={"kode_wilayah": str})
    return {
        "dibuat": date.today().isoformat(),
        "panel": {
            "jalur": PANEL_FINAL.relative_to(AKAR).as_posix(),
            "sha256": sidik(PANEL_FINAL),
            "baris": int(len(panel)),
            "kolom": list(panel.columns),
        },
        "mentah": {j: sidik(AKAR / j) for j in berkas_mentah()},
    }


def main() -> int:
    m = susun()
    MANIFEST.write_text(
        json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Manifest: {len(m['mentah'])} berkas mentah, "
          f"panel {m['panel']['baris']} baris -> {MANIFEST}")
    print(f"  panel sha256: {m['panel']['sha256'][:16]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
