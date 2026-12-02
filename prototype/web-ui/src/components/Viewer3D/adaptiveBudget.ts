/**
 * Adaptive splat budget (FR9 / NFR5): keeps the viewer near 30+ FPS on whatever device opens it by changing how much
 * detail level of detail may draw. The controller steers one positive "level" (higher = more detail, `count` below) and
 * the viewer maps it to a Spark setting that is read on every frame: the splat count (`SparkRenderer.lodSplatCount`) or
 * 1 / level as the smallest splat size in pixels (`lodRenderScale`, the better knob in R-166).
 *
 * Why only moving frames count: with the camera at rest nothing is re-sorted and every frame takes one display refresh,
 * whatever the budget (measured R-166), so idle frame times say nothing about the load. The cost shows while the camera moves.
 *
 * Rule (pure, no browser needed, tested in tests/adaptiveBudget.test.mjs):
 *   - collect the frame intervals of moving frames; every `window` of them look at the median;
 *   - median above `slowMs`: scale the budget by targetMs / median (between `minCut` and `maxCut`, so a very slow frame cuts
 *     hard and a slightly slow one softly; never below `min`) and remember that level as too high;
 *   - median at or below `fastMs` for `streak` windows in a row: raise it by `grow` (never above `max`, and never back
 *     above `ceilingFraction` of a level that was too slow, so it does not swing up and down).
 * First version (cut by a fixed 0.7 every 30 frames) reacted too slowly: R-166.
 */
export interface BudgetOptions {
  min: number;
  max: number;
  /** Median moving-frame interval (ms) above which the budget is cut. */
  slowMs: number;
  /** Median at or below which the budget may grow. */
  fastMs: number;
  /** The frame interval a cut aims at. */
  targetMs: number;
  /** Moving frames per decision. */
  window: number;
  /**
   * A decision also closes once the moving frames add up to this many ms (and there are at least `minSamples`), so very slow
   * frames are not waited for: 12 frames at 150 ms would be 1.8 s per decision. 0 = count frames only (the first version).
   */
  windowMs: number;
  minSamples: number;
  /** Windows in a row at or below `fastMs` before growing. */
  streak: number;
  /** Smallest and largest factor of one cut (0.5 = halve). */
  minCut: number;
  maxCut: number;
  grow: number;
  ceilingFraction: number;
}

export const DEFAULT_BUDGET: BudgetOptions = {
  min: 150_000,
  max: 5_000_000,
  slowMs: 26,
  fastMs: 18.5,
  targetMs: 20,
  window: 12,
  windowMs: 600,
  minSamples: 3,
  streak: 3,
  minCut: 0.5,
  maxCut: 0.9,
  grow: 1.2,
  ceilingFraction: 0.85,
};

export class BudgetController {
  count: number;
  private readonly o: BudgetOptions;
  private samples: number[] = [];
  private sampleMs = 0;
  private good = 0;
  /** Lowest level at which the frames were too slow (Infinity: none seen). */
  private tooSlowAt = Infinity;

  constructor(start: number, opts: Partial<BudgetOptions> = {}) {
    this.o = { ...DEFAULT_BUDGET, ...opts };
    this.count = Math.min(this.o.max, Math.max(this.o.min, start));
  }

  get atMin(): boolean {
    return this.count <= this.o.min * 1.0001;
  }

  get atMax(): boolean {
    return this.count >= this.o.max * 0.9999;
  }

  /** One frame. `dtMs` = time since the previous frame, `moving` = the camera moved. Returns the new budget if it changed, else null. */
  frame(dtMs: number, moving: boolean): number | null {
    if (!moving || !(dtMs > 0) || dtMs > 250) return null;   // rest, or a hidden tab / stall: not a measure of the load
    this.samples.push(dtMs);
    this.sampleMs += dtMs;
    const n = this.samples.length;
    const timeUp = this.o.windowMs > 0 && n >= this.o.minSamples && this.sampleMs >= this.o.windowMs;
    if (n < this.o.window && !timeUp) return null;
    const s = this.samples.sort((a, b) => a - b);
    const median = s[Math.floor(s.length / 2)];
    this.samples = [];
    this.sampleMs = 0;
    const before = this.count;
    if (median > this.o.slowMs) {
      this.tooSlowAt = Math.min(this.tooSlowAt, this.count);
      const factor = Math.min(this.o.maxCut, Math.max(this.o.minCut, this.o.targetMs / median));
      this.count = Math.max(this.o.min, this.count * factor);
      this.good = 0;
    } else if (median <= this.o.fastMs) {
      if (++this.good >= this.o.streak) {
        this.good = 0;
        const cap = Math.min(this.o.max, this.tooSlowAt * this.o.ceilingFraction);
        this.count = Math.max(this.count, Math.min(cap, this.count * this.o.grow));
      }
    } else {
      this.good = 0;
    }
    return this.count !== before ? this.count : null;
  }
}
