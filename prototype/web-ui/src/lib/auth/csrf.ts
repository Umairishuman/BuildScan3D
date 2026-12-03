/*
 * CSRF protection for every request that changes state (anything but GET / HEAD / OPTIONS).
 * Layers: SameSite=Lax session cookie (cookie.ts) + this origin check + JSON-only bodies (a cross-site form cannot send
 * `application/json`, and a cross-site script needs a CORS preflight the site never grants).
 */

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);

export interface OriginInput {
  method: string;
  origin?: string | null;
  referer?: string | null;
  secFetchSite?: string | null;
  /** The host the request was addressed to (x-forwarded-host, else Host). */
  host?: string | null;
}

function hostOf(url: string | null | undefined): string | null {
  if (!url || url === "null") return null;
  try {
    return new URL(url).host.toLowerCase();
  } catch {
    return null;
  }
}

/** Safe methods pass. Others need a same-origin Origin (or Referer, or `Sec-Fetch-Site: same-origin`); a missing proof is refused. */
export function isSameOrigin(i: OriginInput): boolean {
  if (SAFE_METHODS.has(i.method.toUpperCase())) return true;
  const host = (i.host ?? "").split(",")[0].trim().toLowerCase();
  if (!host) return false;
  const site = i.secFetchSite?.toLowerCase();
  if (site && site !== "same-origin" && site !== "none") return false; // the browser says it is cross-site
  if (i.origin) return hostOf(i.origin) === host;
  if (i.referer) return hostOf(i.referer) === host;
  return site === "same-origin";
}

/** JSON body required on the auth routes. */
export function isJson(contentType: string | null | undefined): boolean {
  return /^application\/json\s*(;|$)/i.test(contentType ?? "");
}
