package com.buildscan3d.app.guidance;

/** Everything the capture screen shows for one planner tick (immutable; built on the planner thread). */
public final class GuidanceState {
  /** Walk / spin / done line (with the arrow). */
  public final GuidanceHint main;
  /** Tilt line under it, GuidanceHint.NONE when there is nothing to say. */
  public final GuidanceHint tilt;
  /** % of the room's wall seen from >= 3 directions (unseen parts count as uncovered). */
  public final int coveragePct;
  public final int ceilingPct, floorPct;
  public final boolean roomDone, spinning, loopClosed;
  public final MiniMap map;
  /** Wall-clock time of this tick in ms (to measure on the phone, plan section 5). */
  public final float plannerMs;

  GuidanceState(GuidanceHint main, GuidanceHint tilt, int coveragePct, int ceilingPct, int floorPct,
      boolean roomDone, boolean spinning, boolean loopClosed, MiniMap map, float plannerMs) {
    this.main = main;
    this.tilt = tilt;
    this.coveragePct = coveragePct;
    this.ceilingPct = ceilingPct;
    this.floorPct = floorPct;
    this.roomDone = roomDone;
    this.spinning = spinning;
    this.loopClosed = loopClosed;
    this.map = map;
    this.plannerMs = plannerMs;
  }
}
