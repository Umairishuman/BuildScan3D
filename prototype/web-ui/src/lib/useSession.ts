"use client";

import { useEffect, useState } from "react";

export interface ClientSession {
  email: string;
  role: "admin" | "viewer";
  expiresAt: number;
}

/**
 * Who is signed in, from GET /api/auth/session. This only shapes the screen (hides buttons the role cannot use,
 * shows the account); every rule is enforced on the server (proxy.ts, lib/auth/policy.ts).
 * `session` is null while loading and when the request fails.
 */
export function useSession(): { session: ClientSession | null; loading: boolean } {
  const [state, setState] = useState<{ session: ClientSession | null; loading: boolean }>({ session: null, loading: true });
  useEffect(() => {
    let alive = true;
    fetch("/api/auth/session", { cache: "no-store" })
      .then((r) => (r.ok ? (r.json() as Promise<ClientSession>) : null))
      .catch(() => null)
      .then((session) => alive && setState({ session, loading: false }));
    return () => {
      alive = false;
    };
  }, []);
  return state;
}

/** Ends the session on the server (cookie cleared, session revoked), then goes to the sign-in page. */
export async function signOut(): Promise<void> {
  try {
    await fetch("/api/auth/logout", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
  } finally {
    window.location.replace("/");
  }
}
