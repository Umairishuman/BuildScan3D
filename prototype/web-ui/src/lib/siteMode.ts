/**
 * Server-side: is this a PC that serves its own scans (true) or the deployed site (false)? Local bundles
 * (public/scans/), local splat files and the demo cards are shown only on such a PC; the deployed site shows only
 * published scans (Umair, 2026-11-19; demo cards: D-103). Vercel sets VERCEL=1 itself; SCANS_LOCAL=1 / 0 overrides it.
 */
export function listLocal(): boolean {
  const o = process.env.SCANS_LOCAL?.trim();
  if (o === "0" || o === "1") return o === "1";
  return !process.env.VERCEL;
}

/** What this server has besides the scan list (read by useAllProjects). */
export interface LocalInfo {
  /** "/splats/<name>" for every splat file in public/splats/ (gitignored: only on the PC that made them). */
  splats: string[];
  /** Show the demo cards (projects without a real scan)? Only on a local PC, not on the deployed site (D-103). */
  demos: boolean;
}
