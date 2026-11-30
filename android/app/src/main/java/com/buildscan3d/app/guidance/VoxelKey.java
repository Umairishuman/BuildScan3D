package com.buildscan3d.app.guidance;

/**
 * Voxel keys and view-direction bits shared by CoverageMap and the planner.
 *
 * Key = 10 cm voxel indices packed into a long, 16 bits each (offset 32768). Direction mask = 16 bits,
 * bit (azBin * 2 + elBin): azBin = 8 bins of the voxel -> camera ray azimuth, elBin = 1 when the camera is more than
 * ~10 degrees above the voxel.
 */
public final class VoxelKey {
  private VoxelKey() {}

  public static long pack(int x, int y, int z) {
    return ((long) (x + 32768) << 32) | ((long) (y + 32768) << 16) | (long) (z + 32768);
  }

  public static int x(long k) {
    return (int) ((k >> 32) & 0xFFFF) - 32768;
  }

  public static int y(long k) {
    return (int) ((k >> 16) & 0xFFFF) - 32768;
  }

  public static int z(long k) {
    return (int) (k & 0xFFFF) - 32768;
  }

  /** Voxel index -> world coordinate of the voxel centre (m). */
  public static float centre(int i) {
    return (i + 0.5f) * GuidanceConfig.VOXEL;
  }

  /** World coordinate (m) -> voxel index. */
  public static int index(float metres) {
    return (int) Math.floor(metres / GuidanceConfig.VOXEL);
  }

  /** Direction bit of the ray from a voxel to the camera (dx, dy, dz = camera - voxel). */
  public static int directionBit(float dx, float dy, float dz) {
    float len = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
    double az = Math.atan2(dx, dz) + Math.PI;                       // 0..2pi
    int azBin = Math.min(7, (int) (az / (Math.PI / 4)));
    int elBin = (dy / len) > 0.17f ? 1 : 0;                          // looking down at it vs level/up
    return 1 << (azBin * 2 + elBin);
  }

  /** 16-bit direction mask -> 8-bit azimuth mask (the two elevation bits of each azimuth folded together). */
  public static int azimuthMask(int mask) {
    int a = 0;
    for (int b = 0; b < 8; b++) {
      if (((mask >> (2 * b)) & 3) != 0) a |= 1 << b;
    }
    return a;
  }

  /** Number of distinct azimuth bins in a direction mask (what "seen from n directions" means). */
  public static int azimuthCount(int mask) {
    return Integer.bitCount(azimuthMask(mask));
  }
}
