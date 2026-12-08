package com.buildscan3d.app.guidance;

/**
 * Horizontal angles on the floor plane. ARCore world: +Y up. Bearing 0 = toward -Z, positive toward +X, so for a
 * camera looking along -Z a positive relative angle is to the RIGHT.
 */
final class Angles {
  private Angles() {}

  static final float PI = (float) Math.PI;
  static final float TWO_PI = (float) (2 * Math.PI);

  static float wrap(float a) {
    while (a > PI) a -= TWO_PI;
    while (a < -PI) a += TWO_PI;
    return a;
  }

  static float bearing(float dx, float dz) {
    return (float) Math.atan2(dx, -dz);
  }

  /** Pitch of a forward vector in degrees (+ = looking up). */
  static float pitchDeg(float[] fwd) {
    return (float) Math.toDegrees(Math.asin(Math.max(-1f, Math.min(1f, fwd[1]))));
  }

  /**
   * Where the person faces, as a bearing. Normally the forward vector projected on the floor; when the phone points
   * steeply up or down that projection is tiny and noisy, so the screen-up axis is used instead (pointing down, the
   * top of the screen points forward; pointing up, it points back toward the person).
   */
  static float heading(float[] fwd, float[] up) {
    float pitch = pitchDeg(fwd);
    if (Math.abs(pitch) <= GuidanceConfig.PITCH_DEGENERATE || up == null) {
      return bearing(fwd[0], fwd[2]);
    }
    return pitch > 0 ? bearing(-up[0], -up[2]) : bearing(up[0], up[2]);
  }

  static float deg(float rad) {
    return (float) Math.toDegrees(rad);
  }

  static float rad(float deg) {
    return (float) Math.toRadians(deg);
  }
}
