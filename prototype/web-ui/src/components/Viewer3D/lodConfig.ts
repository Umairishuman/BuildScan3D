/**
 * Level-of-detail (LoD) settings of the splat viewer (FR9 / NFR5: adaptive splat budget).
 *
 * Spark 2.3.1 can draw a reduced set of splats: it builds a LoD tree when the scan loads (`SplatMesh({ lod })`) and every
 * frame picks the splats that matter for the camera, up to a budget (`SparkRenderer({ lodSplatCount | lodSplatScale })`),
 * no smaller than `lodRenderScale` pixels. This module only reads the settings from the page address so that the same
 * build can be measured with LoD off and on, with different budgets, without a rebuild:
 *
 *   ?lod=off | on | quality | auto   (default off until measured: D-116 pending); auto = on + adaptiveBudget.ts
 *   &lodCount=1500000           target number of splats drawn (default: Spark's, 2.5 M desktop / 1 - 1.5 M mobile)
 *   &lodScale=0.5               multiplier on that default budget
 *   &lodRender=2                smallest splat drawn, in pixels (default 1)
 *   &lodInflate=1               soften instead of fading out far splats
 *   &lodTraverse=standard       how Spark walks the LoD tree (default dynamic when LoD is on: it halved the frame time, R-166)
 *   &lodKnob=scale | count      what ?lod=auto changes: the smallest splat size (default) or the splat count
 *   &pixelRatio=0.75            render resolution (default: the screen's, at most 1.5); lower = faster on a weak GPU
 *   &lodMin=1000000             ?lod=auto uses LoD only on scans with at least this many splats (it costs load time)
 *   &lodRes=off                 ?lod=auto also lowers the render resolution when the splat detail is at its minimum (default on)
 *   &lodWindowMs=600            ?lod=auto decides after this many ms of moving frames even if fewer than 12 came (default 600; 0 = count frames only)
 *   &lodPick=drawn              measuring clicks pick from the splats that are drawn (default full: from the full-detail splats Spark
 *                               is told to keep, so distances equal LoD off, R-203; drawn = the older behaviour, saves that memory)
 *   &stats=1                    small readout of frame time and splats drawn (also window.__bsStats())
 */
export type LodMode = "off" | "on" | "quality" | "auto";

export interface LodConfig {
  mode: LodMode;
  /** Target splat count (Spark `lodSplatCount`), undefined = Spark's platform default. */
  count?: number;
  scale?: number;
  render?: number;
  inflate?: boolean;
  traverse: "dynamic" | "standard";
  knob: "scale" | "count";
  /** Render pixel ratio override (testing; default min(devicePixelRatio, 1.5)). */
  ratio?: number;
  minSplats: number;
  res: boolean;
  /** ?lod=auto: a decision window also closes after this many ms of moving frames; undefined = the controller's default, 0 = frames only. */
  windowMs?: number;
  /** Measuring clicks: raycast the full-detail splats kept next to the LoD tree ("full", default) or the drawn ones ("drawn"). */
  pick: "full" | "drawn";
  stats: boolean;
}

const num = (v: string | null, min: number, max: number): number | undefined => {
  if (v === null || v.trim() === "") return undefined;
  const n = Number(v);
  return Number.isFinite(n) && n >= min && n <= max ? n : undefined;
};

/** Reads the LoD settings from a query string; anything unknown or out of range is ignored (LoD stays off). */
export function parseLodConfig(search: string): LodConfig {
  const q = new URLSearchParams(search);
  const m = q.get("lod");
  const mode: LodMode = m === "on" || m === "quality" || m === "auto" ? m : "off";
  return {
    mode,
    count: num(q.get("lodCount"), 10_000, 20_000_000),
    scale: num(q.get("lodScale"), 0.05, 8),
    render: num(q.get("lodRender"), 0.5, 10),
    inflate: q.get("lodInflate") === "1" ? true : undefined,
    traverse: q.get("lodTraverse") === "standard" ? "standard" : "dynamic",
    knob: q.get("lodKnob") === "count" ? "count" : "scale",
    ratio: num(q.get("pixelRatio"), 0.25, 2),
    minSplats: num(q.get("lodMin"), 0, 1e9) ?? 1_000_000,
    res: q.get("lodRes") !== "off",
    windowMs: num(q.get("lodWindowMs"), 0, 5000),
    pick: q.get("lodPick") === "drawn" ? "drawn" : "full",
    stats: q.get("stats") === "1",
  };
}

/** Options for `new SparkRenderer(...)` (besides `renderer`). */
export function rendererLodOptions(c: LodConfig): Record<string, unknown> {
  if (c.mode === "off") return {};
  // Spark picks (raycasts) from a separate subset of at most 25,000 LoD splats (`lodRaycast`): measuring clicks then land on a
  // different surface than in the full model (R-166, up to 50 cm) or miss. 0 = pick from the splats that are drawn.
  const o: Record<string, unknown> = { lodRaycast: 0 };
  if (c.count !== undefined) o.lodSplatCount = c.count;
  if (c.scale !== undefined) o.lodSplatScale = c.scale;
  if (c.render !== undefined) o.lodRenderScale = c.render;
  if (c.inflate !== undefined) o.lodInflate = c.inflate;
  o.lodTraverseMode = c.traverse;
  return o;
}

/** Value of `SplatMesh({ lod })`. */
export const meshLod = (c: LodConfig): boolean | "quality" => (c.mode === "quality" ? "quality" : c.mode !== "off");

/**
 * Options for `new SplatMesh(...)` of a scan that uses LoD. `nonLod: true` makes Spark keep the full-detail splats beside the
 * tree (16 bytes per splat of memory, about 40 MB for 2.5 M): fullDetailPick.ts raycasts those on a measuring click.
 */
export const meshLodOptions = (c: LodConfig): { lod: boolean | "quality"; nonLod?: boolean } =>
  c.pick === "full" ? { lod: meshLod(c), nonLod: true } : { lod: meshLod(c) };
