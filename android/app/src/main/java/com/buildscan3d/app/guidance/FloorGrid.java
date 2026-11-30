package com.buildscan3d.app.guidance;

import static com.buildscan3d.app.guidance.GuidanceConfig.CEIL_TOL;
import static com.buildscan3d.app.guidance.GuidanceConfig.FLOOR_TOL;
import static com.buildscan3d.app.guidance.GuidanceConfig.LEVELS;
import static com.buildscan3d.app.guidance.GuidanceConfig.LEVEL_H;
import static com.buildscan3d.app.guidance.GuidanceConfig.MIN_DIRS;
import static com.buildscan3d.app.guidance.GuidanceConfig.MIN_HITS;
import static com.buildscan3d.app.guidance.GuidanceConfig.WALL_BAND_HI;
import static com.buildscan3d.app.guidance.GuidanceConfig.WALL_BAND_LO;
import static com.buildscan3d.app.guidance.GuidanceConfig.WALL_MIN_LEVELS;

import java.util.Arrays;

/**
 * Top-down grid on the floor plane (X / Z), 20 cm cells, 128 x 128, centred on the camera at the start of the
 * recording. Each occupied column keeps the OR of the voxel direction masks per 10 cm height level; columns are
 * classified as floor, wall (vertical surface), wall seen from enough directions, or other.
 *
 * Not thread-safe: used only from the planner (one executor thread).
 */
final class FloorGrid implements VoxelSink {
  static final byte UNKNOWN = 0, FLOOR = 1, OBJECT = 2, WALL = 3, WALL_COVERED = 4;
  private static final byte SEEN_MAX = 100;

  final int n = GuidanceConfig.GRID;
  final float cell = GuidanceConfig.CELL;
  float originX, originZ, levelBase;

  private final short[][] levels;
  final int[] levelCount = new int[LEVELS];
  final int[] occupied;
  int occupiedN;
  private final boolean[] dirty;
  private final int[] dirtyList;
  private int dirtyN;
  final byte[] kind;
  final byte[] azMask;
  final byte[] visited;
  final byte[] ceilSeen;
  final byte[] floorSeen;
  final int[] visitedList;
  int visitedN;

  FloorGrid() {
    int c = n * n;
    levels = new short[c][];
    occupied = new int[c];
    dirty = new boolean[c];
    dirtyList = new int[c];
    kind = new byte[c];
    azMask = new byte[c];
    visited = new byte[c];
    ceilSeen = new byte[c];
    floorSeen = new byte[c];
    visitedList = new int[c];
    reset(0f, 0f, 0f);
  }

  /** Empties the grid and centres it on (x0, z0); height level 0 starts LEVELS_BELOW_START below y0. */
  void reset(float x0, float y0, float z0) {
    originX = x0 - n * cell / 2f;
    originZ = z0 - n * cell / 2f;
    levelBase = y0 - GuidanceConfig.LEVELS_BELOW_START;
    for (int i = 0; i < occupiedN; i++) levels[occupied[i]] = null;
    occupiedN = 0;
    dirtyN = 0;
    visitedN = 0;
    Arrays.fill(levelCount, 0);
    Arrays.fill(dirty, false);
    Arrays.fill(kind, UNKNOWN);
    Arrays.fill(azMask, (byte) 0);
    Arrays.fill(visited, (byte) 0);
    Arrays.fill(ceilSeen, (byte) 0);
    Arrays.fill(floorSeen, (byte) 0);
  }

  /** Cell index of a world position, -1 outside the grid. */
  int cellIndex(float x, float z) {
    int ix = (int) Math.floor((x - originX) / cell);
    int iz = (int) Math.floor((z - originZ) / cell);
    if (ix < 0 || iz < 0 || ix >= n || iz >= n) return -1;
    return iz * n + ix;
  }

  float cellX(int c) {
    return originX + (c % n + 0.5f) * cell;
  }

  float cellZ(int c) {
    return originZ + (c / n + 0.5f) * cell;
  }

  int levelOf(float y) {
    return (int) Math.floor((y - levelBase) / LEVEL_H);
  }

  float levelY(int l) {
    return levelBase + (l + 0.5f) * LEVEL_H;
  }

  static boolean isWall(byte k) {
    return k == WALL || k == WALL_COVERED;
  }

  /** Direction mask stored for a column and level (0 = empty), for tests. */
  int mask(int c, int l) {
    short[] col = levels[c];
    return col == null || l < 0 || l >= LEVELS ? 0 : col[l] & 0xFFFF;
  }

  @Override
  public void accept(long key, int mask, int hits) {
    if (hits < MIN_HITS || (mask & 0xFFFF) == 0) return;
    int c = cellIndex(VoxelKey.centre(VoxelKey.x(key)), VoxelKey.centre(VoxelKey.z(key)));
    if (c < 0) return;
    int l = levelOf(VoxelKey.centre(VoxelKey.y(key)));
    if (l < 0 || l >= LEVELS) return;
    short[] col = levels[c];
    if (col == null) {
      col = new short[LEVELS];
      levels[c] = col;
      occupied[occupiedN++] = c;
    }
    int old = col[l] & 0xFFFF;
    int now = old | (mask & 0xFFFF);
    if (now == old) return;
    if (old == 0) levelCount[l]++;
    col[l] = (short) now;
    markDirty(c);
  }

  private void markDirty(int c) {
    if (!dirty[c]) {
      dirty[c] = true;
      dirtyList[dirtyN++] = c;
    }
  }

  void markAllDirty() {
    for (int i = 0; i < occupiedN; i++) markDirty(occupied[i]);
  }

  int dirtyCount() {
    return dirtyN;
  }

  /** Re-classifies the columns that changed, against the current floor and ceiling heights (ceilY may be NaN). */
  int classifyDirty(float floorY, float ceilY) {
    int lo = levelOf(floorY + WALL_BAND_LO), hi = levelOf(floorY + WALL_BAND_HI);
    int flo = levelOf(floorY - FLOOR_TOL), fhi = levelOf(floorY + FLOOR_TOL);
    int clo = 1, chi = 0;                                  // empty range when the ceiling is unknown
    if (!Float.isNaN(ceilY)) {
      clo = levelOf(ceilY - CEIL_TOL);
      chi = levelOf(ceilY + CEIL_TOL);
    }
    int done = dirtyN;
    for (int i = 0; i < dirtyN; i++) {
      int c = dirtyList[i];
      dirty[c] = false;
      classify(c, lo, hi, flo, fhi, clo, chi);
    }
    dirtyN = 0;
    return done;
  }

  private void classify(int c, int lo, int hi, int flo, int fhi, int clo, int chi) {
    short[] col = levels[c];
    if (col == null) return;
    int filled = 0, az = 0;
    for (int l = Math.max(0, lo); l <= Math.min(LEVELS - 1, hi); l++) {
      int m = col[l] & 0xFFFF;
      if (m != 0) {
        filled++;
        az |= VoxelKey.azimuthMask(m);
      }
    }
    boolean floor = any(col, flo, fhi);
    if (filled >= WALL_MIN_LEVELS) {
      kind[c] = Integer.bitCount(az) >= MIN_DIRS ? WALL_COVERED : WALL;
    } else if (floor) {
      kind[c] = FLOOR;
    } else {
      kind[c] = OBJECT;
    }
    azMask[c] = (byte) az;
    if (floor && floorSeen[c] == 0) floorSeen[c] = 1;
    if (clo <= chi && any(col, clo, chi) && ceilSeen[c] == 0) ceilSeen[c] = 1;
  }

  private static boolean any(short[] col, int lo, int hi) {
    for (int l = Math.max(0, lo); l <= Math.min(LEVELS - 1, hi); l++) {
      if (col[l] != 0) return true;
    }
    return false;
  }

  /** The camera stood above this position. */
  void visit(float x, float z) {
    int c = cellIndex(x, z);
    if (c < 0) return;
    if (visited[c] == 0) visitedList[visitedN++] = c;
    if (visited[c] < SEEN_MAX) visited[c]++;
  }

  /** The camera looked at the ceiling (or floor) around (x, z) within radius r. */
  void markFootprint(float x, float z, float r, boolean ceiling) {
    byte[] seen = ceiling ? ceilSeen : floorSeen;
    int steps = (int) Math.ceil(r / cell);
    int c0 = cellIndex(x, z);
    if (c0 < 0) return;
    int cx = c0 % n, cz = c0 / n;
    for (int dz = -steps; dz <= steps; dz++) {
      for (int dx = -steps; dx <= steps; dx++) {
        int ix = cx + dx, iz = cz + dz;
        if (ix < 0 || iz < 0 || ix >= n || iz >= n) continue;
        float ex = dx * cell, ez = dz * cell;
        if (ex * ex + ez * ez > r * r) continue;
        int c = iz * n + ix;
        if (seen[c] < SEEN_MAX) seen[c]++;
      }
    }
  }
}
