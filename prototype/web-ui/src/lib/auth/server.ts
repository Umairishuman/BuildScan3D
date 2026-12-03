/*
 * Server-side glue: reads the AUTH_* environment, turns a request's cookie into a session, and builds the cookie.
 * Used by proxy.ts and the /api/auth routes. Not imported by client code.
 */
import { randomBytes } from "node:crypto";
import type { OriginInput } from "./csrf";
import { verifySession } from "./session";
import { parseUsers } from "./users";
import type { Account, Role, SessionClaims } from "./types";

export interface AuthConfig {
  secret: string;
  users: Map<string, Account>;
  ttlS: number;
  epoch: number;
}

export type ConfigResult = { ok: true; config: AuthConfig } | { ok: false; reason: string };

const MIN_SECRET = 32;
let cache: { key: string; result: ConfigResult } | null = null;

/** The AUTH_* settings, or why there are none. Missing settings mean nobody can sign in (fail closed), never a default login. */
export function getAuthConfig(env: NodeJS.ProcessEnv = process.env): ConfigResult {
  const secret = env.AUTH_SESSION_SECRET ?? "";
  const rawUsers = env.AUTH_USERS ?? "";
  const hours = env.AUTH_SESSION_HOURS ?? "";
  const epoch = env.AUTH_SESSION_EPOCH ?? "";
  const key = [secret, rawUsers, hours, epoch].join("\u0001");
  if (cache && cache.key === key) return cache.result;

  let result: ConfigResult;
  const { users, errors } = parseUsers(rawUsers);
  if (secret.length < MIN_SECRET) {
    result = { ok: false, reason: `AUTH_SESSION_SECRET must be set to at least ${MIN_SECRET} characters` };
  } else if (users.size === 0) {
    result = { ok: false, reason: "AUTH_USERS holds no valid account" };
  } else {
    const h = Number(hours || 8);
    const ttlS = Math.round((Number.isFinite(h) ? Math.min(72, Math.max(1, h)) : 8) * 3600);
    const ep = Number.isInteger(Number(epoch || 0)) ? Number(epoch || 0) : 0;
    result = { ok: true, config: { secret, users, ttlS, epoch: ep } };
  }
  if (errors.length) console.error(`[auth] AUTH_USERS: ${errors.join("; ")}`);
  if (!result.ok) console.error(`[auth] not configured: ${result.reason}`);
  cache = { key, result };
  return result;
}

// ---- cookie ---------------------------------------------------------------------------------------------------

const isProd = () => process.env.NODE_ENV === "production";
/** Secure cookie everywhere except `next dev`; AUTH_COOKIE_SECURE=0 opts out for a plain-http LAN test (ignored on Vercel). */
export const cookieSecure = () => (process.env.VERCEL ? true : process.env.AUTH_COOKIE_SECURE === "0" ? false : isProd());
/** `__Host-` prefix (browser-enforced: Secure, Path=/, no Domain) whenever the cookie is Secure. */
export const cookieName = () => (cookieSecure() ? "__Host-bs_session" : "bs_session");

export function cookieOptions(maxAgeS: number) {
  return { httpOnly: true, secure: cookieSecure(), sameSite: "lax" as const, path: "/", maxAge: maxAgeS };
}

// ---- revoked sessions (logout) -----------------------------------------------------------------------------------

type Revoked = Map<string, number>;
const g = globalThis as unknown as { __bsRevoked?: Revoked };
const revoked = (): Revoked => (g.__bsRevoked ??= new Map());

/** Remember a session id until it would have expired anyway. Per server process: see docs/SECURITY.md §8 (limits). */
export function revokeSession(sid: string, expS: number): void {
  const m = revoked();
  const now = Date.now() / 1000;
  for (const [k, e] of m) if (e <= now) m.delete(k);
  if (m.size > 20000) m.delete(m.keys().next().value as string);
  m.set(sid, expS);
}
export const isRevoked = (sid: string) => revoked().has(sid);

// ---- reading and making sessions -------------------------------------------------------------------------------

export interface Session {
  email: string;
  /** Taken from the account table, not from the cookie: a changed or removed account takes effect at once. */
  role: Role;
  sid: string;
  exp: number;
}

/** The session behind a cookie value, or null (bad signature, expired, revoked, wrong epoch, unknown account). */
export function readSession(token: string | undefined | null): Session | null {
  const cfg = getAuthConfig();
  if (!cfg.ok) return null;
  const c = verifySession(token, cfg.config.secret);
  if (!c || c.ep !== cfg.config.epoch || isRevoked(c.sid)) return null;
  const account = cfg.config.users.get(c.sub);
  if (!account) return null;
  return { email: account.email, role: account.role, sid: c.sid, exp: c.exp };
}

export function newClaims(account: Account, cfg: AuthConfig, nowS = Math.floor(Date.now() / 1000)): SessionClaims {
  return {
    v: 1,
    sub: account.email,
    role: account.role,
    iat: nowS,
    exp: nowS + cfg.ttlS,
    sid: randomBytes(16).toString("base64url"),
    ep: cfg.epoch,
  };
}

/** Is this server behind a proxy that sets X-Forwarded-* (Vercel, or AUTH_TRUST_PROXY=1)? Only then are those headers believed. */
const behindProxy = () => !!process.env.VERCEL || process.env.AUTH_TRUST_PROXY === "1";

/** What csrf.ts needs from a request. The forwarded host is used only behind a trusted proxy. */
export function originInput(req: { method: string; headers: Headers }): OriginInput {
  const h = req.headers;
  return {
    method: req.method,
    origin: h.get("origin"),
    referer: h.get("referer"),
    secFetchSite: h.get("sec-fetch-site"),
    host: (behindProxy() ? h.get("x-forwarded-host") : null) ?? h.get("host"),
  };
}

/** Client address for rate limiting: only trusted behind a proxy that sets it. */
export function clientKey(headers: Headers): string {
  if (!behindProxy()) return "direct";
  const v = headers.get("x-real-ip") ?? headers.get("x-forwarded-for")?.split(",")[0] ?? "";
  return v.trim().slice(0, 64) || "unknown";
}
