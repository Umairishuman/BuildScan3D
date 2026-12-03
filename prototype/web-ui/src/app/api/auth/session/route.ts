import { NextResponse, type NextRequest } from "next/server";
import { cookieName, readSession } from "@/lib/auth/server";

// Rule (lib/auth/policy.ts): signed-in user (any role). Tells the page who is signed in.
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const s = readSession(req.cookies.get(cookieName())?.value);
  if (!s) return NextResponse.json({ error: "Sign in required." }, { status: 401, headers: { "Cache-Control": "no-store" } });
  return NextResponse.json({ email: s.email, role: s.role, expiresAt: s.exp * 1000 }, { headers: { "Cache-Control": "no-store" } });
}
