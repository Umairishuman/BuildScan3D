package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class VoxelKeyTest {
  /** The key layout CoverageMap used before the guidance package existed (must stay the same). */
  private static long oldKey(int x, int y, int z) {
    return ((long) (x + 32768) << 32) | ((long) (y + 32768) << 16) | (long) (z + 32768);
  }

  @Test
  public void packUnpackRoundTripIncludingNegatives() {
    int[][] cases = {{0, 0, 0}, {-1, -1, -1}, {123, -45, 6789}, {-32768, 32767, -500}, {20, -14, -25}};
    for (int[] c : cases) {
      long k = VoxelKey.pack(c[0], c[1], c[2]);
      assertEquals(oldKey(c[0], c[1], c[2]), k);
      assertEquals(c[0], VoxelKey.x(k));
      assertEquals(c[1], VoxelKey.y(k));
      assertEquals(c[2], VoxelKey.z(k));
    }
  }

  @Test
  public void centreAndIndex() {
    assertEquals(0.05f, VoxelKey.centre(0), 1e-6f);
    assertEquals(-0.05f, VoxelKey.centre(-1), 1e-6f);
    assertEquals(-1, VoxelKey.index(-0.01f));
    assertEquals(12, VoxelKey.index(1.25f));
  }

  @Test
  public void azimuthMaskFoldsElevation() {
    assertEquals(0, VoxelKey.azimuthMask(0));
    assertEquals(1, VoxelKey.azimuthMask(0b01));
    assertEquals(1, VoxelKey.azimuthMask(0b11));
    assertEquals(0b1000_0001, VoxelKey.azimuthMask(0b10_0000_0000_0000_10));
    assertEquals(3, VoxelKey.azimuthCount(0b01_0101));        // azimuth bins 0, 1, 2
    assertEquals(2, VoxelKey.azimuthCount(0b1111));             // bins 0 and 1, both elevations
  }

  @Test
  public void directionBitMatchesCoverageMapRule() {
    float[][] rays = {{1, 0, 0}, {0, 0, 1}, {-1, 0.5f, -1}, {0.3f, -2, 0.1f}, {-0.2f, 0.1f, 3}};
    for (float[] r : rays) {
      float len = (float) Math.sqrt(r[0] * r[0] + r[1] * r[1] + r[2] * r[2]);
      double az = Math.atan2(r[0], r[2]) + Math.PI;
      int azBin = Math.min(7, (int) (az / (Math.PI / 4)));
      int elBin = (r[1] / len) > 0.17f ? 1 : 0;
      assertEquals(1 << (azBin * 2 + elBin), VoxelKey.directionBit(r[0], r[1], r[2]));
    }
  }
}
