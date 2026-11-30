package com.buildscan3d.app.guidance;

import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_EXIT_DISP_M;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_EXIT_TURN_DEG;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_EXIT_WINDOW_S;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_FAST_DISP_M;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_FAST_TURN_DEG;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_FAST_WINDOW_S;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_SLOW_DISP_M;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_SLOW_TURN_DEG;
import static com.buildscan3d.app.guidance.GuidanceConfig.SPIN_SLOW_WINDOW_S;

/**
 * "Walk, don't spin" (plan 4.4). Turning a lot while staying on one spot gives views without parallax.
 *
 * Enter when, within the last 3 s, the heading turned > 90 deg while the camera moved < 0.3 m (fast spin), or within
 * the last 10 s it turned > 75 deg while moving < 0.5 m (slow turning on one spot, what scan #2 did). Leave after
 * walking > 0.6 m from where the spin started, or when the turning stops (< 10 deg in 3 s); after leaving, only
 * samples from then on count, so the same turn does not switch the warning on again at once. No warning once the
 * perimeter loop is closed: the capture protocol's turns in the middle of the room are allowed then (D-113).
 */
final class SpinDetector {
  private static final int CAP = 128;                 // > 10 s of samples at 5 Hz
  private final float[] t = new float[CAP];
  private final float[] x = new float[CAP];
  private final float[] z = new float[CAP];
  private final float[] h = new float[CAP];
  private int head, count;
  private boolean spinning;
  private float anchorX, anchorZ;
  private int warnings;
  private float winTurnDeg, winDisp;
  private float lastExitT = -1e9f;

  void reset() {
    head = count = 0;
    spinning = false;
    warnings = 0;
    lastExitT = -1e9f;
  }

  boolean spinning() {
    return spinning;
  }

  /** How often the spin state was entered (for tests and the summary). */
  int warnings() {
    return warnings;
  }

  /** One pose sample: time (s), position on the floor, heading (rad). */
  boolean update(float now, float px, float pz, float heading, boolean loopClosed) {
    t[head] = now;
    x[head] = px;
    z[head] = pz;
    h[head] = heading;
    head = (head + 1) % CAP;
    if (count < CAP) count++;
    if (loopClosed) {
      spinning = false;
      return false;
    }
    if (!spinning) {
      window(now, Math.min(SPIN_FAST_WINDOW_S, now - lastExitT));
      boolean fast = winTurnDeg > SPIN_FAST_TURN_DEG && winDisp < SPIN_FAST_DISP_M;
      boolean slow = false;
      if (!fast) {
        window(now, Math.min(SPIN_SLOW_WINDOW_S, now - lastExitT));
        slow = winTurnDeg > SPIN_SLOW_TURN_DEG && winDisp < SPIN_SLOW_DISP_M;
      }
      if (fast || slow) {
        spinning = true;
        anchorX = px;
        anchorZ = pz;
        warnings++;
      }
    } else {
      window(now, SPIN_EXIT_WINDOW_S);
      float dx = px - anchorX, dz = pz - anchorZ;
      if ((float) Math.sqrt(dx * dx + dz * dz) > SPIN_EXIT_DISP_M || winTurnDeg < SPIN_EXIT_TURN_DEG) {
        spinning = false;
        lastExitT = now;
      }
    }
    return spinning;
  }

  /** Turn (deg, sum of heading changes) and displacement (max distance from the window's first sample). */
  private void window(float now, float w) {
    int n = 1;
    while (n < count) {
      int i = (head - 1 - n + 2 * CAP) % CAP;
      if (now - t[i] > w) break;
      n++;
    }
    int oldest = (head - n + 2 * CAP) % CAP;
    float turn = 0f, disp = 0f;
    for (int k = 1; k < n; k++) {
      int a = (oldest + k - 1) % CAP, b = (oldest + k) % CAP;
      turn += Math.abs(Angles.wrap(h[b] - h[a]));
    }
    for (int k = 1; k < n; k++) {
      int b = (oldest + k) % CAP;
      float dx = x[b] - x[oldest], dz = z[b] - z[oldest];
      disp = Math.max(disp, (float) Math.sqrt(dx * dx + dz * dz));
    }
    winTurnDeg = Angles.deg(turn);
    winDisp = disp;
  }
}
