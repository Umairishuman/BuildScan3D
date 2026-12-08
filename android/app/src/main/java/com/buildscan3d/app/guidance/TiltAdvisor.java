package com.buildscan3d.app.guidance;

/**
 * How to tilt the phone (plan 4.6), from how much of the ceiling / floor near the person has been seen and the
 * camera pitch. A second line under the walk hint, held back for the first 15 s of a recording.
 */
final class TiltAdvisor {
  private float steepSince = Float.NaN;

  void reset() {
    steepSince = Float.NaN;
  }

  /**
   * @param sinceStartS seconds since the recording started
   * @param pitchDeg camera pitch, + = looking up
   * @param ceilNear fraction of the nearby ceiling seen (-1 = nothing to judge)
   * @param floorNear fraction of the nearby floor seen (-1 = nothing to judge)
   */
  GuidanceHint.Kind advise(float now, float sinceStartS, float pitchDeg, float ceilNear, float floorNear) {
    if (Math.abs(pitchDeg) > GuidanceConfig.HOLD_PITCH) {
      if (Float.isNaN(steepSince)) steepSince = now;
    } else {
      steepSince = Float.NaN;
    }
    if (sinceStartS < GuidanceConfig.TILT_DELAY_S) return GuidanceHint.Kind.NONE;
    if (!Float.isNaN(steepSince) && now - steepSince > GuidanceConfig.HOLD_S) {
      float seen = pitchDeg > 0 ? ceilNear : floorNear;
      if (seen >= GuidanceConfig.HOLD_SEEN_FRAC) return GuidanceHint.Kind.HOLD_LEVEL;
    }
    if (ceilNear >= 0 && ceilNear < GuidanceConfig.TILT_SEEN_FRAC && pitchDeg < GuidanceConfig.TILT_LEVEL_PITCH) {
      return GuidanceHint.Kind.TILT_UP;
    }
    if (floorNear >= 0 && floorNear < GuidanceConfig.TILT_SEEN_FRAC && pitchDeg > -GuidanceConfig.TILT_LEVEL_PITCH) {
      return GuidanceHint.Kind.TILT_DOWN;
    }
    return GuidanceHint.Kind.NONE;
  }

  static GuidanceHint hint(GuidanceHint.Kind k, float pitchDeg) {
    switch (k) {
      case TILT_UP:
        return new GuidanceHint(k, "Tilt up: the ceiling here is not covered", Float.NaN, -1);
      case TILT_DOWN:
        return new GuidanceHint(k, "Tilt down: the floor here is not covered", Float.NaN, -1);
      case HOLD_LEVEL:
        return new GuidanceHint(k, pitchDeg > 0 ? "Hold level: this part of the ceiling is done"
            : "Hold level: this part of the floor is done", Float.NaN, -1);
      default:
        return GuidanceHint.NONE;
    }
  }
}
