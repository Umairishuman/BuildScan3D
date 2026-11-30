package com.buildscan3d.app.guidance;

/**
 * Snapshot for the top-down mini-map (immutable, no references into the planner). Cells are a w x h crop of the
 * floor grid, row-major, cell (i, j) centred at (originX + (i + 0.5) * cell, originZ + (j + 0.5) * cell); +X right,
 * +Z down in the crop. Kinds: 0 unknown, 1 floor, 2 other object, 3 wall (< 3 directions), 4 wall covered.
 */
public final class MiniMap {
  public static final byte UNKNOWN = FloorGrid.UNKNOWN, FLOOR = FloorGrid.FLOOR, OBJECT = FloorGrid.OBJECT,
      WALL = FloorGrid.WALL, WALL_COVERED = FloorGrid.WALL_COVERED;

  public final int w, h;
  public final float originX, originZ, cell;
  public final byte[] kinds;
  /** Path walked, x, z pairs (at most GuidanceConfig.PATH_MAX_POINTS points). */
  public final float[] path;
  public final float camX, camZ, camHeadingRad;
  /** Next target, NaN = none. */
  public final float targetX, targetZ;
  /** Heading at the start of the recording: a room-fixed map draws this direction as "up". */
  public final float startHeadingRad;

  MiniMap(int w, int h, float originX, float originZ, float cell, byte[] kinds, float[] path, float camX,
      float camZ, float camHeadingRad, float targetX, float targetZ, float startHeadingRad) {
    this.w = w;
    this.h = h;
    this.originX = originX;
    this.originZ = originZ;
    this.cell = cell;
    this.kinds = kinds;
    this.path = path;
    this.camX = camX;
    this.camZ = camZ;
    this.camHeadingRad = camHeadingRad;
    this.targetX = targetX;
    this.targetZ = targetZ;
    this.startHeadingRad = startHeadingRad;
  }

  public byte kind(int i, int j) {
    return kinds[j * w + i];
  }
}
