"""Mesin BIB lari: tata letak sepenuhnya dari file pengaturan JSON → PDF vektor siap cetak (+ PNG).

Pakai:
  python3 bib.py <pengaturan.json> --kosong <folder> [--png]       satu kosongan per kategori
  python3 bib.py <pengaturan.json> --csv <peserta.csv> <out.pdf> [--png]   BIB bernomor, 1 per halaman

Koordinat semua elemen ditulis dalam piksel "kanvas" (biasanya ukuran gambar contoh desain,
mis. 1280 × 904, y dihitung dari ATAS), lalu diskalakan seragam ke lebar kertas. Rasio kanvas
harus sama dengan rasio kertas. Lihat SKILL.md untuk skema lengkap dan contoh/smadarun.json.

Butuh: python3 + reportlab + Pillow. PNG (--png) butuh macOS (swift + PDFKit).
"""
import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys

from PIL import Image
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

MESIN = os.path.dirname(os.path.abspath(__file__))
FONT_BAWAAN = os.path.join(MESIN, "..", "font")
PLACEHOLDER = re.compile(r"\{(\w+)\}")


class Halaman:
    """Konversi kanvas (px, y dari atas) → titik PDF, termasuk bleed."""

    def __init__(self, cfg):
        self.kw, self.kh = cfg["kanvas_px"]
        lebar_mm = cfg["kertas_mm"][0]
        self.u = lebar_mm * mm / self.kw
        self.bleed = cfg.get("bleed_mm", 0) * mm
        self.ukuran = (self.kw * self.u + 2 * self.bleed, self.kh * self.u + 2 * self.bleed)
        tinggi_mm = cfg["kertas_mm"][1]
        if abs(self.kh * self.u - tinggi_mm * mm) > 1.5 * mm:
            print(f"PERINGATAN: rasio kanvas {self.kw}×{self.kh} ≠ kertas {lebar_mm}×{tinggi_mm} mm; "
                  f"tinggi halaman jadi {self.kh * self.u / mm:.1f} mm", file=sys.stderr)

    def x(self, px):
        return self.bleed + px * self.u

    def y(self, py):
        return self.bleed + (self.kh - py) * self.u

    def d(self, px):
        return px * self.u


def isi_teks(templat, data):
    """Ganti {kolom}; kolom tak ada/kosong → string kosong."""
    return PLACEHOLDER.sub(lambda m: str(data.get(m.group(1), "") or "").strip(), templat)


class Penggambar:
    def __init__(self, cfg, dasar):
        self.cfg = cfg
        self.dasar = dasar
        self.h = Halaman(cfg)
        self.font = {}
        for peran, spek in cfg["font"].items():
            path, idx = (spek, 0) if isinstance(spek, str) else spek
            kandidat = [os.path.join(dasar, path), os.path.join(FONT_BAWAAN, os.path.basename(path))]
            nyata = next((p for p in kandidat if os.path.exists(p)), None)
            if not nyata:
                sys.exit(f"Font '{peran}' tidak ditemukan: {path}")
            nama = f"BIB-{peran}"
            pdfmetrics.registerFont(TTFont(nama, nyata, subfontIndex=idx))
            self.font[peran] = nama
        self._gambar = {}

    # --- utilitas -------------------------------------------------------
    def warna(self, nilai, data):
        if nilai in (None, ""):
            nilai = self.cfg.get("warna_teks", "#231F23")
        if nilai == "kategori":
            return HexColor(self.cfg["warna_kategori"][data["kategori"]])
        if nilai == "putih":
            return white
        return HexColor(nilai)

    def ukuran_kapital(self, font, tinggi_kapital):
        face = pdfmetrics.getFont(font).face
        kapital = getattr(face, "capHeight", 0) or 700
        return self.h.d(tinggi_kapital) * 1000 / kapital

    def gambar(self, path):
        if path not in self._gambar:
            nyata = path if os.path.isabs(path) else os.path.join(self.dasar, path)
            if not os.path.exists(nyata):
                sys.exit(f"Logo tidak ditemukan: {nyata}")
            self._gambar[path] = Image.open(nyata)
        return self._gambar[path]

    # --- elemen ---------------------------------------------------------
    def kotak(self, c, el, data):
        h = self.h
        x, y, w, t = el["x"], el["y"], el["w"], el["h"]
        x0, x1 = h.x(x), h.x(x + w)
        y0, y1 = h.y(y + t), h.y(y)
        if el.get("sampai_tepi", True) and h.bleed:  # perpanjang ke bleed bila menyentuh tepi kanvas
            if x <= 0: x0 = 0
            if x + w >= h.kw: x1 = h.ukuran[0]
            if y <= 0: y1 = h.ukuran[1]
            if y + t >= h.kh: y0 = 0
        c.setFillColor(self.warna(el.get("warna", "kategori"), data))
        r = h.d(el.get("radius", 0))
        if r:
            c.roundRect(x0, y0, x1 - x0, y1 - y0, r, stroke=0, fill=1)
        else:
            c.rect(x0, y0, x1 - x0, y1 - y0 + 0.1, stroke=0, fill=1)

    def logo(self, c, el, data):
        h = self.h
        daftar = [(lg["file"], lg["tinggi"]) for lg in el["logo"]]
        lebar = [l_t * self.gambar(f).size[0] / self.gambar(f).size[1] for f, l_t in daftar]
        rata = el.get("rata", "kiri")
        jarak = el.get("jarak", 18)
        total = sum(lebar) + jarak * (len(daftar) - 1)
        if rata == "sebar":
            jarak = (el["x1"] - el["x"] - sum(lebar)) / max(1, len(daftar) - 1)
            x = el["x"]
        elif rata == "tengah":
            x = el["x"] - total / 2
        elif rata == "kanan":
            x = el["x"] - total
        else:
            x = el["x"]
        for (f, t), w in zip(daftar, lebar):
            c.drawImage(ImageReader(self.gambar(f)), h.x(x), h.y(el["tengah_y"] + t / 2),
                        width=h.d(w), height=h.d(t), mask="auto")
            x += w + jarak

    def teks(self, c, el, data):
        h = self.h
        label = isi_teks(el.get("isi", ""), data)
        nilai = isi_teks(el.get("nilai", ""), data)
        kapital = el.get("kapital", True)
        if el.get("rapikan_spasi", True):
            label, nilai = " ".join(label.split()), " ".join(nilai.split())
        if kapital:
            label, nilai = label.upper(), nilai.upper()
        if not label and not nilai:
            if not el.get("pengganti"):
                return
            label = el["pengganti"]
        f1 = self.font[el.get("font", "tebal")]
        f2 = self.font[el.get("font_nilai", el.get("font", "tebal"))]
        ukuran = self.ukuran_kapital(f1, el["tinggi_kapital"])
        # Ukuran seragam antar-BIB: ukur dari string acuan (mis. "M 0000"), bukan teks halaman ini.
        if el.get("acuan_lebar") and el.get("lebar_maks"):
            w_acuan = pdfmetrics.stringWidth(el["acuan_lebar"], f1, ukuran)
            ukuran = min(ukuran, ukuran * h.d(el["lebar_maks"]) / w_acuan)
        sela = " " if label and nilai else ""

        def lebar(uk):
            return pdfmetrics.stringWidth(label, f1, uk) + pdfmetrics.stringWidth(sela + nilai, f2, uk)

        if el.get("lebar_maks") and lebar(ukuran) > h.d(el["lebar_maks"]):
            ukuran *= h.d(el["lebar_maks"]) / lebar(ukuran)
            batas = el.get("min_skala")
            if batas and ukuran < self.ukuran_kapital(f1, el["tinggi_kapital"]) * batas:
                print(f"PERINGATAN: teks terlalu panjang, dikecilkan di bawah {int(batas * 100)}%: "
                      f"{label} {nilai}".strip(), file=sys.stderr)
        rata = el.get("rata", "tengah")
        w = lebar(ukuran)
        x = h.x(el["x"]) - (w / 2 if rata == "tengah" else w if rata == "kanan" else 0)
        y = h.y(el["garis_dasar"])
        c.setFillColor(self.warna(el.get("warna"), data))
        c.setFont(f1, ukuran)
        c.drawString(x, y, label)
        if nilai:
            c.setFont(f2, ukuran)
            c.drawString(x + pdfmetrics.stringWidth(label, f1, ukuran), y, sela + nilai)

    def centang(self, c, el, data):
        h = self.h
        f = self.font[el.get("font", "tebal")]
        ukuran = self.ukuran_kapital(f, el["tinggi_kapital"])
        k, jarak, tebal = el.get("kotak", 50), el.get("jarak", 15), el.get("tebal", 6)
        w_teks = pdfmetrics.stringWidth(el["label"], f, ukuran) / h.u
        kiri = el["x"] - (k + jarak + w_teks) / 2
        atas = el["garis_dasar"] - el["tinggi_kapital"] / 2 - k / 2
        tinta = self.warna(el.get("warna"), data)
        c.setStrokeColor(tinta)
        c.setFillColor(tinta)
        c.setLineWidth(h.d(tebal))
        c.roundRect(h.x(kiri + tebal / 2), h.y(atas + k - tebal / 2), h.d(k - tebal), h.d(k - tebal),
                    h.d(el.get("radius", 12)), stroke=1, fill=0)
        c.setFont(f, ukuran)
        c.drawString(h.x(kiri + k + jarak), h.y(el["garis_dasar"]), el["label"])

    def qr(self, c, el, data):
        h = self.h
        isi = isi_teks(el.get("isi", "{kode_rapat}"), data)
        if not isi:
            return
        if el.get("latar_putih", True):
            c.setFillColor(white)
            c.rect(h.x(el["x"]), h.y(el["y"] + el["sisi"]), h.d(el["sisi"]), h.d(el["sisi"]), stroke=0, fill=1)
        m = el.get("margin", 14)
        sisi = h.d(el["sisi"] - 2 * m)
        w = QrCodeWidget(isi, barBorder=0)
        bx0, by0, bx1, by1 = w.getBounds()
        d = Drawing(sisi, sisi, transform=[sisi / (bx1 - bx0), 0, 0, sisi / (by1 - by0), 0, 0])
        d.add(w)
        renderPDF.draw(d, c, h.x(el["x"] + m), h.y(el["y"] + el["sisi"] - m))

    def halaman(self, c, data, kosong):
        for el in self.cfg["elemen"]:
            if kosong and el.get("hanya_bernomor"):
                continue
            if not kosong and el.get("hanya_kosong"):
                continue
            getattr(self, el["tipe"])(c, el, data)


def baca_peserta(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["kategori"] = (r.get("kategori") or "").strip().upper()
        r["kode"] = (r.get("kode") or "").strip().upper()
        r["kode_rapat"] = r["kode"].replace(" ", "")
    return rows


def slug(teks):
    return re.sub(r"[^A-Za-z0-9]+", "-", teks).strip("-")


def tulis_pdf(pg, keluaran, daftar, kosong):
    c = canvas.Canvas(keluaran, pagesize=pg.h.ukuran)
    c.setTitle(pg.cfg.get("judul", "BIB"))
    for data in daftar:
        pg.halaman(c, data, kosong)
        c.showPage()
    c.save()
    print(f"{len(daftar)} BIB → {keluaran}")


def ke_png(pdf, dpi):
    subprocess.run(["swift", os.path.join(MESIN, "pdf-ke-png.swift"), pdf, str(dpi)], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pengaturan")
    ap.add_argument("--kosong", metavar="FOLDER", help="kosongan satu PDF per kategori ke FOLDER")
    ap.add_argument("--csv", nargs=2, metavar=("PESERTA_CSV", "OUT_PDF"))
    ap.add_argument("--png", action="store_true", help="juga buat PNG (macOS)")
    ap.add_argument("--dpi", type=int, default=600)
    a = ap.parse_args()
    if bool(a.kosong) == bool(a.csv):
        ap.error("pilih salah satu: --kosong FOLDER atau --csv PESERTA OUT")

    with open(a.pengaturan, encoding="utf-8") as fh:
        cfg = json.load(fh)
    dasar = os.path.dirname(os.path.abspath(a.pengaturan))
    pg = Penggambar(cfg, dasar)

    if a.kosong:
        os.makedirs(a.kosong, exist_ok=True)
        for lama in glob.glob(os.path.join(a.kosong, "bib-kosong-*.pdf")) + glob.glob(os.path.join(a.kosong, "bib-kosong-*.png")):
            os.remove(lama)
        for kategori in cfg["warna_kategori"]:
            out = os.path.join(a.kosong, f"bib-kosong-{slug(kategori)}.pdf")
            tulis_pdf(pg, out, [{"kategori": kategori}], kosong=True)
            if a.png:
                ke_png(out, a.dpi)
    else:
        peserta = baca_peserta(a.csv[0])
        asing = sorted({p["kategori"] for p in peserta} - set(cfg["warna_kategori"]))
        if asing:
            sys.exit(f"Kategori tanpa warna di pengaturan: {', '.join(asing)}")
        tulis_pdf(pg, a.csv[1], peserta, kosong=False)
        if a.png:
            ke_png(a.csv[1], a.dpi)


if __name__ == "__main__":
    main()
