// Membuat varian WebP setiap gambar di public/images ke public/_img/ (tidak ter-track git).
// Jalan otomatis lewat `npm run dev` dan `npm run build`; tidak perlu dijalankan manual.
//
// Kenapa: kuota olah gambar Vercel Hobby (dipakai bersama semua project setim, termasuk kembar.in) pernah
// habis, sehingga /_next/image membalas 402 untuk gambar yang belum ada di cache dan logo baru tampil rusak.
// Varian buatan sendiri dilayani sebagai berkas biasa, tanpa kuota. Pasangannya: src/lib/loaderGambar.ts.
import sharp from "sharp";
import fs from "node:fs";
import path from "node:path";

const ASAL = "public/images";
const TUJUAN = "public/_img";
const { lebar: LEBAR } = JSON.parse(fs.readFileSync("src/lib/lebarGambar.json", "utf8"));

const telusuri = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    return e.isDirectory() ? telusuri(p) : [p];
  });

const berkas = telusuri(ASAL).filter((f) => /\.(jpe?g|png|webp)$/i.test(f));
let dibuat = 0;
for (const f of berkas) {
  for (const w of LEBAR) {
    const keluar = path.join(TUJUAN, `${path.relative(ASAL, f)}.${w}.webp`);
    // Lewati bila varian lebih baru daripada aslinya (mempercepat `npm run dev`).
    if (fs.existsSync(keluar) && fs.statSync(keluar).mtimeMs >= fs.statSync(f).mtimeMs) continue;
    fs.mkdirSync(path.dirname(keluar), { recursive: true });
    await sharp(f).rotate().resize({ width: w, withoutEnlargement: true }).webp({ quality: 78, alphaQuality: 90 }).toFile(keluar);
    dibuat++;
  }
}
console.log(`Varian gambar: ${berkas.length} gambar, ${dibuat} berkas dibuat/diperbarui di ${TUJUAN}`);
