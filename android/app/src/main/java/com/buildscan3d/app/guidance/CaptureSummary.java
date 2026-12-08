package com.buildscan3d.app.guidance;

import java.util.Collections;
import java.util.List;

/** Numbers for the end-of-recording summary card (immutable). */
public final class CaptureSummary {
  /** % of tracked planner ticks whose image quality was not BAD. */
  public final int goodPct;
  public final int coveragePct, ceilingPct, floorPct;
  public final boolean loopClosed, roomDone;
  /** Parts of the room not recorded well, named relative to where the recording started. */
  public final List<String> notRecorded;

  CaptureSummary(int goodPct, int coveragePct, int ceilingPct, int floorPct, boolean loopClosed, boolean roomDone,
      List<String> notRecorded) {
    this.goodPct = goodPct;
    this.coveragePct = coveragePct;
    this.ceilingPct = ceilingPct;
    this.floorPct = floorPct;
    this.loopClosed = loopClosed;
    this.roomDone = roomDone;
    this.notRecorded = Collections.unmodifiableList(notRecorded);
  }

  /** Name of a room part from its bearing relative to the start heading (rad). */
  static String partName(float rel) {
    float d = Angles.deg(Angles.wrap(rel));
    if (Math.abs(d) <= 45f) return "the wall ahead of where you started";
    if (Math.abs(d) >= 135f) return "the wall behind where you started";
    return d > 0 ? "the wall to the right of where you started" : "the wall to the left of where you started";
  }
}
