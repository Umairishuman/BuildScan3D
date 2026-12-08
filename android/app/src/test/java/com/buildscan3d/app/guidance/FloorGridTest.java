package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class FloorGridTest {
  @Test
  public void voxelLandsInItsColumnAndLevel() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    g.accept(VoxelKey.pack(-20, -14, 3), 0b100, 2);       // x -1.95, y -1.35, z 0.35
    int c = g.cellIndex(-1.95f, 0.35f);
    assertTrue(c >= 0);
    int l = g.levelOf(-1.35f);
    assertEquals(0b100, g.mask(c, l));
    assertEquals(1, g.levelCount[l]);
    assertEquals(1, g.occupiedN);
    assertEquals(1, g.dirtyCount());
  }

  @Test
  public void fewHitsAndOutsideTheGridAreIgnored() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    g.accept(VoxelKey.pack(1, 1, 1), 1, 1);                 // only one depth hit: noise
    g.accept(VoxelKey.pack(500, 0, 0), 1, 5);               // 50 m away: outside the 25.6 m grid
    g.accept(VoxelKey.pack(0, 200, 0), 1, 5);               // 20 m up: outside the height levels
    assertEquals(0, g.occupiedN);
    assertEquals(0, g.dirtyCount());
  }

  @Test
  public void sameMaskTwiceIsNotAChange() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    g.accept(VoxelKey.pack(0, 0, 0), 1, 2);
    g.classifyDirty(-1.35f, Float.NaN);
    g.accept(VoxelKey.pack(0, 0, 0), 1, 3);
    assertEquals(0, g.dirtyCount());
    g.accept(VoxelKey.pack(0, 0, 0), 0b100, 4);
    assertEquals(1, g.dirtyCount());
  }

  @Test
  public void resyncGivesTheSameGridAsIncrementalUpdates() {
    SyntheticRoom room = SyntheticRoom.box4x5();
    FloorGrid a = new FloorGrid();
    a.reset(0f, 0f, 0f);
    room.feed(a, SyntheticRoom.one(0f, 0f, 0f), true, SyntheticRoom.ALL);
    room.feed(a, SyntheticRoom.perimeterLoop(), false, (x, y, z) -> x < 0);
    // the same final state handed over in one go (what CoverageMap does after an overflow)
    FloorGrid b = new FloorGrid();
    b.reset(0f, 0f, 0f);
    java.util.List<float[]> both = new java.util.ArrayList<>(SyntheticRoom.perimeterLoop());
    both.add(new float[] {0f, 0f, 0f});
    room.feed(b, SyntheticRoom.one(0f, 0f, 0f), true, (x, y, z) -> !room.isWall(x, y, z) || x >= 0);
    room.feed(b, both, false, (x, y, z) -> x < 0);
    a.classifyDirty(-1.35f, 1.25f);
    b.classifyDirty(-1.35f, 1.25f);
    assertEquals(a.occupiedN, b.occupiedN);
    for (int c = 0; c < a.n * a.n; c++) {
      assertEquals("kind of cell " + c, a.kind[c], b.kind[c]);
    }
  }

  @Test
  public void footprintMarksADisc() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    g.markFootprint(1f, 1f, 0.5f, true);
    assertTrue(g.ceilSeen[g.cellIndex(1f, 1f)] > 0);
    assertTrue(g.ceilSeen[g.cellIndex(1.35f, 1f)] > 0);
    assertEquals(0, g.ceilSeen[g.cellIndex(1.9f, 1f)]);
    assertEquals(0, g.floorSeen[g.cellIndex(1f, 1f)]);
  }

  @Test
  public void visitedCellsAreListedOnce() {
    FloorGrid g = new FloorGrid();
    g.reset(0f, 0f, 0f);
    g.visit(0.05f, 0.05f);
    g.visit(0.06f, 0.07f);
    g.visit(1f, 1f);
    assertEquals(2, g.visitedN);
    assertEquals(2, g.visited[g.cellIndex(0.05f, 0.05f)]);
  }
}
