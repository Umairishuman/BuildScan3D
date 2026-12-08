package com.buildscan3d.app.guidance;

import java.util.ArrayList;
import java.util.List;

/**
 * Live capture guidance (D-107, docs/progress/PATHFINDING_PLAN.md): where to walk next, how to tilt the phone, and
 * what is left. Plain Java so it can be unit-tested; CaptureActivity ticks it on the coverage executor (~5 Hz) right
 * after CoverageMap.project(), never on the GL thread.
 *
 * Usage: reset() when a recording starts; tick(...) every coverage refresh while tracking; summary() at the end.
 * tick and summary are synchronized (summary is called from the UI thread).
 */
public final class CoveragePlanner {
  /** Severity values for tick(): same order as QualityMonitor.Level. */
  public static final int GOOD = 0, WARN = 1, BAD = 2;

  private final FloorGrid grid = new FloorGrid();
  private final RoomModel room = new RoomModel();
  private final SpinDetector spin = new SpinDetector();
  private final TargetChooser target = new TargetChooser();
  private final TiltAdvisor tilt = new TiltAdvisor();
  private final HintArbiter arbiter = new HintArbiter();

  private boolean started;
  private float startT, startHeading;
  private float lastSurfacesT;
  private int tickN, tracked, ok;
  private float[] path = new float[2 * GuidanceConfig.PATH_MAX_POINTS];
  private int pathN;
  private GuidanceState last;

  public synchronized void reset() {
    started = false;
    last = null;
  }

  /** Last state computed (null before the first tick of a recording). */
  public synchronized GuidanceState last() {
    return last;
  }

  /**
   * One planner tick.
   *
   * @param nowS time in seconds (any monotonic origin)
   * @param cam camera position (world, m)
   * @param fwd camera forward unit vector (world): minus the camera's Z axis
   * @param up screen-up unit vector (world): the display-oriented camera's Y axis
   * @param tracking ARCore is tracking
   * @param severity image quality: GOOD / WARN / BAD
   * @param feed voxel changes since the last tick (CoverageMap), may be null
   */
  public synchronized GuidanceState tick(float nowS, float[] cam, float[] fwd, float[] up, boolean tracking,
      int severity, VoxelFeed feed) {
    long t0 = System.nanoTime();
    float heading = Angles.heading(fwd, up);
    if (!started) start(nowS, cam, heading);
    if (feed != null) feed.drainChanges(grid);

    if (!tracking) {
      GuidanceHint m = arbiter.main(HintArbiter.TRACKING_PAUSED, nowS);
      GuidanceHint tl = arbiter.tilt(GuidanceHint.NONE, nowS);
      last = state(m, tl, cam, heading, t0);
      return last;
    }
    float pitch = Angles.pitchDeg(fwd);
    float cx = cam[0], cy = cam[1], cz = cam[2];
    grid.visit(cx, cz);
    addPath(cx, cz);
    tracked++;
    if (severity < BAD) ok++;

    if (tickN++ % GuidanceConfig.HEIGHT_EVERY_TICKS == 0 && room.estimateHeights(grid, cy)) grid.markAllDirty();
    footprints(cam, fwd, pitch);
    grid.classifyDirty(room.floorY, room.ceilKnown ? room.ceilY : room.ceilingOrFallback());
    room.sweep(grid, cx, cz);
    if (nowS - lastSurfacesT >= 1f) {
      lastSurfacesT = nowS;
      room.updateSurfaces(grid);
      room.checkDone(nowS - startT, tracked == 0 ? 0f : ok / (float) tracked);
    }
    target.updateLoopDirection(cx, cz, room.centreX, room.centreZ);
    boolean spinning = spin.update(nowS, cx, cz, heading, room.loopClosed());
    GuidanceHint walk = target.choose(room, grid, cx, cz, heading, nowS);
    GuidanceHint cand = HintArbiter.candidate(true, severity >= BAD, spinning, room.done, walk);
    GuidanceHint m = arbiter.main(cand, nowS);

    float ceilNear = room.seenFraction(grid, true, cx, cz, GuidanceConfig.TILT_NEAR_R);
    float floorNear = room.seenFraction(grid, false, cx, cz, GuidanceConfig.TILT_NEAR_R);
    GuidanceHint.Kind tk = tilt.advise(nowS, nowS - startT, pitch, ceilNear, floorNear);
    if (room.done || severity >= BAD) tk = GuidanceHint.Kind.NONE;
    GuidanceHint tl = arbiter.tilt(TiltAdvisor.hint(tk, pitch), nowS);

    last = state(m, tl, cam, heading, t0);
    return last;
  }

  private void start(float nowS, float[] cam, float heading) {
    grid.reset(cam[0], cam[1], cam[2]);
    room.reset(cam[0], cam[1], cam[2]);
    spin.reset();
    target.reset();
    tilt.reset();
    arbiter.reset();
    started = true;
    startT = nowS;
    startHeading = heading;
    lastSurfacesT = nowS - 1f;
    tickN = tracked = ok = 0;
    pathN = 0;
  }

  /** Where the camera looks at the ceiling / floor, mark the cells around that point as seen (plan 4.6). */
  private void footprints(float[] cam, float[] fwd, float pitch) {
    boolean up = pitch > GuidanceConfig.FOOTPRINT_PITCH;
    boolean down = pitch < -GuidanceConfig.FOOTPRINT_PITCH;
    if (!up && !down) return;
    float planeY = up ? room.ceilingOrFallback() : room.floorY;
    if (Math.abs(fwd[1]) < 1e-3f) return;
    float t = (planeY - cam[1]) / fwd[1];
    if (t <= 0 || t > GuidanceConfig.FOOTPRINT_MAX_RANGE) return;
    float hx = cam[0] + fwd[0] * t, hz = cam[2] + fwd[2] * t;
    float r = Math.max(GuidanceConfig.FOOTPRINT_MIN, Math.min(GuidanceConfig.FOOTPRINT_MAX,
        GuidanceConfig.FOOTPRINT_SCALE * t));
    grid.markFootprint(hx, hz, r, up);
  }

  private void addPath(float x, float z) {
    if (pathN > 0) {
      float dx = x - path[2 * pathN - 2], dz = z - path[2 * pathN - 1];
      if (dx * dx + dz * dz < GuidanceConfig.PATH_MIN_STEP * GuidanceConfig.PATH_MIN_STEP) return;
    }
    if (pathN == GuidanceConfig.PATH_MAX_POINTS) {                  // full: keep every second point
      int k = 0;
      for (int i = 0; i < pathN; i += 2) {
        path[2 * k] = path[2 * i];
        path[2 * k + 1] = path[2 * i + 1];
        k++;
      }
      pathN = k;
    }
    path[2 * pathN] = x;
    path[2 * pathN + 1] = z;
    pathN++;
  }

  private GuidanceState state(GuidanceHint m, GuidanceHint tl, float[] cam, float heading, long t0) {
    MiniMap map = miniMap(cam, heading);
    float ms = (System.nanoTime() - t0) / 1e6f;
    return new GuidanceState(m == null ? GuidanceHint.NONE : m, tl == null ? GuidanceHint.NONE : tl,
        room.coveragePct, room.ceilingPct, room.floorPct, room.done, spin.spinning(), room.loopClosed(), map, ms);
  }

  /** Crop of the grid around the walls (or the camera, before walls are known) plus a 1 m margin. */
  private MiniMap miniMap(float[] cam, float heading) {
    float x0, x1, z0, z1;
    if (room.hasBox) {
      x0 = Math.min(room.minX, cam[0]);
      x1 = Math.max(room.maxX, cam[0]);
      z0 = Math.min(room.minZ, cam[2]);
      z1 = Math.max(room.maxZ, cam[2]);
    } else {
      x0 = x1 = cam[0];
      z0 = z1 = cam[2];
    }
    float m = GuidanceConfig.MAP_MARGIN;
    int ix0 = clampCell((int) Math.floor((x0 - m - grid.originX) / grid.cell));
    int ix1 = clampCell((int) Math.floor((x1 + m - grid.originX) / grid.cell));
    int iz0 = clampCell((int) Math.floor((z0 - m - grid.originZ) / grid.cell));
    int iz1 = clampCell((int) Math.floor((z1 + m - grid.originZ) / grid.cell));
    int w = ix1 - ix0 + 1, h = iz1 - iz0 + 1;
    byte[] kinds = new byte[w * h];
    for (int j = 0; j < h; j++) {
      for (int i = 0; i < w; i++) kinds[j * w + i] = grid.kind[(iz0 + j) * grid.n + ix0 + i];
    }
    float[] p = new float[2 * pathN];
    System.arraycopy(path, 0, p, 0, p.length);
    return new MiniMap(w, h, grid.originX + ix0 * grid.cell, grid.originZ + iz0 * grid.cell, grid.cell, kinds, p,
        cam[0], cam[2], heading, target.targetX, target.targetZ, startHeading);
  }

  private int clampCell(int i) {
    return Math.max(0, Math.min(grid.n - 1, i));
  }

  /** Numbers for the end-of-recording card. */
  public synchronized CaptureSummary summary() {
    if (started) room.updateSurfaces(grid);
    List<String> parts = new ArrayList<>();
    if (started) {
      boolean seesRoom = room.wallCells >= GuidanceConfig.CENTRE_MIN_WALLS;
      for (int s = 0; s < GuidanceConfig.SECTORS; s++) {
        int wall = room.secWall[s];
        boolean poor = wall == 0 ? seesRoom : room.secCovered[s] * 2 < wall;
        if (!poor) continue;
        String name = CaptureSummary.partName(RoomModel.sectorBearing(s) - startHeading);
        if (!parts.contains(name)) parts.add(name);
      }
    }
    int good = tracked == 0 ? 0 : Math.round(100f * ok / tracked);
    return new CaptureSummary(good, room.coveragePct, room.ceilingPct, room.floorPct, room.loopClosed(), room.done,
        parts);
  }
}
