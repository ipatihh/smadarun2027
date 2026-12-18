// Catatan: script-src memakai 'unsafe-inline' (bukan nonce/'strict-dynamic') supaya halaman tetap
// bisa di-static-generate (Next.js App Router butuh headers() dinamis per-request untuk nonce,
// yang memaksa seluruh halaman jadi server-rendered). Aman untuk app ini karena tidak ada
// dangerouslySetInnerHTML kecuali JSON-LD SEO di app/page.tsx (dibuat server, "<" di-escape, tanpa eval).
const ContentSecurityPolicy = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  "connect-src 'self' https://www.google-analytics.com https://*.google-analytics.com https://www.googletagmanager.com",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  "upgrade-insecure-requests",
].join("; ");

/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    // JANGAN kembali ke pengolah gambar bawaan Vercel: kuota Hobby dipakai bersama semua project setim
    // (termasuk kembar.in) dan bila habis gambar baru dibalas 402 alias rusak (18 Des 2026). Varian WebP dibuat
    // saat build oleh scripts/buat-varian-gambar.mjs; daftar lebar di bawah harus sama dengan src/lib/lebarGambar.json.
    loader: "custom",
    loaderFile: "./src/lib/loaderGambar.ts",
    imageSizes: [256, 384],
    deviceSizes: [640, 1080, 1920],
  },
  async headers() {
    return [
      {
        // Berlaku untuk seluruh route (halaman & API)
        source: "/:path*",
        headers: [
          { key: "Content-Security-Policy", value: ContentSecurityPolicy },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          {
            key: "Permissions-Policy",
            value: "camera=(), microphone=(), geolocation=(), payment=()",
          },
          {
            key: "Strict-Transport-Security",
            value: "max-age=63072000; includeSubDomains; preload",
          },
        ],
      },
    ];
  },
};

export default nextConfig;