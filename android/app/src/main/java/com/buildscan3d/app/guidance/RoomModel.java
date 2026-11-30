package com.buildscan3d.app.guidance;

import static com.buildscan3d.app.guidance.GuidanceConfig.LEVELS;
import static com.buildscan3d.app.guidance.GuidanceConfig.SECTORS;

import java.util.Arrays;

/**
 * What the planner knows about the room, derived from the FloorGrid each tick: floor and ceiling height, room
 * centre, 16 bearing sectors around the centre with their wall columns, coverage %, ceiling / floor %, the loop
 * walked and "room done" (plan sections 4.1, 4.3, 4.7).
 */
final class RoomModel {
  float floorY, ceilY = Float.NaN;
  boolean floorKnown, ceilKnown;
  private float pendFloor = Float.NaN, pendCeil = Float.NaN;

  float centreX, centreZ;
  boolean hasBox;
  float minX, maxX, minZ, maxZ;
  int wallCells, coveredCells;
  final int[] secWall = new int[SECTORS];
  final int[] secCovered = new int[SECTORS];
  final int[] secNearest = new int[SECTORS];       // nearest uncovered wall column to the camera, -1 = none
  final float[] secNearestDist = new float[SECTORS];

  int coveragePct, ceilingPct, floorPct, loopSectors;
  boolean done;

  void reset(float x0, float y0, float z0) {
    floorY = y0 - GuidanceConfig.FLOOR_FALLBACK_BELOW_START;
    ceilY = Float.NaN;
    floorKnown = ceilKnown = false;
    pendFloor = pendCeil = Float.NaN;
    centreX = x0;
    centreZ = z0;
    hasBox = false;
    wallCells = coveredCells = 0;
    Arrays.fill(secWall, 0);
    Arrays.fill(secCovered, 0);
    Arrays.fill(secNearest, -1);
    coveragePct = ceilingPct = floorPct = loopSectors = 0;
    done = false;
  }

  /** Ceiling height, or the fallback (floor + 2.6 m) while it is unknown. */
  float ceilingOrFallback() {
    return ceilKnown ? ceilY : floorY + GuidanceConfig.CEIL_FALLBACK_ABOVE_FLOOR;
  }

  /** Floor / ceiling from the height histogram of the columns. Returns true when either moved (re-classify all). */
  boolean estimateHeights(FloorGrid g, float camY) {
    boolean moved = false;
    // floor: lowest strong level below the camera
    int top = Math.min(LEVELS - 1, g.levelOf(camY - GuidanceConfig.FLOOR_BELOW_CAM));
    float cand = Float.NaN;
    if (top >= 0) {
      int max = 0;
      for (int l = 0; l <= top; l++) max = Math.max(max, g.levelCount[l]);
      int thr = threshold(max);
      for (int l = 0; l <= top; l++) {
        if (g.levelCount[l] >= thr) {
          cand = g.levelY(l);
          break;
        }
      }
    }
    if (settleFloor(cand)) moved = true;
    // ceiling: highest strong level above the camera
    int bottom = Math.max(0, g.levelOf(camY + GuidanceConfig.CEIL_ABOVE_CAM));
    cand = Float.NaN;
    if (bottom < LEVELS) {
      int max = 0;
      for (int l = bottom; l < LEVELS; l++) max = Math.max(max, g.levelCount[l]);
      int thr = threshold(max);
      for (int l = LEVELS - 1; l >= bottom; l--) {
        if (g.levelCount[l] >= thr) {
          cand = g.levelY(l);
          break;
        }
      }
    }
    if (settleCeil(cand)) moved = true;
    return moved;
  }

  private static int threshold(int max) {
    return Math.max(GuidanceConfig.PEAK_MIN_COLUMNS, (int) Math.ceil(GuidanceConfig.PEAK_FRACTION * max));
  }

  private boolean settleFloor(float cand) {
    if (Float.isNaN(cand)) {
      pendFloor = Float.NaN;
      return false;
    }
    if (floorKnown && Math.abs(cand - floorY) < GuidanceConfig.HEIGHT_MOVE_MIN) {
      pendFloor = Float.NaN;
      return false;
    }
    if (!Float.isNaN(pendFloor) && Math.abs(cand - pendFloor) < GuidanceConfig.HEIGHT_MOVE_MIN) {
      boolean moved = Math.abs(cand - floorY) >= GuidanceConfig.HEIGHT_MOVE_MIN || !floorKnown;
      floorY = cand;
      floorKnown = true;
      pendFloor = Float.NaN;
      return moved;
    }
    pendFloor = cand;
    return false;
  }

  private boolean settleCeil(float cand) {
    if (Float.isNaN(cand)) {
      pendCeil = Float.NaN;
      return false;
    }
    if (ceilKnown && Math.abs(cand - ceilY) < GuidanceConfig.HEIGHT_MOVE_MIN) {
      pendCeil = Float.NaN;
      return false;
    }
    if (!Float.isNaN(pendCeil) && Math.abs(cand - pendCeil) < GuidanceConfig.HEIGHT_MOVE_MIN) {
      ceilY = cand;
      ceilKnown = true;
      pendCeil = Float.NaN;
      return true;
    }
    pendCeil = cand;
    return false;
  }

  /** Sector (0..15) of a world position around the room centre. */
  int sectorOf(float x, float z) {
    return sectorOfBearing(Angles.bearing(x - centreX, z - centreZ));
  }

  static int sectorOfBearing(float b) {
    float a = b < 0 ? b + Angles.TWO_PI : b;
    int s = (int) (a / (Angles.TWO_PI / SECTORS));
    return Math.max(0, Math.min(SECTORS - 1, s));
  }

  /** Bearing of the middle of a sector. */
  static float sectorBearing(int s) {
    return Angles.wrap((s + 0.5f) * Angles.TWO_PI / SECTORS);
  }

  /** Walls per sector, bounding box, centre and coverage %. Cheap: one pass over the occupied columns. */
  void sweep(FloorGrid g, float camX, float camZ) {
    Arrays.fill(secWall, 0);
    Arrays.fill(secCovered, 0);
    Arrays.fill(secNearest, -1);
    Arrays.fill(secNearestDist, Float.MAX_VALUE);
    wallCells = coveredCells = 0;
    float x0 = Float.MAX_VALUE, x1 = -Float.MAX_VALUE, z0 = Float.MAX_VALUE, z1 = -Float.MAX_VALUE;
    for (int i = 0; i < g.occupiedN; i++) {
      int c = g.occupied[i];
      byte k = g.kind[c];
      if (!FloorGrid.isWall(k)) continue;
      float x = g.cellX(c), z = g.cellZ(c);
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
      z0 = Math.min(z0, z);
      z1 = Math.max(z1, z);
      wallCells++;
      int s = sectorOf(x, z);
      secWall[s]++;
      if (k == FloorGrid.WALL_COVERED) {
        secCovered[s]++;
        coveredCells++;
      } else {
        float dx = x - camX, dz = z - camZ;
        float d = (float) Math.sqrt(dx * dx + dz * dz);
        if (d < secNearestDist[s]) {
          secNearestDist[s] = d;
          secNearest[s] = c;
        }
      }
    }
    hasBox = wallCells > 0;
    if (hasBox) {
      minX = x0;
      maxX = x1;
      minZ = z0;
      maxZ = z1;
    }
    if (wallCells >= GuidanceConfig.CENTRE_MIN_WALLS) {
      float tx = (x0 + x1) / 2f, tz = (z0 + z1) / 2f;
      float dx = tx - centreX, dz = tz - centreZ;
      float d = (float) Math.sqrt(dx * dx + dz * dz);
      float step = GuidanceConfig.CENTRE_MAX_STEP;
      if (d <= step) {
        centreX = tx;
        centreZ = tz;
      } else {
        centreX += dx / d * step;
        centreZ += dz / d * step;
      }
    }
    coveragePct = coveragePercent(secWall, secCovered);
  }

  /**
   * 100 x covered / (wall columns + missing), where missing = for each sector without any wall column the mean wall
   * columns of the other sectors: parts of the room never looked at count as uncovered.
   */
  static int coveragePercent(int[] wall, int[] covered) {
    int nonEmpty = 0, sumWall = 0, sumCov = 0;
    for (int s = 0; s < wall.length; s++) {
      if (wall[s] > 0) {
        nonEmpty++;
        sumWall += wall[s];
        sumCov += covered[s];
      }
    }
    if (nonEmpty == 0) return 0;
    float missing = (wall.length - nonEmpty) * (sumWall / (float) nonEmpty);
    return Math.round(100f * sumCov / (sumWall + missing));
  }

  private boolean interior(FloorGrid g, int c) {
    if (FloorGrid.isWall(g.kind[c])) return false;
    if (!hasBox) return true;
    float x = g.cellX(c), z = g.cellZ(c);
    return x > minX && x < maxX && z > minZ && z < maxZ;
  }

  /** Ceiling / floor % over the interior (inside the wall bounding box) and the loop sectors walked. ~1 Hz. */
  void updateSurfaces(FloorGrid g) {
    if (hasBox) {
      int ix0 = Math.max(0, (int) Math.floor((minX - g.originX) / g.cell));
      int ix1 = Math.min(g.n - 1, (int) Math.floor((maxX - g.originX) / g.cell));
      int iz0 = Math.max(0, (int) Math.floor((minZ - g.originZ) / g.cell));
      int iz1 = Math.min(g.n - 1, (int) Math.floor((maxZ - g.originZ) / g.cell));
      int inner = 0, ceil = 0, floor = 0;
      for (int iz = iz0; iz <= iz1; iz++) {
        for (int ix = ix0; ix <= ix1; ix++) {
          int c = iz * g.n + ix;
          if (!interior(g, c)) continue;
          inner++;
          if (g.ceilSeen[c] > 0) ceil++;
          if (g.floorSeen[c] > 0) floor++;
        }
      }
      ceilingPct = inner == 0 ? 0 : Math.round(100f * ceil / inner);
      floorPct = inner == 0 ? 0 : Math.round(100f * floor / inner);
    } else {
      ceilingPct = floorPct = 0;
    }
    int mask = 0;
    for (int i = 0; i < g.visitedN; i++) {
      int c = g.visitedList[i];
      float x = g.cellX(c), z = g.cellZ(c);
      float dx = x - centreX, dz = z - centreZ;
      if (dx * dx + dz * dz < GuidanceConfig.LOOP_DEADZONE * GuidanceConfig.LOOP_DEADZONE) continue;
      mask |= 1 << sectorOf(x, z);
    }
    loopSectors = Integer.bitCount(mask);
  }

  /** Fraction of the interior cells within r of (x, z) whose ceiling (or floor) was seen; -1 = no such cells. */
  float seenFraction(FloorGrid g, boolean ceiling, float x, float z, float r) {
    byte[] seen = ceiling ? g.ceilSeen : g.floorSeen;
    int c0 = g.cellIndex(x, z);
    if (c0 < 0) return -1f;
    int steps = (int) Math.ceil(r / g.cell);
    int cx = c0 % g.n, cz = c0 / g.n;
    int inner = 0, hit = 0;
    for (int dz = -steps; dz <= steps; dz++) {
      for (int dx = -steps; dx <= steps; dx++) {
        int ix = cx + dx, iz = cz + dz;
        if (ix < 0 || iz < 0 || ix >= g.n || iz >= g.n) continue;
        float ex = dx * g.cell, ez = dz * g.cell;
        if (ex * ex + ez * ez > r * r) continue;
        int c = iz * g.n + ix;
        if (!interior(g, c)) continue;
        inner++;
        if (seen[c] > 0) hit++;
      }
    }
    return inner == 0 ? -1f : hit / (float) inner;
  }

  boolean loopClosed() {
    return loopSectors >= GuidanceConfig.DONE_LOOP_SECTORS;
  }

  /** Room done (plan 4.7); sticky once reached. */
  boolean checkDone(float elapsedS, float okFraction) {
    if (!done) {
      done = isDone(coveragePct, loopSectors, ceilingPct, floorPct, elapsedS, okFraction);
    }
    return done;
  }

  static boolean isDone(int coverage, int loop, int ceiling, int floor, float elapsedS, float okFraction) {
    return coverage >= GuidanceConfig.DONE_COVERAGE
        && loop >= GuidanceConfig.DONE_LOOP_SECTORS
        && ceiling >= GuidanceConfig.DONE_CEILING
        && floor >= GuidanceConfig.DONE_FLOOR
        && elapsedS >= GuidanceConfig.DONE_MIN_S
        && okFraction >= GuidanceConfig.DONE_MIN_OK;
  }
}
