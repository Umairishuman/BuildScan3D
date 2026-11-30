package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import java.util.List;
import org.junit.Test;

/** Floor / ceiling height, wall columns and the coverage % (plan 4.1 - 4.3). */
public class RoomModelTest {
  private static final List<float[]> CENTRE = SyntheticRoom.one(0f, 0f, 0f);

  // ---- floor and ceiling ----

  @Test
  public void boxRoomFloorAndCeilingWithin10cm() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, true, SyntheticRoom.ALL);
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    assertFalse("one estimate is not enough", r.estimateHeights(g, 0f) && r.floorKnown);
    r.estimateHeights(g, 0f);
    assertTrue(r.floorKnown);
    assertTrue(r.ceilKnown);
    assertEquals(-1.35f, r.floorY, 0.1f);
    assertEquals(1.25f, r.ceilY, 0.1f);
  }

  @Test
  public void emptyGridKeepsTheFallbackFloor() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    r.estimateHeights(g, 0f);
    r.estimateHeights(g, 0f);
    assertFalse(r.floorKnown);
    assertEquals(-GuidanceConfig.FLOOR_FALLBACK_BELOW_START, r.floorY, 1e-6f);
    assertEquals(-GuidanceConfig.FLOOR_FALLBACK_BELOW_START + GuidanceConfig.CEIL_FALLBACK_ABOVE_FLOOR,
        r.ceilingOrFallback(), 1e-6f);
  }

  @Test
  public void wallsOnlyStillGiveAFloorNearTheWallBottom() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, false, SyntheticRoom.ALL);
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    r.estimateHeights(g, 0f);
    r.estimateHeights(g, 0f);
    assertEquals(-1.35f, r.floorY, 0.15f);
  }

  @Test
  public void aFewNoiseVoxelsBelowTheFloorDoNotMoveIt() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, true, SyntheticRoom.ALL);
    for (int i = 0; i < 5; i++) SyntheticRoom.voxel(g, i * 3, -21, 0, CENTRE);   // 5 columns, 70 cm under the floor
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    r.estimateHeights(g, 0f);
    r.estimateHeights(g, 0f);
    assertEquals(-1.35f, r.floorY, 0.1f);
  }

  // ---- wall columns ----

  @Test
  public void wallsTablesAndCupboards() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom room = SyntheticRoom.box4x5();
    room.feed(g, CENTRE, true, SyntheticRoom.ALL);
    // table: a 0.5 x 0.5 m top 0.8 m above the floor
    for (int x = 5; x <= 9; x++) for (int z = 5; z <= 9; z++) SyntheticRoom.voxel(g, x, -6, z, CENTRE);
    // cupboard: 0.5 x 0.3 m, 1.8 m tall
    for (int x = -10; x <= -6; x++) {
      for (int z = 15; z <= 17; z++) {
        for (int y = -13; y <= 4; y++) SyntheticRoom.voxel(g, x, y, z, CENTRE);
      }
    }
    RoomModel r = SyntheticRoom.prepare(g, 0f, 0f);
    assertTrue(FloorGrid.isWall(g.kind[g.cellIndex(-1.95f, 0.05f)]));
    assertTrue(FloorGrid.isWall(g.kind[g.cellIndex(0.05f, -2.45f)]));
    assertEquals(FloorGrid.FLOOR, g.kind[g.cellIndex(0.05f, 0.05f)]);
    assertFalse("table top is not a wall", FloorGrid.isWall(g.kind[g.cellIndex(0.75f, 0.75f)]));
    assertTrue("a tall cupboard counts as wall", FloorGrid.isWall(g.kind[g.cellIndex(-0.75f, 1.65f)]));
    assertTrue(r.hasBox);
    assertEquals(0f, r.centreX, 0.15f);
    assertEquals(0f, r.centreZ, 0.15f);
  }

  // ---- coverage % ----

  private static int coverage(SyntheticRoom.Filter loopPart, SyntheticRoom.Filter centrePart) {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom room = SyntheticRoom.box4x5();
    room.feed(g, CENTRE, true, (x, y, z) -> !room.isWall(x, y, z));         // floor and ceiling
    room.feed(g, SyntheticRoom.perimeterLoop(), false, loopPart);
    room.feed(g, CENTRE, false, centrePart);
    return SyntheticRoom.prepare(g, 0f, 0f).coveragePct;
  }

  @Test
  public void perimeterLoopCoversMostOfTheRoom() {
    int pct = coverage(SyntheticRoom.ALL, (x, y, z) -> false);
    assertTrue("loop at 0.5 m from the walls: " + pct + " %", pct >= 70);
  }

  @Test
  public void spinningInTheMiddleCoversAlmostNothing() {
    // all walls seen from one spot: every voxel has one direction (COMPLETION_PLAN 1.15 a)
    int pct = coverage((x, y, z) -> false, SyntheticRoom.ALL);
    assertTrue("spin on one spot: " + pct + " %", pct <= 5);
  }

  @Test
  public void halfTheRoomWalkedGivesAboutHalf() {
    int pct = coverage((x, y, z) -> x < 0, (x, y, z) -> x >= 0);
    assertTrue("half walked: " + pct + " %", pct >= 25 && pct <= 60);
  }

  @Test
  public void unseenPartsCountAsUncovered() {
    int pct = coverage((x, y, z) -> x < 0, (x, y, z) -> false);
    assertTrue("only the walked half was ever seen: " + pct + " %", pct < 60);
  }

  @Test
  public void coveragePercentFormula() {
    int[] wall = new int[16], cov = new int[16];
    assertEquals(0, RoomModel.coveragePercent(wall, cov));
    for (int s = 0; s < 16; s++) {
      wall[s] = 10;
      cov[s] = 10;
    }
    assertEquals(100, RoomModel.coveragePercent(wall, cov));
    for (int s = 8; s < 16; s++) wall[s] = cov[s] = 0;   // half the sectors never seen
    assertEquals(50, RoomModel.coveragePercent(wall, cov));
  }

  // ---- surfaces, loop, done ----

  @Test
  public void ceilingAndFloorPercentFromVoxels() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, true, SyntheticRoom.ALL);
    RoomModel r = SyntheticRoom.prepare(g, 0f, 0f);
    assertTrue("ceiling " + r.ceilingPct, r.ceilingPct >= 95);
    assertTrue("floor " + r.floorPct, r.floorPct >= 95);
  }

  @Test
  public void loopSectorsFromThePathWalked() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    SyntheticRoom.box4x5().feed(g, CENTRE, true, SyntheticRoom.ALL);
    RoomModel r = SyntheticRoom.prepare(g, 0f, 0f);
    for (int i = 0; i < 30; i++) {                         // half a loop
      float[] p = SyntheticRoom.loopPoint(1.45f, 1.95f, i * 0.23f);
      g.visit(p[0], p[2]);
    }
    r.updateSurfaces(g);
    assertTrue(r.loopSectors > 3 && r.loopSectors < GuidanceConfig.DONE_LOOP_SECTORS);
    for (int i = 0; i < 70; i++) {                         // the whole loop
      float[] p = SyntheticRoom.loopPoint(1.45f, 1.95f, i * 0.2f);
      g.visit(p[0], p[2]);
    }
    r.updateSurfaces(g);
    assertEquals(16, r.loopSectors);
    assertTrue(r.loopClosed());
  }

  @Test
  public void roomDoneNeedsEveryCriterionAndStaysOn() {
    assertTrue(RoomModel.isDone(80, 16, 90, 90, 120f, 0.9f));
    assertFalse("coverage", RoomModel.isDone(GuidanceConfig.DONE_COVERAGE - 1, 16, 90, 90, 120f, 0.9f));
    assertFalse("loop not closed", RoomModel.isDone(80, 8, 90, 90, 120f, 0.9f));
    assertFalse("ceiling", RoomModel.isDone(80, 16, 10, 90, 120f, 0.9f));
    assertFalse("floor", RoomModel.isDone(80, 16, 90, 10, 120f, 0.9f));
    assertFalse("too short", RoomModel.isDone(80, 16, 90, 90, 30f, 0.9f));
    assertFalse("bad image", RoomModel.isDone(80, 16, 90, 90, 120f, 0.5f));
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    r.coveragePct = 80;
    r.loopSectors = 16;
    r.ceilingPct = r.floorPct = 90;
    assertTrue(r.checkDone(120f, 0.9f));
    r.coveragePct = 10;
    assertTrue("sticky", r.checkDone(121f, 0.9f));
  }
}
