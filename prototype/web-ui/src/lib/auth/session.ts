/*
 * Signed session cookie value (own code, Node crypto only; the alternative was a library such as jose / iron-session).
 *
 *   v1.<payload base64url JSON>.<HMAC-SHA256 base64url>
 *
 * The HMAC covers a version label + the payload, keyed with AUTH_SESSION_SECRET. The value is signed, not encrypted:
 * it holds the account name, role, times and a random session id, nothing secret. Server only.
 */
import { createHmac, timingSafeEqual } from "node:crypto";
import type { Role, SessionClaims } from "./types";

const VERSION = "v1";
const MAX_TOKEN_LENGTH = 1024;
const CLOCK_SKEW_S = 60;

function mac(payload: string, secret: string): Buffer {
  return createHmac("sha256", secret).update(`${VERSION}|${payload}`).digest();
}

export function signSession(claims: SessionClaims, secret: string): string {
  const payload = Buffer.from(JSON.stringify(claims)).toString("base64url");
  return `${VERSION}.${payload}.${mac(payload, secret).toString("base64url")}`;
}

const isRole = (x: unknown): x is Role => x === "admin" || x === "viewer";

/** The claims when the signature is right, the structure is exact and the times are sane; otherwise null. */
export function verifySession(token: string | undefined | null, secret: string, nowS = Date.now() / 1000): SessionClaims | null {
  if (!token || typeof token !== "string" || token.length > MAX_TOKEN_LENGTH) return null;
  const parts = token.split(".");
  if (parts.length !== 3 || parts[0] !== VERSION) return null;
  const [, payload, sig] = parts;
  const given = Buffer.from(sig, "base64url");
  const want = mac(payload, secret);
  if (given.length !== want.length || !timingSafeEqual(given, want)) return null;
  let c: unknown;
  try {
    c = JSON.parse(Buffer.from(payload, "base64url").toString("utf8"));
  } catch {
    return null;
  }
  if (typeof c !== "object" || c === null) return null;
  const o = c as Record<string, unknown>;
  if (
    o.v !== 1 ||
    typeof o.sub !== "string" ||
    !o.sub ||
    !isRole(o.role) ||
    typeof o.iat !== "number" ||
    typeof o.exp !== "number" ||
    typeof o.sid !== "string" ||
    !o.sid ||
    typeof o.ep !== "number"
  ) {
    return null;
  }
  if (!Number.isFinite(o.iat) || !Number.isFinite(o.exp) || o.exp <= nowS || o.iat > nowS + CLOCK_SKEW_S) return null;
  return { v: 1, sub: o.sub, role: o.role, iat: o.iat, exp: o.exp, sid: o.sid, ep: o.ep };
}
