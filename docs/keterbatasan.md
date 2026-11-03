# Keterbatasan

**Terakhir diperbarui:** 2026-11-03
**Status:** draf — lengkapi saat analisis berjalan

Dokumen ini wajib dibaca sebelum menafsirkan hasil apa pun dari project ini.
Isinya juga ditampilkan sebagai panel permanen di dashboard, bukan disembunyikan di footer.

## 1. Tidak ada klaim kausal

UMK ditetapkan dengan mempertimbangkan kondisi ekonomi daerah. UMK dan TPT karena itu
sama-sama dipengaruhi faktor yang sama. Pola apa pun yang terlihat di sini **tidak boleh**
dibaca sebagai "UMK menyebabkan perubahan TPT".

## 2. Deflator tidak spesifik per daerah

IHK hanya dihitung untuk sebagian kota IHK di Jawa Tengah, bukan untuk 35 kabupaten/kota.
UMK riil dihitung memakai IHK tingkat provinsi sebagai deflator tunggal, sehingga
perbedaan laju inflasi antar daerah diabaikan. Daerah dengan inflasi di atas rata-rata
provinsi akan tampak punya UMK riil lebih tinggi daripada kenyataannya.

## 3. TPT adalah estimasi survei, bukan pencacahan lengkap

TPT berasal dari Sakernas, survei berbasis sampel. Di level kabupaten galat sampelnya
relatif besar. Perubahan 0,1–0,3 poin persen antar tahun tidak dapat dibedakan dari derau
tanpa informasi galat baku, yang tidak dipublikasikan bersama angka utamanya.

**Konsekuensi praktis:** jangan menyorot perubahan kecil antar tahun sebagai temuan.

## 4. TPT bisa turun karena alasan yang tidak diinginkan

TPT turun kalau orang mendapat pekerjaan, **tetapi juga** kalau orang berhenti mencari kerja
dan keluar dari angkatan kerja. Karena itu TPAK ikut disertakan sebagai konteks. TPT yang
turun bersamaan dengan TPAK yang turun bukan kabar baik.

## 5. Tahun 2016 tidak ada, dan periode dipersempit karenanya

TPT kabupaten/kota 2016 tidak tersedia di BPS. Akibatnya periode analisis dipersempit
menjadi 2017–2025 agar seluruh seri berurutan tanpa lubang. Data 2015 tetap tersimpan di
`data/raw/` tetapi tidak dipakai, karena terisolasi dari sisa seri.

Ini mengurangi periode pengamatan dari 11 tahun menjadi 9 tahun. Analisis per-subkelompok
(misalnya hanya kota, atau hanya pascapandemi) karena itu cepat kehabisan daya statistik.

Angka 2016 **tidak** diinterpolasi. Mengarang nilai untuk 35 daerah dari rata-rata tahun
di sekitarnya adalah fabrikasi data.

## 6. Periode 2020–2021 terdistorsi pandemi

Tidak boleh diperlakukan sebagai tahun normal dalam perhitungan tren atau rata-rata.
Dari sembilan tahun yang tersedia, dua di antaranya anomali — menyisakan tujuh tahun
"normal", yang sangat sedikit untuk menyimpulkan tren.

## 7. Periode Sakernas belum dipastikan

Sakernas dilaksanakan Februari dan Agustus. Rilis level kabupaten/kota diduga memakai
Agustus, tetapi hal ini **belum diverifikasi** dan tidak tercantum di file unduhan.
Kalau ternyata antar tahun berbeda periodenya, seluruh seri tidak sebanding.

Status: **belum terselesaikan.** Lihat `docs/log_unduhan.md`.

## 8. Pertanyaan ini sudah pernah dianalisis

BPS Provinsi Jawa Tengah telah menerbitkan analisis keterkaitan kebijakan upah minimum
dengan dinamika pengangguran di Jawa Tengah periode 2020–2024. Project ini bukan analisis
pertama atas pertanyaan serupa. Pembedanya: periode lebih panjang, fokus pada deteksi
daerah outlier, dan keluaran berupa dashboard interaktif.

## 9. Jumlah pengamatan kecil

315 baris (35 wilayah × 9 tahun), dengan variasi antar daerah yang jauh lebih besar
daripada variasi antar tahun.

## 10. (isi saat analisis berjalan)

Tambahkan keterbatasan yang kamu temukan sendiri selama pengerjaan — itu bagian paling
bernilai dari dokumen ini.
