/*
 * THE ROUTE RULE TABLE. Every page, API route and file the server answers gets one rule here (public / user / admin),
 * checked by proxy.ts for every request. First match wins; a path that matches nothing needs a signed-in user
 * (deny by default). The same table is documented in docs/SECURITY.md §8 and tested in tests/auth.test.mjs.
 *
 * Paths are normalised before matching (percent-decoding, `//`, `.` / `..`, trailing slash) so `/projects/%6Eew` or
 * `/projects//new/` cannot dodge the admin rule. Public rules match the exact normalised text; the others ignore case.
 */
import type { Role, Rule } from "./types";

export interface RouteRule {
  id: string;
  /** Human-readable pattern, for the docs. */
  pattern: string;
  rule: Rule;
  note: string;
  test: (path: string, search: URLSearchParams, dev: boolean) => boolean;
}

/** Normalised path, or null when it cannot be decoded safely (the caller answers 400). */
export function normalizePath(raw: string): string | null {
  let decoded = raw;
  // decode up to twice: `%252e` must not turn into `.` later in the chain
  for (let i = 0; i < 2; i++) {
    try {
      decoded = decodeURIComponent(decoded);
    } catch {
      return null;
    }
  }
  if (decoded.includes("\0") || decoded.includes("\\")) return null;
  const out: string[] = [];
  for (const seg of decoded.split("/")) {
    if (seg === "" || seg === ".") continue;
    if (seg === "..") out.pop();
    else out.push(seg);
  }
  return "/" + out.join("/");
}

const exact = (p: string) => (path: string) => path === p;
const under = (p: string) => (path: string) => path === p || path.startsWith(p + "/");

export const RULES: RouteRule[] = [
  { id: "login-page", pattern: "/", rule: "public", note: "Sign-in page (signed-in users are sent on to /dashboard)", test: exact("/") },
  { id: "login-api", pattern: "POST /api/auth/login", rule: "public", note: "Checks the password; CSRF-checked, rate-limited", test: exact("/api/auth/login") },
  { id: "logout-api", pattern: "POST /api/auth/logout", rule: "public", note: "Idempotent: clears the cookie it is sent and revokes that session; CSRF-checked", test: exact("/api/auth/logout") },
  { id: "session-api", pattern: "GET /api/auth/session", rule: "user", note: "Who am I (account, role, expiry)", test: exact("/api/auth/session") },
  { id: "brand-images", pattern: "/images/*", rule: "public", note: "Logo and login picture, needed before sign-in", test: under("/images") },
  { id: "favicon", pattern: "/favicon.ico", rule: "public", note: "", test: exact("/favicon.ico") },
  { id: "next-static", pattern: "/_next/static/*", rule: "public", note: "Built JS / CSS (no data; the proxy matcher skips it)", test: under("/_next/static") },
  {
    id: "next-image-public",
    pattern: "/_next/image?url=/images/*",
    rule: "public",
    note: "Image optimiser, only for the brand images of the sign-in page",
    test: (path, search) => {
      if (path !== "/_next/image") return false;
      const url = search.get("url");
      if (!url || !url.startsWith("/") || url.startsWith("//")) return false;
      const n = normalizePath(url.split("?")[0]);
      return n !== null && n.startsWith("/images/");
    },
  },
  { id: "dev-overlay", pattern: "/__nextjs*, /_next/webpack-hmr (next dev only)", rule: "public", note: "Error overlay of the dev server; does not exist in a production build", test: (path, _s, dev) => dev && (path.startsWith("/__nextjs") || path.startsWith("/_next/webpack-hmr")) },
  { id: "new-project", pattern: "/projects/new", rule: "admin", note: "Create a project / upload plans: admin only", test: under("/projects/new") },
  // everything below is explicit documentation of the default, so the table lists every area of the app
  { id: "pages", pattern: "/dashboard, /projects, /viewer/*, /floorplan/*, /workspace/*", rule: "user", note: "App pages", test: (p) => ["/dashboard", "/projects", "/viewer", "/floorplan", "/workspace"].some((x) => under(x)(p)) },
  { id: "api-data", pattern: "/api/scans, /api/scans/<folder>/plan, /api/local", rule: "user", note: "Scan list, plan images, local file list", test: (p) => under("/api/scans")(p) || under("/api/local")(p) },
  { id: "scan-files", pattern: "/scans/*, /splats/*, /thumbnails/*, /floorplans/*", rule: "user", note: "Scan bundles (scan.json, .spz / .sog, mesh.glb) and pictures served from public/", test: (p) => ["/scans", "/splats", "/thumbnails", "/floorplans"].some((x) => under(x)(p)) },
];

export const DEFAULT_RULE: Rule = "user";

/** The rule for a request. `rawPath` is the URL pathname as received; null when it cannot be normalised. */
export function ruleFor(rawPath: string, search: URLSearchParams = new URLSearchParams(), dev = false): { rule: Rule; id: string; path: string } | null {
  const path = normalizePath(rawPath);
  if (path === null) return null;
  for (const r of RULES) {
    // public rules: exact text only (a case or encoding trick must not widen them); the rest ignore case
    const subject = r.rule === "public" ? path : path.toLowerCase();
    if (r.test(subject, search, dev)) return { rule: r.rule, id: r.id, path };
  }
  return { rule: DEFAULT_RULE, id: "default-deny", path };
}

export function roleAllows(rule: Rule, role: Role | null): boolean {
  if (rule === "public") return true;
  if (!role) return false;
  return rule === "user" || role === "admin";
}
