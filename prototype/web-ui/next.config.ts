import type { NextConfig } from "next";

/*
 * Security headers for every page (security framework, docs/SECURITY.md, controls W1 - W4; 2026-11-28).
 *
 * The Content Security Policy allows only what the viewer needs:
 *  - scripts from this site, plus inline scripts (Next.js hydration, no nonces) and WebAssembly ('wasm-unsafe-eval':
 *    Spark's splat sorter); 'unsafe-eval' only for `next dev` (hot reload);
 *  - workers from blob: / data: URLs (Spark starts its sort workers that way);
 *  - fetches to this site and to https: hosts (scan bundles and thumbnails in the public R2 bucket, D-076), and
 *    data: / blob: (Spark's inlined worker / wasm payloads);
 *  - no plugins, no framing by other sites (clickjacking), forms only to this site.
 */
const dev = process.env.NODE_ENV !== "production";

const csp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:${dev ? " 'unsafe-eval'" : ""}`,
  "worker-src 'self' blob: data:",
  `connect-src 'self' https: blob: data:${dev ? " ws: wss:" : ""}`,
  "img-src 'self' data: blob: https:",
  "style-src 'self' 'unsafe-inline'",
  "font-src 'self' data:",
  "media-src 'self' blob:",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

const securityHeaders = [
  { key: "Content-Security-Policy", value: csp },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  // the viewer needs none of these device features; a compromised script cannot ask for them either
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=(), usb=()" },
];

const nextConfig: NextConfig = {
  poweredByHeader: false,
  images: {
    qualities: [75, 100],
  },
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
};

export default nextConfig;
