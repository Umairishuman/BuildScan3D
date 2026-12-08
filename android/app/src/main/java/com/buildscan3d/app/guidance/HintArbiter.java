package com.buildscan3d.app.guidance;

/**
 * Picks the main line and the tilt line shown on screen (plan 4.8 / 4.9): priority tracking lost > bad image >
 * spinning > room done > where to walk, each line rate-limited by its own Debouncer.
 */
final class HintArbiter {
  static final GuidanceHint TRACKING_PAUSED = new GuidanceHint(GuidanceHint.Kind.TRACKING_PAUSED,
      "Tracking lost: move slowly back to an area you already recorded", Float.NaN, -1);
  static final GuidanceHint FIX_QUALITY = new GuidanceHint(GuidanceHint.Kind.FIX_QUALITY,
      "Fix the image first (see above)", Float.NaN, -1);
  static final GuidanceHint SPIN = new GuidanceHint(GuidanceHint.Kind.SPIN,
      "Walk, don't spin: take a few steps along the wall", Float.NaN, -1);
  static final GuidanceHint ROOM_DONE = new GuidanceHint(GuidanceHint.Kind.ROOM_DONE,
      "Room done: you can stop, or fill the red parts", Float.NaN, -1);

  private final Debouncer<GuidanceHint> main = new Debouncer<>();
  private final Debouncer<GuidanceHint> tilt = new Debouncer<>();

  void reset() {
    main.reset();
    tilt.reset();
  }

  /** The candidate main hint for this tick, before rate limiting. */
  static GuidanceHint candidate(boolean tracking, boolean qualityBad, boolean spinning, boolean done,
      GuidanceHint walk) {
    if (!tracking) return TRACKING_PAUSED;
    if (qualityBad) return FIX_QUALITY;
    if (spinning) return SPIN;
    if (done) return ROOM_DONE;
    return walk == null ? GuidanceHint.NONE : walk;
  }

  GuidanceHint main(GuidanceHint cand, float now) {
    int enter = cand.kind == GuidanceHint.Kind.TRACKING_PAUSED || cand.kind == GuidanceHint.Kind.FIX_QUALITY
        ? GuidanceConfig.ENTER_TICKS_BAD : GuidanceConfig.ENTER_TICKS;
    return main.offer(cand, cand.key(), cand.rank(), enter, now);
  }

  GuidanceHint tilt(GuidanceHint cand, float now) {
    return tilt.offer(cand, cand.key(), cand.kind == GuidanceHint.Kind.NONE ? 0 : 1, GuidanceConfig.ENTER_TICKS, now);
  }
}
