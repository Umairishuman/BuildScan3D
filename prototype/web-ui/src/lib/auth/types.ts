/** The two roles. admin: everything a viewer can do + creating projects / uploading plans. viewer: read-only. */
export type Role = "admin" | "viewer";

/** Who may reach a route: anyone, any signed-in user, or an admin only. */
export type Rule = "public" | "user" | "admin";

/** What a valid session cookie says (the role is re-read from the account table on every request, not trusted from here). */
export interface SessionClaims {
  v: 1;
  /** Account name (e-mail, lower case). */
  sub: string;
  role: Role;
  /** Issued at / expires at, seconds since 1970. */
  iat: number;
  exp: number;
  /** Random session id: lets a logout revoke this session. */
  sid: string;
  /** Session epoch (AUTH_SESSION_EPOCH): raising it signs everybody out. */
  ep: number;
}

export interface Account {
  email: string;
  role: Role;
  /** `scrypt.<log2N>.<r>.<p>.<salt>.<hash>`, see password.ts. */
  hash: string;
}
