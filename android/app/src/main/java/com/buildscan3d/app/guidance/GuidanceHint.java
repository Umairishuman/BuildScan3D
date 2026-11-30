package com.buildscan3d.app.guidance;

/** One line of guidance for the capture screen, optionally with an arrow (immutable). */
public final class GuidanceHint {
  public enum Kind {
    NONE, TRACKING_PAUSED, FIX_QUALITY, SPIN, WALK_TO_TARGET, FOLLOW_WALL, TURN_TO_UNSEEN, START,
    TILT_UP, TILT_DOWN, HOLD_LEVEL, ROOM_DONE
  }

  public static final GuidanceHint NONE = new GuidanceHint(Kind.NONE, "", Float.NaN, -1);

  public final Kind kind;
  public final String text;
  /** Arrow direction in degrees relative to where the phone faces: 0 = straight ahead, + = right; NaN = no arrow. */
  public final float arrowDeg;
  /** Which target the hint is about (sector), -1 = none; a new target is a new message for the rate limiting. */
  public final int targetId;

  public GuidanceHint(Kind kind, String text, float arrowDeg, int targetId) {
    this.kind = kind;
    this.text = text;
    this.arrowDeg = arrowDeg;
    this.targetId = targetId;
  }

  public boolean hasArrow() {
    return !Float.isNaN(arrowDeg);
  }

  /** Importance for the rate limiting: a higher rank may replace a lower one without waiting. */
  int rank() {
    switch (kind) {
      case TRACKING_PAUSED: return 5;
      case FIX_QUALITY: return 4;
      case SPIN: return 3;
      case ROOM_DONE: return 2;
      case NONE: return 0;
      default: return 1;
    }
  }

  /** Identity of the message: same kind and target = the same message (its text may change in place). */
  int key() {
    return kind.ordinal() * 1000 + targetId + 1;
  }

  @Override
  public String toString() {
    return kind + (hasArrow() ? String.format(java.util.Locale.US, " (%.0f deg)", arrowDeg) : "") + ": " + text;
  }
}
