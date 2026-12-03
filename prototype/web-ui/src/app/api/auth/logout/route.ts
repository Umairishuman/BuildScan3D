import { NextResponse, type NextRequest } from "next/server";
import { isSameOrigin } from "@/lib/auth/csrf";
import { originInput, cookieName, cookieOptions, readSession, revokeSession } from "@/lib/auth/server";

// Rule (lib/auth/policy.ts): public, POST only, idempotent. Same-origin only. Clears the cookie it is sent and revokes
// that session, so the cookie value stops working on this server even if someone copied it.
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: NextRequest) {
  if (!isSameOrigin(originInput(req))) {
    return NextResponse.json({ error: "Cross-site request refused." }, { status: 403, headers: { "Cache-Control": "no-store" } });
  }
  const session = readSession(req.cookies.get(cookieName())?.value);
  if (session) revokeSession(session.sid, session.exp);
  const res = NextResponse.json({ ok: true }, { headers: { "Cache-Control": "no-store" } });
  res.cookies.set(cookieName(), "", { ...cookieOptions(0), maxAge: 0 });
  return res;
}
