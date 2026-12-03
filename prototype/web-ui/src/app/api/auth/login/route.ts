import { NextResponse, type NextRequest } from "next/server";
import { isJson, isSameOrigin } from "@/lib/auth/csrf";
import { dummyHash, MAX_PASSWORD_LENGTH, verifyPassword } from "@/lib/auth/password";
import { FailureLimiter } from "@/lib/auth/rateLimit";
import { safeNext } from "@/lib/auth/redirect";
import { signSession } from "@/lib/auth/session";
import { clientKey, cookieName, cookieOptions, getAuthConfig, newClaims } from "@/lib/auth/server";

// Rule (lib/auth/policy.ts): public, POST only. Same-origin + JSON body only, rate-limited on failures.
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const NO_STORE = { "Cache-Control": "no-store" };
const MAX_BODY = 4096;
const WINDOW_MS = 15 * 60 * 1000;
/** Failures allowed per 15 minutes: per client address, and per account name typed (existing or not). */
const g = globalThis as unknown as { __bsLoginIp?: FailureLimiter; __bsLoginAccount?: FailureLimiter };
const byIp = () => (g.__bsLoginIp ??= new FailureLimiter(10, WINDOW_MS));
const byAccount = () => (g.__bsLoginAccount ??= new FailureLimiter(5, WINDOW_MS));

const reply = (status: number, body: Record<string, unknown>, headers: Record<string, string> = {}) =>
  NextResponse.json(body, { status, headers: { ...NO_STORE, ...headers } });

export async function POST(req: NextRequest) {
  if (
    !isSameOrigin({
      method: "POST",
      origin: req.headers.get("origin"),
      referer: req.headers.get("referer"),
      secFetchSite: req.headers.get("sec-fetch-site"),
      host: req.headers.get("x-forwarded-host") ?? req.headers.get("host"),
    })
  ) {
    return reply(403, { error: "Cross-site request refused." });
  }
  if (!isJson(req.headers.get("content-type"))) return reply(415, { error: "Send JSON." });

  const cfg = getAuthConfig();
  if (!cfg.ok) return reply(503, { error: "Sign-in is not configured on this server." });

  const text = await req.text();
  if (text.length > MAX_BODY) return reply(413, { error: "Request too large." });
  let body: { email?: unknown; password?: unknown; next?: unknown };
  try {
    body = JSON.parse(text);
  } catch {
    return reply(400, { error: "Invalid request." });
  }
  const email = typeof body.email === "string" ? body.email.trim().toLowerCase() : "";
  const password = typeof body.password === "string" ? body.password : "";
  if (!email || email.length > 320 || !password || password.length > MAX_PASSWORD_LENGTH) {
    return reply(400, { error: "Enter your e-mail and password." });
  }

  const ip = clientKey(req.headers);
  for (const [limiter, key] of [[byIp(), ip], [byAccount(), email]] as const) {
    const c = limiter.check(key);
    if (!c.allowed) {
      console.warn(`[auth] login blocked (too many failures) client=${ip}`);
      return reply(429, { error: "Too many failed sign-in attempts. Try again later." }, { "Retry-After": String(c.retryAfterS) });
    }
  }

  // Always run scrypt, against a dummy hash for an unknown account: same work, same answer for both failures.
  const account = cfg.config.users.get(email);
  const passwordOk = await verifyPassword(password, account ? account.hash : await dummyHash());
  if (!account || !passwordOk) {
    byIp().fail(ip);
    byAccount().fail(email);
    console.warn(`[auth] failed sign-in client=${ip}`);
    return reply(401, { error: "Invalid e-mail or password." });
  }

  byAccount().reset(email); // not the per-address count: a valid login must not wipe the failures of a guesser
  const claims = newClaims(account, cfg.config);
  const res = reply(200, { ok: true, role: account.role, redirect: safeNext(body.next) });
  res.cookies.set(cookieName(), signSession(claims, cfg.config.secret), cookieOptions(cfg.config.ttlS));
  console.info(`[auth] sign-in ${account.role} client=${ip}`);
  return res;
}
