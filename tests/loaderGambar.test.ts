import { describe, expect, it } from "vitest";
import loaderGambar from "@/lib/loaderGambar";
import { lebar } from "@/lib/lebarGambar.json";
import nextConfig from "../next.config.mjs";

describe("loaderGambar", () => {
  it("mengarah ke varian buatan sendiri, bukan pengolah gambar Vercel", () => {
    expect(loaderGambar({ src: "/images/sponsors/ake.png", width: 384 })).toBe("/_img/sponsors/ake.png.384.webp");
  });
  it("membulatkan lebar ke varian yang tersedia", () => {
    expect(loaderGambar({ src: "/images/a.jpg", width: 300 })).toBe("/_img/a.jpg.384.webp");
    expect(loaderGambar({ src: "/images/a.jpg", width: 9999 })).toBe("/_img/a.jpg.1920.webp");
  });
  it("membiarkan SVG dan path di luar /images", () => {
    expect(loaderGambar({ src: "/images/a.svg", width: 384 })).toBe("/images/a.svg");
    expect(loaderGambar({ src: "/icon.png", width: 384 })).toBe("/icon.png");
  });
  it("daftar lebar sama dengan next.config", () => {
    expect([...nextConfig.images!.imageSizes!, ...nextConfig.images!.deviceSizes!]).toEqual(lebar);
  });
});
