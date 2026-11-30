"use client";

import { useEffect, useState } from "react";
import { MOCK_PROJECTS, Project } from "./mockData";
import { mergeProjects } from "./mergeProjects";

const getJson = <T,>(url: string): Promise<T> =>
  fetch(url).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))));

/**
 * Hand-written projects (mockData.ts) plus every processed scan bundle in public/scans/ and every published one
 * in the R2 bucket (D-076), listed by the /api/scans route (src/lib/scanBundles.ts, src/lib/remoteBundles.ts). A bundle that a hand-written project already shows (same
 * scanUrl, e.g. newroom-scan, scan-008) is not listed twice. /api/splats says which local splat files this server
 * has, so a hand-written card whose file is missing (the deployed site) is left out. `loading` is true until both
 * lists have arrived; if the scan route fails, only the hand-written projects are returned and `error` says why.
 */
export function useAllProjects(): { projects: Project[]; loading: boolean; error: string | null } {
  const [bundles, setBundles] = useState<Project[]>([]);
  const [splats, setSplats] = useState<ReadonlySet<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      getJson<Project[]>("/api/scans"),
      // a failing splat list only hides splat-only cards; it is not an error of the scan list
      getJson<string[]>("/api/splats").catch(() => [] as string[]),
    ])
      .then(([list, splatList]) => {
        if (cancelled) return;
        setBundles(list);
        setSplats(new Set(splatList));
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

  return { projects: mergeProjects(MOCK_PROJECTS, bundles, !loading && !error, splats), loading, error };
}
