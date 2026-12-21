# Alat BIB SMADARUN 2027

Generator BIB lari yang dirangkai ulang dari nol (Des 2026) dari contoh desain panitia/sekolah.
Versi umumnya (tata letak dari JSON, untuk event/proyek lain) ada di skill pribadi
`~/.claude/skills/desain-bib/` — desain ini tercatat di sana sebagai `contoh/smadarun.json`.
Hasilnya PDF vektor A5 lanskap (210 × 148 mm) + PNG 600 dpi, siap dibawa ke studio cetak
atau diunggah sebagai template ke **Studio BIB kembar.in**.

## Perintah

| Kebutuhan | Perintah |
|---|---|
| Kosongan per kategori (studio cetak / template Studio BIB), PDF + PNG 600 dpi | `sh scripts/bib/kosong.sh` |
| BIB bernomor / sampel dari CSV | `python3 scripts/bib/mesin/bib.py scripts/bib/bib.json --csv <peserta.csv> scripts/bib/keluaran/bib.pdf --png` |
| PDF apa pun → PNG | `swift scripts/bib/mesin/pdf-ke-png.swift <berkas.pdf> [dpi]` |

Kolom CSV (lihat `contoh.csv`): `kode` (mis. `M 0067`), `kategori`, `nama`, `kontak_darurat`
(kolom lain boleh ditambah dan dirujuk `{kolom}` di `bib.json`).

## Berkas

- `mesin/` — salinan mesin skill pribadi `desain-bib` (21 Des 2026): seluruh tata letak ada di
  `bib.json` (elemen `kotak`, `teks`, `centang`, `logo`, `qr`; koordinat kanvas 1280 × 904, y dari atas).
  Mengubah posisi/logo/sponsor = mengubah `bib.json`, bukan kode.
- `aset/` — logo yang belum ada di repo. `*-sementara.png` = potongan dari gambar desain sekolah
  (revisi 21 Des 2026, lebar 2000 px): Hyperion, 53, SMADA RUN 2027, Apotek Sedudo (versi oval abu-abu
  sesuai desain sekolah; `public/images/sponsors/apotek-sedudo-lavender.png` khusus latar situs),
  Prima Swalayan, dan logo "F" (nama sponsor belum diketahui). Ganti dengan file asli bila ada.
- `font/` — Poppins (OFL). `keluaran/` — hasil, tidak ikut git.
- Logo sponsor lain dirujuk langsung dari `public/images/sponsors/`.

## Keputusan pemilik (jangan dibalik tanpa permintaan)

- **Kategori**: `U-18 PA` kuning `#F4FF7C`, `U-18 PI` merah muda `#FFA0BF`, `UMUM` hijau mint
  `#A9FFF4`. UMUM satu warna untuk putra & putri — pembedanya hanya huruf M/F di depan nomor.
  Kategori yang tidak ada di `bib.json` menghentikan generator (tidak ada BIB berwarna salah).
- **Kategori di tengah, di ATAS nomor**; baris nama selebar BIB. Dulu kategori sebaris dengan nama
  dan nama panjang menabraknya di Studio BIB. Nama terlalu panjang mengecil otomatis.
- **Ukuran nomor sama untuk semua BIB** (diukur dari "M 0000"), supaya "F" tidak lebih besar dari "M".
- **Kosongan tanpa kotak putih di tab kanan atas.** Studio BIB mencetak Penanda BIB dengan bingkai
  putih sendiri (zona tenang wajib, kembarin-v2 `domains/shared/bibMarker.ts`); pola putih di dalam
  penanda adalah DATA, warnanya tidak boleh diubah. Posisi penanda di Studio BIB: kiri-atas ±72,9%
  dari kiri & ±7,4% dari atas, lebar ±13,8% BIB (±29 mm). Jangan diperkecil.
- **Revisi desain sekolah 21 Des 2026** (dikirim pemilik, saran diterapkan untuk dikonfirmasi ke SMADA):
  nama di TENGAH bawah nomor (sekolah menaruhnya di kanan), tab penanda tetap tanpa kotak putih,
  BLOOD TYPE dihapus sekolah, EMERGENCY CALL rata KIRI sejajar tepi kiri kotak MEDAL, huruf diperkecil (tinggi kapital 19 px ≈ 3,1 mm; permintaan pemilik), 13 sponsor dalam dua baris
  rata kiri-kanan dengan urutan desain sekolah dan PASI setinggi dua baris di ujung kanan.
- **Keempat pojok bebas untuk lubang peniti** (permintaan pemilik 21 Des 2026): titik lubang ±10 mm dari
  tepi, jadi tidak ada logo/teks dalam ±13 mm dari tiap pojok (±80 px kanvas). Logo atas mulai x 92,
  sponsor x 95–860, "5K" berakhir di x 1190. Apotek Sedudo dibesarkan (tinggi 64).
- **Saat memakai kosongan di Studio BIB**: sembunyikan teks kategori Studio BIB (sudah tercetak
  di template) dan letakkan nama di tengah, tepat di bawah nomor.
- Satu file per kategori (tanpa file gabungan): studio mencetak per file + jumlah salinan.

## Belum selesai

- Logo Hyperion, 53, SMADA RUN 2027, Apotek Sedudo, Prima Swalayan, dan "F" masih potongan sementara
  (lihat `aset/`); minta file asli PNG transparan. Nama sponsor logo "F" belum diketahui.
- Desain revisi 21 Des 2026 menunggu konfirmasi pihak SMADA.
- Tanpa bleed. Tambahkan bila studio meminta (biasanya 3 mm).
