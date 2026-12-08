/**
 * Exact picks under level of detail (LoD): measuring clicks are raycast against the full-detail splats, not against the
 * reduced set that is drawn (R-203).
 *
 * Spark picks from whatever the mesh currently draws. Under LoD that is the tree's coarse splats (merged, so slightly off the
 * surface) and, with Spark's default pick subset, only 25,000 of them: distances moved by up to 5 % and some clicks hit
 * nothing (R-166). Spark drops the full-detail splats once it has built the tree, unless the mesh is made with
 * `nonLod: true` (lodConfig.ts `meshLodOptions`); then `mesh.packedSplats` (or `extSplats`) still holds all of them and
 * `SplatMesh.raycast` reads them whenever the mesh's render context says "LoD off". `withFullDetail` sets exactly that for
 * the duration of one synchronous call and puts it back, so the picture is not redrawn and does not flicker; the next frame
 * sets the context from the real state again anyway. A raycast over 1.8 - 2.5 M splats costs 150 - 290 ms on the main
 * thread (2026-11-26), so use it for a click, not for hover.
 *
 * Meshes that have no full-detail splats (a prebuilt `.rad` is paged, `lodPick=drawn`, LoD not built yet) are left as they
 * are, so they are picked from what is drawn, as before.
 */
interface Dyno<T> { value: T }
interface Counted { getNumSplats(): number }
/** The part of Spark's `SplatMesh` that this touches (structural, so it can be tested without Spark). */
export interface PickableMesh {
  context?: { enableLod: Dyno<boolean>; numSplats: Dyno<number> };
  packedSplats?: Counted;
  extSplats?: Counted;
  paged?: unknown;
  raycastIndices?: unknown;
}

/** Does the mesh hold full-detail splats next to a LoD tree that is currently being drawn? */
export function hasFullDetail(m: PickableMesh): boolean {
  const full = m.packedSplats ?? m.extSplats;
  return Boolean(m.context?.enableLod.value && !m.paged && full && full.getNumSplats() > 0);
}

/** Runs `fn` (a synchronous raycast) with every LoD mesh in `meshes` pointing at its full-detail splats; restores them after, also when `fn` throws. */
export function withFullDetail<T>(meshes: readonly unknown[], fn: () => T): T {
  const restore: Array<() => void> = [];
  for (const o of meshes) {
    const m = o as PickableMesh;
    if (!hasFullDetail(m)) continue;
    const ctx = m.context!;
    const was = { lod: ctx.enableLod.value, n: ctx.numSplats.value, ri: m.raycastIndices };
    ctx.enableLod.value = false;
    ctx.numSplats.value = (m.packedSplats ?? m.extSplats)!.getNumSplats();
    m.raycastIndices = undefined;
    restore.push(() => {
      ctx.enableLod.value = was.lod;
      ctx.numSplats.value = was.n;
      m.raycastIndices = was.ri;
    });
  }
  try {
    return fn();
  } finally {
    restore.forEach((f) => f());
  }
}
