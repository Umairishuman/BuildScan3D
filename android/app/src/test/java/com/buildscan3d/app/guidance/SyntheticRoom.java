package com.buildscan3d.app.guidance;

import java.util.ArrayList;
import java.util.List;

/**
 * Box room for the tests, in 10 cm voxel indices: walls at x = x0 / x1 and z = z0 / z1, floor layer at yFloor,
 * ceiling layer at yCeil. Voxel masks are computed with the same rule as CoverageMap.addDepth (VoxelKey.directionBit
 * of the voxel -> camera ray) for every camera position given; no occlusion, every voxel confident.
 *
 * box4x5(): 4.0 x 5.0 m, floor at y = -1.35 m, ceiling at 1.25 m, for a camera at y = 0 (about 1.35 m above the floor).
 */
final class SyntheticRoom {
  interface Filter {
    boolean keep(int x, int y, int z);
  }

  static final Filter ALL = (x, y, z) -> true;

  final int x0, x1, z0, z1, yFloor, yCeil;

  SyntheticRoom(int x0, int x1, int z0, int z1, int yFloor, int yCeil) {
    this.x0 = x0;
    this.x1 = x1;
    this.z0 = z0;
    this.z1 = z1;
    this.yFloor = yFloor;
    this.yCeil = yCeil;
  }

  static SyntheticRoom box4x5() {
    return new SyntheticRoom(-20, 19, -25, 24, -14, 12);
  }

  boolean isWall(int x, int y, int z) {
    return y > yFloor && y < yCeil && (x == x0 || x == x1 || z == z0 || z == z1);
  }

  /** Feeds the walls (and, if asked, floor and ceiling) as seen from all the camera positions. */
  void feed(VoxelSink sink, List<float[]> cams, boolean floorAndCeiling, Filter f) {
    for (int x = x0; x <= x1; x++) {
      for (int z = z0; z <= z1; z++) {
        for (int y = yFloor; y <= yCeil; y++) {
          boolean wall = isWall(x, y, z);
          boolean fc = y == yFloor || y == yCeil;
          if (!wall && !(floorAndCeiling && fc)) continue;
          if (!f.keep(x, y, z)) continue;
          voxel(sink, x, y, z, cams);
        }
      }
    }
  }

  /** One voxel seen from the cameras. */
  static void voxel(VoxelSink sink, int x, int y, int z, List<float[]> cams) {
    float cx = VoxelKey.centre(x), cy = VoxelKey.centre(y), cz = VoxelKey.centre(z);
    int mask = 0;
    for (float[] c : cams) mask |= VoxelKey.directionBit(c[0] - cx, c[1] - cy, c[2] - cz);
    sink.accept(VoxelKey.pack(x, y, z), mask, Math.max(GuidanceConfig.MIN_HITS, cams.size()));
  }

  /** n camera positions evenly along a rectangle (half sizes hx, hz) around the origin, at height 0. */
  static List<float[]> loop(float hx, float hz, int n) {
    List<float[]> pts = new ArrayList<>();
    float per = 4 * (hx + hz);
    for (int i = 0; i < n; i++) {
      pts.add(loopPoint(hx, hz, per * i / n));
    }
    return pts;
  }

  /** Point at distance d along the rectangle loop (counter-clockwise from (-hx, -hz) toward +X first). */
  static float[] loopPoint(float hx, float hz, float d) {
    float per = 4 * (hx + hz);
    d = ((d % per) + per) % per;
    if (d < 2 * hx) return new float[] {-hx + d, 0f, -hz};
    if (d < 2 * hx + 2 * hz) return new float[] {hx, 0f, -hz + (d - 2 * hx)};
    if (d < 4 * hx + 2 * hz) return new float[] {hx - (d - 2 * hx - 2 * hz), 0f, hz};
    return new float[] {-hx, 0f, hz - (d - 4 * hx - 2 * hz)};
  }

  /** The loop 0.5 m inside the walls of box4x5(). */
  static List<float[]> perimeterLoop() {
    return loop(1.45f, 1.95f, 60);
  }

  static List<float[]> one(float x, float y, float z) {
    List<float[]> l = new ArrayList<>();
    l.add(new float[] {x, y, z});
    return l;
  }

  /** Grid + room model ready for target / coverage tests (camera at camX, camZ, height 0). */
  static RoomModel prepare(FloorGrid g, float camX, float camZ) {
    RoomModel r = new RoomModel();
    r.reset(0f, 0f, 0f);
    r.estimateHeights(g, 0f);
    r.estimateHeights(g, 0f);
    g.classifyDirty(r.floorY, r.ceilingOrFallback());
    for (int i = 0; i < 40; i++) r.sweep(g, camX, camZ);
    r.updateSurfaces(g);
    return r;
  }

  /** A VoxelFeed that buffers what it is given, for CoveragePlanner.tick. */
  static final class Feed implements VoxelFeed, VoxelSink {
    private final List<long[]> items = new ArrayList<>();

    @Override
    public void accept(long key, int mask, int hits) {
      items.add(new long[] {key, mask, hits});
    }

    @Override
    public void drainChanges(VoxelSink sink) {
      for (long[] i : items) sink.accept(i[0], (int) i[1], (int) i[2]);
      items.clear();
    }
  }
}
