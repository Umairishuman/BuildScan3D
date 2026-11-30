import fs from "node:fs";
import path from "node:path";
import { NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/**
 * URLs of the splat files in public/splats/ on this server ("/splats/<name>"). The folder is gitignored, so the
 * files exist only on the PC that made them; useAllProjects hides a hand-written card whose splatUrl is not
 * listed here, as it already does for scan bundles (Umair, 2026-11-19: the deployed site shows only what it can open).
 */
export async function GET() {
  let names: string[] = [];
  try {
    names = fs
      .readdirSync(path.join(process.cwd(), "public", "splats"))
      .filter((n) => /\.(spz|ply|splat|ksplat)$/i.test(n));
  } catch {
    // no public/splats on this server (the deployed site)
  }
  return NextResponse.json(names.sort().map((n) => `/splats/${n}`));
}
