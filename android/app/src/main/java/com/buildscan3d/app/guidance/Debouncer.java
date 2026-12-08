package com.buildscan3d.app.guidance;

/**
 * Rate limiting for on-screen messages (plan 4.9), so they do not flicker. Time is passed in (seconds).
 *
 * - The first message is shown at once.
 * - A different message must win enterTicks offers in a row before it can be shown.
 * - A shown message stays at least MIN_SHOW_S, unless the new one has a higher rank.
 * - A lower rank (a "better" state) must also have held for RECOVER_S.
 * - The same message (same key) updates its value in place without resetting anything.
 */
final class Debouncer<T> {
  private T shown;
  private int shownKey, shownRank;
  private float shownSince;
  private boolean hasCand;
  private int candKey, candTicks;
  private float candSince;

  void reset() {
    shown = null;
    hasCand = false;
  }

  T shown() {
    return shown;
  }

  T offer(T value, int key, int rank, int enterTicks, float now) {
    if (shown == null) {
      show(value, key, rank, now);
      return shown;
    }
    if (key == shownKey) {
      shown = value;
      shownRank = rank;
      hasCand = false;
      return shown;
    }
    if (hasCand && key == candKey) {
      candTicks++;
    } else {
      hasCand = true;
      candKey = key;
      candTicks = 1;
      candSince = now;
    }
    if (candTicks < enterTicks) return shown;
    boolean ok;
    if (rank > shownRank) {
      ok = true;
    } else if (rank == shownRank) {
      ok = now - shownSince >= GuidanceConfig.MIN_SHOW_S;
    } else {
      ok = now - shownSince >= GuidanceConfig.MIN_SHOW_S && now - candSince >= GuidanceConfig.RECOVER_S;
    }
    if (ok) show(value, key, rank, now);
    return shown;
  }

  private void show(T value, int key, int rank, float now) {
    shown = value;
    shownKey = key;
    shownRank = rank;
    shownSince = now;
    hasCand = false;
  }
}
