/*
 * Password hashing with Node's built-in scrypt (no dependency). Server only.
 *
 * Stored form: `scrypt.<log2N>.<r>.<p>.<salt>.<hash>` (salt and hash base64url). The text has no `$`, `:`, `;` or `#`,
 * so it survives .env files (Next expands `$`) and the AUTH_USERS list format (users.ts).
 */
import { randomBytes, scrypt, timingSafeEqual } from "node:crypto";

const KEYLEN = 32;
const SALT_BYTES = 16;
export const MAX_PASSWORD_LENGTH = 256; // longer input is refused before any hashing (cost control)
export const MIN_NEW_PASSWORD_LENGTH = 12; // enforced by scripts/hash-password.mjs when an account is made
export const DEFAULT_PARAMS = { log2N: 15, r: 8, p: 1 } as const; // N = 32768: about 50 - 100 ms, 32 MiB

function derive(password: string, salt: Buffer, log2N: number, r: number, p: number): Promise<Buffer> {
  const N = 2 ** log2N;
  return new Promise((resolve, reject) => {
    scrypt(
      password.normalize("NFKC"),
      salt,
      KEYLEN,
      { N, r, p, maxmem: 256 * N * r },
      (err, key) => (err ? reject(err) : resolve(key)),
    );
  });
}

export async function hashPassword(password: string, params = DEFAULT_PARAMS): Promise<string> {
  const salt = randomBytes(SALT_BYTES);
  const key = await derive(password, salt, params.log2N, params.r, params.p);
  return ["scrypt", params.log2N, params.r, params.p, salt.toString("base64url"), key.toString("base64url")].join(".");
}

interface Parsed {
  log2N: number;
  r: number;
  p: number;
  salt: Buffer;
  key: Buffer;
}

function parse(encoded: string): Parsed | null {
  const parts = encoded.split(".");
  if (parts.length !== 6 || parts[0] !== "scrypt") return null;
  const [log2N, r, p] = [Number(parts[1]), Number(parts[2]), Number(parts[3])];
  // bounds keep a mistyped or tampered setting from allocating gigabytes
  if (!Number.isInteger(log2N) || log2N < 10 || log2N > 17) return null;
  if (!Number.isInteger(r) || r < 1 || r > 16) return null;
  if (!Number.isInteger(p) || p < 1 || p > 4) return null;
  const salt = Buffer.from(parts[4], "base64url");
  const key = Buffer.from(parts[5], "base64url");
  if (salt.length < 8 || key.length !== KEYLEN) return null;
  return { log2N, r, p, salt, key };
}

/** True only for the right password. Constant-time comparison of the derived keys; a malformed hash is a plain false. */
export async function verifyPassword(password: string, encoded: string): Promise<boolean> {
  if (typeof password !== "string" || password.length === 0 || password.length > MAX_PASSWORD_LENGTH) return false;
  const parsed = parse(encoded);
  if (!parsed) return false;
  const key = await derive(password, parsed.salt, parsed.log2N, parsed.r, parsed.p);
  return key.length === parsed.key.length && timingSafeEqual(key, parsed.key);
}

let dummy: Promise<string> | null = null;
/**
 * A hash nobody knows the password of. Login checks the typed password against this when the account does not exist,
 * so "unknown account" and "wrong password" take the same time.
 */
export function dummyHash(): Promise<string> {
  dummy ??= hashPassword(randomBytes(24).toString("base64url"));
  return dummy;
}
