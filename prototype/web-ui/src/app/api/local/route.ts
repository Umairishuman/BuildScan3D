import fs from "node:fs";
import path from "node:path";
import { NextResponse } from "next/server";
import { listLocal, type LocalInfo } from "@/lib/siteMode";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  let names: string[] = [];
  try {
    names = fs
      .readdirSync(path.join(process.cwd(), "public", "splats"))
      .filter((n) => /\.(spz|ply|splat|ksplat)$/i.test(n));
  } catch {
    // no public/splats on this server (the deployed site)
  }
  const info: LocalInfo = { splats: names.sort().map((n) => `/splats/${n}`), demos: listLocal() };
  return NextResponse.json(info);
}
