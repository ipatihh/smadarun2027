import { lebar as LEBAR } from "./lebarGambar.json";

/**
 * Loader global next/image (`images.loaderFile` di next.config): mengarah ke varian WebP buatan
 * `scripts/buat-varian-gambar.mjs`, bukan ke pengolah gambar Vercel yang kuotanya terbatas (402 bila habis).
 * Hanya untuk gambar di public/images; path lain dikembalikan apa adanya.
 */
export default function loaderGambar({ src, width }: { src: string; width: number }): string {
  if (!src.startsWith("/images/") || !/\.(jpe?g|png|webp)$/i.test(src)) return src;
  const pilihan = LEBAR.find((w) => w >= width) ?? LEBAR[LEBAR.length - 1];
  return `/_img/${src.slice("/images/".length)}.${pilihan}.webp`;
}
