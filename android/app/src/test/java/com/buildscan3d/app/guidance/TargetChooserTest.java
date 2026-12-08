package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertTrue;

import java.util.List;
import org.junit.Test;

/** Where to walk next and the arrow (plan 4.5). */
public class TargetChooserTest {
  private static final List<float[]> CENTRE = SyntheticRoom.one(0f, 0f, 0f);

  // ---- arrow angles and texts ----

  @Test
  public void headingFromForwardVector() {
    assertEquals(0f, Angles.heading(new float[] {0, 0, -1}, new float[] {0, 1, 0}), 1e-5f);
    assertEquals(90f, Angles.deg(Angles.heading(new float[] {1, 0, 0}, new float[] {0, 1, 0})), 1e-3f);
    assertEquals(-90f, Angles.deg(Angles.heading(new float[] {-1, 0, 0}, new float[] {0, 1, 0})), 1e-3f);
  }

  @Test
  public void headingWhenThePhonePointsSteeplyUpOrDown() {
    double a = Math.toRadians(80);
    float s = (float) Math.sin(a), c = (float) Math.cos(a);
    // pitched up 80 deg while facing -Z: forward mostly up, screen-up tilted back toward the person
    float up = Angles.heading(new float[] {0, s, -c}, new float[] {0, c, s});
    assertEquals(0f, Angles.wrap(up), 1e-3f);
    // pitched down 80 deg while facing -Z
    float down = Angles.heading(new float[] {0, -s, -c}, new float[] {0, c, -s});
    assertEquals(0f, Angles.wrap(down), 1e-3f);
    // pitched down 80 deg while facing +X
    float right = Angles.heading(new float[] {c, -s, 0}, new float[] {s, c, 0});
    assertEquals(90f, Angles.deg(right), 1e-2f);
  }

  @Test
  public void sideWords() {
    assertEquals("ahead", TargetChooser.side(Angles.rad(10)));
    assertEquals("on your left", TargetChooser.side(Angles.rad(-90)));
    assertEquals("on your right", TargetChooser.side(Angles.rad(90)));
    assertEquals("behind you", TargetChooser.side(Angles.rad(170)));
    assertEquals("behind you", TargetChooser.side(Angles.rad(-150)));
    assertTrue(TargetChooser.walkText(Angles.rad(170), 2f).startsWith("Turn around"));
    assertEquals("Walk to the wall on your left · 2 m", TargetChooser.walkText(Angles.rad(-80), 2.1f));
    assertTrue(TargetChooser.unseenText(Angles.rad(-60)).startsWith("Look left"));
  }

  @Test
  public void distancesRoundedToHalfMetres() {
    assertEquals("2 m", TargetChooser.distance(2.1f));
    assertEquals("2.5 m", TargetChooser.distance(2.3f));
    assertEquals("0.5 m", TargetChooser.distance(0.1f));
    assertEquals("4 m", TargetChooser.distance(3.9f));
  }

  // ---- scoring, loop direction, stickiness ----

  @Test
  public void scoreAndBehind() {
    assertEquals(2f, TargetChooser.score(2f, false, false), 1e-6f);
    assertEquals(2f + GuidanceConfig.BEHIND_PENALTY, TargetChooser.score(2f, true, false), 1e-6f);
    assertEquals(2f - GuidanceConfig.STICKY_BONUS, TargetChooser.score(2f, false, true), 1e-6f);
    float cam = Angles.rad(40);
    assertTrue(TargetChooser.behind(Angles.rad(-20), cam, 1));
    assertFalse(TargetChooser.behind(Angles.rad(100), cam, 1));
    assertFalse(TargetChooser.behind(Angles.rad(-20), cam, -1));
    assertTrue(TargetChooser.behind(Angles.rad(100), cam, -1));
    assertFalse("unknown direction", TargetChooser.behind(Angles.rad(-20), cam, 0));
    assertFalse("same sector is not behind", TargetChooser.behind(Angles.rad(35), cam, 1));
  }

  @Test
  public void loopDirectionLearnedFromWalking() {
    TargetChooser t = new TargetChooser();
    t.reset();
    for (int i = 0; i <= 20; i++) {                         // 3 m along the loop, toward increasing bearing
      float[] p = SyntheticRoom.loopPoint(1.45f, 1.95f, 0.15f * i);
      t.updateLoopDirection(p[0], p[2], 0f, 0f);
    }
    assertEquals(1, t.loopDir);
    TargetChooser back = new TargetChooser();
    back.reset();
    for (int i = 0; i <= 20; i++) {
      float[] p = SyntheticRoom.loopPoint(1.45f, 1.95f, -0.15f * i);
      back.updateLoopDirection(p[0], p[2], 0f, 0f);
    }
    assertEquals(-1, back.loopDir);
  }

  @Test
  public void switchOnlyWhenClearlyBetterForTwoSeconds() {
    TargetChooser t = new TargetChooser();
    t.reset();
    t.targetSector = 2;
    for (int i = 0; i <= 25; i++) {                         // 10 % better: never
      assertFalse(t.shouldSwitch(5, 1.8f, 2f, i * 0.2f));
    }
    assertFalse(t.shouldSwitch(6, 1.0f, 2f, 10f));         // 50 % better: not at once
    assertFalse(t.shouldSwitch(6, 1.0f, 2f, 11.8f));
    assertTrue(t.shouldSwitch(6, 1.0f, 2f, 12.0f));        // ... after 2 s
    t.targetSector = -1;
    assertTrue("no current target", t.shouldSwitch(7, 3f, Float.NaN, 13f));
  }

  // ---- choosing in a room ----

  private static FloorGrid uncoveredRoom() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, true, SyntheticRoom.ALL);
    return g;
  }

  @Test
  public void nearestUncoveredWallAndTurnAround() {
    FloorGrid g = uncoveredRoom();
    RoomModel r = SyntheticRoom.prepare(g, -0.5f, 0.3f);
    TargetChooser t = new TargetChooser();
    t.reset();
    // standing 1.4 m from the left wall, facing +X (away from it)
    GuidanceHint h = t.choose(r, g, -0.5f, 0.3f, Angles.rad(90), 0f);
    assertEquals(GuidanceHint.Kind.WALK_TO_TARGET, h.kind);
    assertEquals(r.sectorOf(-1.9f, 0.3f), t.targetSector);
    assertTrue(h.text, h.text.startsWith("Turn around"));
    assertTrue(Math.abs(h.arrowDeg) > GuidanceConfig.TURN_AROUND_DEG);
    assertTrue("walk point in front of the wall", t.targetX > -1.9f && t.targetX < -0.5f);
  }

  @Test
  public void closeAndFacingTheWallMeansKeepWalkingAlongIt() {
    FloorGrid g = uncoveredRoom();
    RoomModel r = SyntheticRoom.prepare(g, -1.2f, 0f);
    TargetChooser t = new TargetChooser();
    t.reset();
    GuidanceHint h = t.choose(r, g, -1.2f, 0f, Angles.rad(-90), 0f);   // facing the left wall
    assertEquals(GuidanceHint.Kind.FOLLOW_WALL, h.kind);
    assertTrue("arrow sideways along the wall: " + h.arrowDeg, Math.abs(Math.abs(h.arrowDeg) - 90f) < 30f);
  }

  @Test
  public void coveredTargetMovesOnToTheNextWall() {
    FloorGrid g = uncoveredRoom();
    RoomModel r = SyntheticRoom.prepare(g, -0.5f, 0.3f);
    TargetChooser t = new TargetChooser();
    t.reset();
    t.choose(r, g, -0.5f, 0.3f, Angles.rad(90), 0f);
    int first = t.targetSector;
    // the left wall gets walked along and becomes covered
    SyntheticRoom room = SyntheticRoom.box4x5();
    room.feed(g, SyntheticRoom.perimeterLoop(), false, (x, y, z) -> x == room.x0);
    g.classifyDirty(r.floorY, r.ceilingOrFallback());
    r.sweep(g, -0.5f, 0.3f);
    t.choose(r, g, -0.5f, 0.3f, Angles.rad(90), 0.2f);
    assertNotEquals(first, t.targetSector);
  }

  @Test
  public void notSeenSectorsBecomeTargetsOnceTheRoomIsPartlyKnown() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom room = SyntheticRoom.box4x5();
    // only the left half of the room has been seen, and it is covered
    room.feed(g, SyntheticRoom.perimeterLoop(), true, (x, y, z) -> x < 0);
    RoomModel r = SyntheticRoom.prepare(g, -1f, 0f);
    TargetChooser t = new TargetChooser();
    t.reset();
    GuidanceHint h = t.choose(r, g, -1f, 0f, Angles.rad(-90), 0f);
    assertTrue(h.kind == GuidanceHint.Kind.TURN_TO_UNSEEN || h.kind == GuidanceHint.Kind.WALK_TO_TARGET);
    assertTrue("toward the unseen right half: " + t.targetX, t.targetX > -1f);
  }

  @Test
  public void emptyRoomSaysStartAlongAWall() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    RoomModel r = SyntheticRoom.prepare(g, 0f, 0f);
    GuidanceHint h = new TargetChooser().choose(r, g, 0f, 0f, 0f, 0f);
    assertEquals(GuidanceHint.Kind.START, h.kind);
    assertFalse(h.hasArrow());
  }
}
