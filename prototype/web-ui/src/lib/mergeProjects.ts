import type { Project } from "./mockData";

export interface MergeOptions {
  /** The scan list has arrived: leave out hand-written cards this server cannot open. */
  hideUnavailable?: boolean;
  /** Local splat files this server has ("/splats/<name>", from /api/local). */
  localSplats?: ReadonlySet<string>;
  /** Keep the demo cards (no scan at all)? False on the deployed site (D-103); only applied with hideUnavailable. */
  showDemos?: boolean;
}

/**
 * Hand-written projects + listed bundles, without duplicates (used by useAllProjects). A hand-written project
 * whose bundle is not on this server (e.g. scan-008 on Vercel) opens the published copy of the same folder
 * instead, if there is one (D-076); a bundle on this server always wins, and the copy's own id becomes an alias of
 * the card so a direct link to it still opens. Real scans first (hand-written real ones keep their place at the
 * top), then the listed bundles, then the demo cards. With `hideUnavailable` (the list has arrived), a hand-written
 * scan whose folder is neither listed on this server nor published is left out, and so is a card with only a local
 * splatUrl ("/splats/…", gitignored) not in `localSplats`: the deployed site shows only what it can open (Umair,
 * 2026-11-19). Demo cards stay unless `showDemos` is false.
 */
export function mergeProjects(handWritten: Project[], bundles: Project[], opts: MergeOptions = {}): Project[] {
  const { hideUnavailable = false, localSplats = new Set<string>(), showDemos = true } = opts;
  const localUrls = new Set(bundles.map((b) => b.scanUrl).filter((u): u is string => !!u && u.startsWith("/")));
  const replaced = new Set<string>();
  const mocks = handWritten.map((p) => {
    if (!p.scanUrl && p.splatUrl?.startsWith("/") && hideUnavailable && !localSplats.has(p.splatUrl)) return null;
    const m = p.scanUrl ? /^\/scans\/([^/]+)\/$/.exec(p.scanUrl) : null;
    if (!m || localUrls.has(p.scanUrl!)) return p;
    const copy = bundles.find((b) => !!b.scanUrl && /^https?:/.test(b.scanUrl) && b.scanUrl.endsWith(`/${m[1]}/`));
    if (!copy) return hideUnavailable ? null : p;
    replaced.add(copy.id);
    return { ...p, scanUrl: copy.scanUrl, aliases: [...(p.aliases ?? []), copy.id] };
  }).filter((p): p is Project => p !== null);
  const shown = new Set(mocks.map((p) => p.scanUrl).filter(Boolean));
  const extra = bundles.filter((b) => !shown.has(b.scanUrl) && !replaced.has(b.id));
  const realMock = mocks.filter((p) => p.scanUrl || p.splatUrl);
  const otherMock = hideUnavailable && !showDemos ? [] : mocks.filter((p) => !(p.scanUrl || p.splatUrl));
  return [...realMock, ...extra, ...otherMock];
}
