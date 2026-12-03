/*
 * The account table, read from the environment (AUTH_USERS). There is no database and no user model.
 *
 *   AUTH_USERS="zaid@example.com:admin:scrypt.15.8.1.<salt>.<hash>;viewer@example.com:viewer:scrypt.15.8.1.<salt>.<hash>"
 *
 * Entries are separated by `;` (or a newline), the fields by `:` (account, role, hash). Make a hash with
 * `node scripts/hash-password.mjs`. A malformed entry is skipped and reported, never half-accepted.
 */
import type { Account } from "./types";

export interface ParsedUsers {
  users: Map<string, Account>;
  /** One message per skipped entry (no hash text in it). */
  errors: string[];
}

const EMAIL = /^[^\s:;@]{1,64}@[^\s:;@]{1,255}$/;

export function parseUsers(raw: string | undefined): ParsedUsers {
  const users = new Map<string, Account>();
  const errors: string[] = [];
  const entries = (raw ?? "").split(/[;\n\r]+/).map((s) => s.trim()).filter(Boolean);
  entries.forEach((entry, i) => {
    const [name, role, ...rest] = entry.split(":");
    const hash = rest.join(":");
    const email = (name ?? "").trim().toLowerCase();
    if (!EMAIL.test(email)) return void errors.push(`entry ${i + 1}: account name is not an e-mail address`);
    if (role !== "admin" && role !== "viewer") return void errors.push(`entry ${i + 1}: role must be admin or viewer`);
    if (!hash.startsWith("scrypt.")) return void errors.push(`entry ${i + 1}: hash must start with "scrypt." (scripts/hash-password.mjs)`);
    if (users.has(email)) return void errors.push(`entry ${i + 1}: duplicate account`);
    users.set(email, { email, role, hash });
  });
  return { users, errors };
}
