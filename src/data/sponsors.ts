// ============================================================================
// DAFTAR SPONSOR & PARTNER
// ============================================================================
//
// CARA MENAMBAH LOGO BARU (tidak perlu menyentuh komponen sama sekali):
//
//   1. Simpan file logo ke folder:  public/images/sponsors/
//      Beri nama huruf kecil tanpa spasi, mis. "bank-jatim.png", "radio-nganjuk.png".
//   2. Tambahkan satu baris di array `sponsors` di bawah, contoh:
//
//         { name: "Bank Jatim", logo: "bank-jatim.png", url: "https://bankjatim.co.id" },
//
//      - `logo` cukup NAMA FILE-nya saja, tidak perlu tulis path lengkap.
//      - `url` boleh dikosongkan kalau sponsor belum punya tautan.
//      - Urutan tampil = urutan di array ini.
//   3. Selesai. Tata letak dan ukuran kotak menyesuaikan otomatis,
//      berapa pun jumlah logonya.
//
// BELUM PUNYA FILE LOGONYA?
//   Kosongkan `logo` (atau hapus field-nya). Nama sponsor akan tampil sebagai teks
//   di kotak yang sama, jadi daftar sponsor tetap rapi sambil menunggu aset dikirim.
//
// ATURAN PEMASANGAN (ringkasan; rincian di CLAUDE.md):
//   - Latar logo WAJIB transparan. Kalau berlatar hitam/putih: node scripts/transparan-logo.mjs <asli> <nama.png>
//     lalu beri `blend: true` agar tampil tanpa kotak putih dan menyatu dengan tema.
//   - Semua sponsor & mitra satu kelompok di bawah judul "Didukung oleh": tanpa tier, ukuran kotak sama.
//   - Logo memanjang (rasio > ±4:1) beri `wide: true` — kotak lebih lebar dengan tinggi yang sama.
//
// SPESIFIKASI ASET (kirimkan ini ke calon sponsor):
//   - Format PNG latar transparan (paling aman), WebP, atau SVG.
//   - Tinggi minimal 200px, idealnya 400px, supaya tajam di layar retina.
//   - Pangkas dulu ruang kosong di sekeliling logo agar tinggi optisnya rata dengan
//     logo lain.
//
// ============================================================================

/** Folder tempat semua file logo sponsor disimpan. */
export const SPONSOR_LOGO_DIR = "/images/sponsors";

export interface ISponsor {
  /** Nama resmi sponsor. Dipakai sebagai alt text & teks pengganti kalau logo belum ada. */
  name: string;
  /** Nama file di public/images/sponsors/ (mis. "bank-jatim.png"). Kosongkan kalau belum ada. */
  logo?: string;
  /** Situs atau Instagram sponsor. Kosongkan kalau belum ada. */
  url?: string;
  /** true = logo sangat memanjang (mis. teks + alamat): kotaknya dilebarkan agar teks kecil tetap terbaca. */
  wide?: boolean;
  /**
   * Kunci baris: sponsor BERURUTAN dengan nilai `baris` sama (mitra sekelas) berjajar menyamping dalam satu
   * baris di semua lebar layar, ponsel juga. Logo `wide` mendapat porsi lebar lebih besar. Tanpa label kelompok.
   */
  baris?: string;
  /** true = logo bertumpuk/tinggi (rasio < ±0,8, mis. bintang + tulisan di bawahnya): kotaknya ditinggikan agar tulisannya terbaca. */
  tall?: boolean;
  /** Dimensi asli file (px) agar rasio gambar benar sebelum dimuat. Bila kosong dipakai ukuran bawaan. */
  dimensi?: { width: number; height: number };
  /** true = file PNG/SVG berlatar transparan: tampil tanpa kotak putih, menyatu dengan latar seksi. */
  blend?: boolean;
}

/** Kotak logo: satu ukuran untuk semua sponsor & mitra (tanpa tier). */
// Skala ponsel dan desktop sengaja dibedakan dan dibuat ringkas agar tetap rapi saat logo bertambah:
// ponsel muat tiga logo biasa per baris (di 375px), desktop lima atau lebih.
export const sponsorBox = { height: "h-16 md:h-20", width: "w-24 md:w-36" };

// Selama array ini kosong, seksi sponsor (`Logos.tsx`) menampilkan beberapa slot "Logo di sini".
// Berkas contoh lain di public/images/sponsors/ (kembarin*.png, nganjuk-runners.png) belum dipakai.
export const sponsors: ISponsor[] = [
  // Urutan array = urutan tampil dari atas ke bawah (logo `wide` masing-masing satu baris sendiri).
  // Mitra pertama (permintaan pemilik): paling atas. Rasio 2,3:1 tapi diberi `wide` agar teksnya terbaca.
  // Latarnya SENGAJA tidak dibuang (permintaan pemilik 18 Des 2026): putih dan abu-abu oval diselaraskan ke lavender
  // tema (sama dengan --background mode terang), sudut membulat ditanam di file; di mode gelap tampil sebagai kartu.
  { name: "Apotek Sedudo", logo: "apotek-sedudo-lavender.png", wide: true, blend: true, dimensi: { width: 609, height: 267 } },
  { name: "Reza.Photowork", logo: "reza-photowork.png", wide: true, blend: true, dimensi: { width: 910, height: 136 } },
  { name: "Berkah Mediatech", logo: "berkah-mediatech.png", blend: true, tall: true, dimensi: { width: 869, height: 765 } },
  // Logo memanjang (±7:1) dengan teks alamat kecil → `wide` melebarkan kotaknya agar terbaca.
  // File sudah dibersihkan: latar hitam asli dibuang jadi transparan, outline putih stiker dipertahankan
  // agar teks navy terbaca di atas latar terang maupun gelap.
  { name: "Sate Sor Nongko", logo: "sate-sor-nongko.png", wide: true, blend: true, baris: "konsumsi", dimensi: { width: 658, height: 105 } },
  { name: "AKE", logo: "ake.png", blend: true, baris: "konsumsi", dimensi: { width: 1336, height: 894 } },
  // Havor: latar gelap aslinya SENGAJA dipertahankan (permintaan pemilik); sudut membulat sudah ada di file,
  // jadi `blend: true` agar tidak dibungkus kotak putih lagi.
  { name: "Havor Jersey", logo: "havor-jersey-gelap.png", blend: true, baris: "pendukung", dimensi: { width: 600, height: 400 } },
  { name: "Klinik BPJS Amanah Keluarga", logo: "klinik-amanah-keluarga.png", blend: true, baris: "pendukung", dimensi: { width: 535, height: 448 } },
  { name: "PT Lintas Data Prima", logo: "lintas-data-prima.png", blend: true, baris: "pendukung", dimensi: { width: 700, height: 291 } },
  // Logo tinggi (3:4) dengan tulisan kecil di bawah → `tall` meninggikan kotaknya.
  { name: "Simbol", logo: "simbol.png", blend: true, tall: true, baris: "pendukung", dimensi: { width: 600, height: 800 } },
  // Lambang/logo bertumpuk (bukan `wide`) berjajar dalam satu baris.
  { name: "PASI (Persatuan Atletik Seluruh Indonesia)", logo: "pasi.png", blend: true, dimensi: { width: 429, height: 501 } },
];

/** Path lengkap file logo. Menerima nama file maupun path absolut (untuk fleksibilitas). */
export function sponsorLogoPath(logo: string): string {
  return logo.startsWith("/") ? logo : `${SPONSOR_LOGO_DIR}/${logo}`;
}
