/**
 * The page to go to after signing in, taken from `?next=`. Only a path on this site is accepted: it must start with a
 * single `/`, and after parsing against a dummy origin it must still be on that origin. Anything else (`//evil.com`,
 * `/\evil.com`, `https://evil.com`, `javascript:`, control characters, an API path, the login page itself) gives the
 * fallback.
 */
export const DEFAULT_AFTER_LOGIN = "/dashboard";

export function safeNext(next: unknown, fallback: string = DEFAULT_AFTER_LOGIN): string {
  if (typeof next !== "string" || next.length === 0 || next.length > 512) return fallback;
  if (!next.startsWith("/") || next.startsWith("//") || next.startsWith("/\\")) return fallback;
  if (/[\u0000-\u001f\u007f\\]/.test(next)) return fallback;
  let url: URL;
  try {
    url = new URL(next, "http://site.invalid");
  } catch {
    return fallback;
  }
  if (url.origin !== "http://site.invalid") return fallback;
  let path: string;
  try {
    path = decodeURIComponent(url.pathname).toLowerCase();
    // an encoded control character (%0d%0a ...) is refused too: nothing legitimate sends one
    if (/[\u0000-\u001f\u007f\\]/.test(decodeURIComponent(url.pathname + url.search))) return fallback;
  } catch {
    return fallback;
  }
  if (path.startsWith("//") || path === "/" || path.startsWith("/api/") || path.startsWith("/_next")) return fallback;
  return url.pathname + url.search;
}
