package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import java.util.List;
import org.junit.Test;

/** The whole planner on synthetic walks through the 4 x 5 m box room. */
public class CoveragePlannerTest {
  private static final float DT = 0.2f;
  private static final float[] UP = {0f, 1f, 0f};

  private static float[] forward(float heading) {
    return new float[] {(float) Math.sin(heading), 0f, -(float) Math.cos(heading)};
  }

  /** Walks the loop 0.5 m inside the walls at 0.3 m/s, facing the walking direction, for the given seconds. */
  private static GuidanceState walkLoop(CoveragePlanner p, SyntheticRoom.Feed feed, float seconds,
      GuidanceState[] at30) {
    GuidanceState st = null;
    int n = Math.round(seconds / DT);
    for (int i = 0; i <= n; i++) {
      float d = 0.3f * DT * i;
      float[] a = SyntheticRoom.loopPoint(1.45f, 1.95f, d);
      float[] b = SyntheticRoom.loopPoint(1.45f, 1.95f, d + 0.05f);
      float heading = Angles.bearing(b[0] - a[0], b[2] - a[2]);
      st = p.tick(i * DT, a, forward(heading), UP, true, CoveragePlanner.GOOD, feed);
      if (at30 != null && i == Math.round(30f / DT)) at30[0] = st;
    }
    return st;
  }

  @Test
  public void walkingTheLoopEndsInRoomDone() {
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom.box4x5().feed(feed, SyntheticRoom.perimeterLoop(), true, SyntheticRoom.ALL);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    GuidanceState[] at30 = new GuidanceState[1];
    GuidanceState st = walkLoop(p, feed, 75f, at30);
    assertNotNull(at30[0]);
    assertFalse("not done after 30 s (minimum recording time)", at30[0].roomDone);
    assertTrue("coverage " + st.coveragePct, st.coveragePct >= GuidanceConfig.DONE_COVERAGE);
    assertTrue(st.loopClosed);
    assertTrue("ceiling " + st.ceilingPct + " floor " + st.floorPct, st.ceilingPct >= 60 && st.floorPct >= 60);
    assertTrue(st.roomDone);
    assertFalse("walking is not spinning", st.spinning);
    assertEquals(GuidanceHint.Kind.ROOM_DONE, st.main.kind);
    CaptureSummary s = p.summary();
    assertEquals(100, s.goodPct);
    assertTrue(s.roomDone);
    assertTrue(s.loopClosed);
  }

  @Test
  public void spinningInTheMiddleShowsTheSpinHintAndLowCoverage() {
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom.box4x5().feed(feed, SyntheticRoom.one(0f, 0f, 0f), true, SyntheticRoom.ALL);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    GuidanceState st = null;
    for (int i = 0; i <= 100; i++) {                        // 36 deg/s on one spot for 20 s
      float heading = Angles.wrap(Angles.rad(7.2f * i));
      st = p.tick(i * DT, new float[] {0f, 0f, 0f}, forward(heading), UP, true, CoveragePlanner.GOOD, feed);
    }
    assertNotNull(st);
    assertTrue(st.spinning);
    assertEquals(GuidanceHint.Kind.SPIN, st.main.kind);
    assertTrue("coverage " + st.coveragePct, st.coveragePct <= 5);
    assertFalse(st.roomDone);
    CaptureSummary s = p.summary();
    assertFalse(s.notRecorded.isEmpty());
  }

  @Test
  public void badQualityAndLostTrackingComeFirst() {
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom.box4x5().feed(feed, SyntheticRoom.one(0f, 0f, 0f), true, SyntheticRoom.ALL);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    float[] cam = {-1f, 0f, 0.3f};
    GuidanceState st = null;
    for (int i = 0; i < 5; i++) st = p.tick(i * DT, cam, forward(0f), UP, true, CoveragePlanner.BAD, feed);
    assertEquals(GuidanceHint.Kind.FIX_QUALITY, st.main.kind);
    for (int i = 5; i < 10; i++) st = p.tick(i * DT, cam, forward(0f), UP, false, CoveragePlanner.BAD, feed);
    assertEquals(GuidanceHint.Kind.TRACKING_PAUSED, st.main.kind);
    assertFalse(st.main.hasArrow());
    assertEquals(0, p.summary().goodPct);
  }

  @Test
  public void walkHintWithArrowWhenThingsAreFine() {
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom.box4x5().feed(feed, SyntheticRoom.one(0f, 0f, 0f), true, SyntheticRoom.ALL);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    GuidanceState st = null;
    for (int i = 0; i < 10; i++) {
      st = p.tick(i * DT, new float[] {-0.5f, 0f, 0.3f}, forward(Angles.rad(90)), UP, true, CoveragePlanner.GOOD, feed);
    }
    assertEquals(GuidanceHint.Kind.WALK_TO_TARGET, st.main.kind);
    assertTrue(st.main.hasArrow());
    assertTrue(st.main.text, st.main.text.startsWith("Turn around"));
    assertNotNull(st.map);
    assertTrue(st.map.w > 10 && st.map.h > 10);
    assertTrue("target on the map", !Float.isNaN(st.map.targetX));
    assertEquals(GuidanceHint.Kind.NONE, st.tilt.kind);   // quiet in the first 15 s
    assertTrue(st.plannerMs >= 0f);
  }

  @Test
  public void miniMapPathIsBounded() {
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    GuidanceState st = null;
    for (int i = 0; i < 2000; i++) {
      float[] a = SyntheticRoom.loopPoint(1.45f, 1.95f, 0.15f * i);
      st = p.tick(i * DT, a, forward(0f), UP, true, CoveragePlanner.GOOD, feed);
    }
    assertTrue(st.map.path.length / 2 <= GuidanceConfig.PATH_MAX_POINTS);
    assertTrue(st.map.path.length >= 20);
  }

  @Test
  public void summaryNamesUnrecordedPartsRelativeToTheStart() {
    assertEquals("the wall ahead of where you started", CaptureSummary.partName(0f));
    assertEquals("the wall to the right of where you started", CaptureSummary.partName(Angles.rad(90)));
    assertEquals("the wall to the left of where you started", CaptureSummary.partName(Angles.rad(-90)));
    assertEquals("the wall behind where you started", CaptureSummary.partName(Angles.rad(180)));
    // only the left half walked: the right side is listed
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom room = SyntheticRoom.box4x5();
    room.feed(feed, SyntheticRoom.perimeterLoop(), true, (x, y, z) -> x < 0);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    for (int i = 0; i < 60; i++) {                          // standing near the left wall, facing -Z
      p.tick(i * DT, new float[] {-1f, 0f, 0f}, forward(0f), UP, true, CoveragePlanner.GOOD, feed);
    }
    List<String> parts = p.summary().notRecorded;
    assertTrue(parts.toString(), parts.contains("the wall to the right of where you started"));
  }
}
