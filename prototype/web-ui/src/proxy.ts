/*
 * Request gate (Next 16 `proxy`, the former middleware; Node runtime). Runs before every page, API route and file in
 * public/ except the built JS / CSS. What it does, in order:
 *   1. refuses state-changing requests that are not same-origin (CSRF, csrf.ts);
 *   2. looks the path up in the rule table (policy.ts): public / user / admin, default deny;
 *   3. for non-public rules reads and verifies the session cookie (server.ts) and answers
 *        no session  -> pages: redirect to /?next=<path>; everything else: 401 JSON
 *        wrong role  -> 403.
 * API routes check again themselves (defence in depth); pages rely on this gate and fetch their data through those
 * API routes. See docs/SECURITY.md §8.
 */
import { NextResponse, type NextRequest } from "next/server";
import { isSameOrigin } from "@/lib/auth/csrf";
import { ruleFor, roleAllows } from "@/lib/auth/policy";
import { safeNext, DEFAULT_AFTER_LOGIN } from "@/lib/auth/redirect";
import { cookieName, getAuthConfig, readSession } from "@/lib/auth/server";

const NO_STORE = { "Cache-Control": "no-store" };

const json = (status: number, error: string, headers: Record<string, string> = {}) =>
  NextResponse.json({ error }, { status, headers: { ...NO_STORE, ...headers } });

/** A navigation (HTML page) as opposed to an API call or a file: these are redirected to the sign-in page. */
function isPageRequest(req: NextRequest, path: string): boolean {
  if (req.method !== "GET" && req.method !== "HEAD") return false;
  if (path.startsWith("/api/") || path.startsWith("/_next/") || /\.[a-z0-9]{1,8}$/i.test(path)) return false;
  return true;
}

export function proxy(req: NextRequest) {
  const { pathname, search, searchParams } = req.nextUrl;

  // 1. CSRF: unsafe methods need a same-origin proof
  if (
    !isSameOrigin({
      method: req.method,
      origin: req.headers.get("origin"),
      referer: req.headers.get("referer"),
      secFetchSite: req.headers.get("sec-fetch-site"),
      host: req.headers.get("x-forwarded-host") ?? req.headers.get("host"),
    })
  ) {
    return json(403, "Cross-site request refused.");
  }

  // 2. the rule for this path
  const hit = ruleFor(pathname, searchParams, process.env.NODE_ENV !== "production");
  if (!hit) return json(400, "Bad request path.");

  const session = readSession(req.cookies.get(cookieName())?.value);

  if (hit.rule === "public") {
    // the sign-in page is pointless when already signed in
    if (hit.id === "login-page" && session && isPageRequest(req, pathname)) {
      return NextResponse.redirect(new URL(safeNext(searchParams.get("next"), DEFAULT_AFTER_LOGIN), req.url), { headers: NO_STORE });
    }
    return NextResponse.next();
  }

  // 3. protected: a configured server and a valid session
  if (!getAuthConfig().ok) return json(503, "Sign-in is not configured on this server.");

  if (!session) {
    if (isPageRequest(req, hit.path)) {
      const to = new URL("/", req.url);
      const back = safeNext(hit.path + search, "");
      if (back) to.searchParams.set("next", back);
      return NextResponse.redirect(to, { headers: NO_STORE });
    }
    return json(401, "Sign in required.");
  }

  if (!roleAllows(hit.rule, session.role)) {
    if (isPageRequest(req, hit.path)) {
      return new NextResponse(
        `<!doctype html><meta charset="utf-8"><title>Not allowed</title><body style="font-family:system-ui;margin:4rem auto;max-width:32rem"><h1>Not allowed</h1><p>Your account (${session.role}) cannot open this page.</p><p><a href="/dashboard">Back to the dashboard</a></p></body>`,
        { status: 403, headers: { "Content-Type": "text/html; charset=utf-8", ...NO_STORE } },
      );
    }
    return json(403, "Your account is not allowed to do this.");
  }
  return NextResponse.next();
}

export const config = {
  // everything except the built static assets (no data in them) and the dev server's hot-reload socket
  matcher: ["/((?!_next/static|_next/webpack-hmr).*)"],
};
