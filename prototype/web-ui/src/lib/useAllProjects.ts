"use client";

import { useEffect, useState } from "react";
import { MOCK_PROJECTS, Project } from "./mockData";
import { mergeProjects } from "./mergeProjects";
import type { LocalInfo } from "./siteMode";

const getJson = <T,>(url: string): Promise<T> =>
  fetch(url).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))));

/**
 * Hand-written projects (mockData.ts) plus every processed scan bundle in public/scans/ and every published one
 * in the R2 bucket (D-076), listed by the /api/scans route (src/lib/scanBundles.ts, src/lib/remoteBundles.ts). A bundle that a hand-written project already shows (same
 * scanUrl, e.g. newroom-scan, scan-008) is not listed twice. /api/local says which local splat files this server
 * has and whether it shows the demo cards, so on the deployed site only openable scans are listed (D-103). `loading` is true until both
 * lists have arrived; if the scan route fails, only the hand-written projects are returned and `error` says why.
 */
export function useAllProjects(): {
  projects: Project[];
  loading: boolean;
  error: string | null;
  /** /api/local's `demos`: true on a PC that serves its own scans, false on the deployed site (D-103, D-110). */
  demos: boolean;
} {
  const [bundles, setBundles] = useState<Project[]>([]);
  const [local, setLocal] = useState<{ splats: ReadonlySet<string>; demos: boolean }>({ splats: new Set(), demos: true });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      getJson<Project[]>("/api/scans"),
      // if this fails, splat-only cards are hidden and demo cards shown; not an error of the scan list
      getJson<LocalInfo>("/api/local").catch((): LocalInfo => ({ splats: [], demos: true })),
    ])
      .then(([list, info]) => {
        if (cancelled) return;
        setBundles(list);
        setLocal({ splats: new Set(info.splats), demos: info.demos !== false });
      })
      .catch((e: unknown) => {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return { projects: mergeProjects(MOCK_PROJECTS, bundles, {
      hideUnavailable: !loading && !error,
      localSplats: local.splats,
      showDemos: local.demos,
    }), loading, error, demos: local.demos };
}
