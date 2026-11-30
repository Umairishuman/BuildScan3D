package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import org.junit.Test;

/**
 * Real motion: the camera path of scan #2 (computer lab, 2026-11-06), where the camera stayed within about
 * 1.1 x 1.3 m and turned 704 degrees in 97 s. The spin warning must come on for a good part of it.
 * Fixture: src/test/resources/scan002_poses_5hz.csv (poses.csv every 0.2 s, allowed by D-113).
 */
public class Scan2FixtureTest {
  static List<float[]> load() throws Exception {
    InputStream in = Scan2FixtureTest.class.getResourceAsStream("/scan002_poses_5hz.csv");
    assertNotNull("fixture on the test classpath", in);
    List<float[]> rows = new ArrayList<>();
    try (BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
      String line;
      while ((line = r.readLine()) != null) {
        if (line.isEmpty() || line.startsWith("#")) continue;
        String[] p = line.split(",");
        float[] v = new float[8];
        for (int i = 0; i < 8; i++) v[i] = Float.parseFloat(p[i]);
        rows.add(v);
      }
    }
    return rows;
  }

  /** Camera forward (-Z axis) and up (+Y axis) in the world from a pose quaternion (x, y, z, w). */
  static float[][] axes(float qx, float qy, float qz, float qw) {
    float[] zAxis = {2 * (qx * qz + qw * qy), 2 * (qy * qz - qw * qx), 1 - 2 * (qx * qx + qy * qy)};
    float[] yAxis = {2 * (qx * qy - qw * qz), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz + qw * qx)};
    return new float[][] {{-zAxis[0], -zAxis[1], -zAxis[2]}, yAxis};
  }

  @Test
  public void spinWarningOnScan2() throws Exception {
    List<float[]> rows = load();
    assertTrue("472 poses expected, got " + rows.size(), rows.size() > 400);
    SpinDetector s = new SpinDetector();
    int on = 0;
    float minX = Float.MAX_VALUE, maxX = -Float.MAX_VALUE, minZ = Float.MAX_VALUE, maxZ = -Float.MAX_VALUE;
    for (float[] v : rows) {
      float[][] a = axes(v[4], v[5], v[6], v[7]);
      if (s.update(v[0], v[1], v[3], Angles.heading(a[0], a[1]), false)) on++;
      minX = Math.min(minX, v[1]);
      maxX = Math.max(maxX, v[1]);
      minZ = Math.min(minZ, v[3]);
      maxZ = Math.max(maxZ, v[3]);
    }
    float frac = on / (float) rows.size();
    System.out.printf("scan #2: spin warning on %.0f %% of %d ticks, %d times; walked area %.2f x %.2f m%n",
        100 * frac, rows.size(), s.warnings(), maxX - minX, maxZ - minZ);
    assertTrue("walked area is small", maxX - minX < 1.5f && maxZ - minZ < 1.5f);
    // replay in Python with the same rules (plan 4.4): 28 % of the ticks, 3 warnings
    assertTrue("spin warning on " + frac, frac >= 0.15f);
    assertTrue("warnings " + s.warnings(), s.warnings() >= 2);
  }

  @Test
  public void plannerOnScan2PathNeverReachesRoomDone() throws Exception {
    // the box room seen only from scan #2's positions (shifted into the room): low coverage, warning shown
    List<float[]> rows = load();
    float[] first = rows.get(0);
    List<float[]> cams = new ArrayList<>();
    for (int i = 0; i < rows.size(); i += 10) {
      float[] v = rows.get(i);
      cams.add(new float[] {v[1] - first[1], v[2] - first[2], v[3] - first[3]});
    }
    SyntheticRoom.Feed feed = new SyntheticRoom.Feed();
    SyntheticRoom.box4x5().feed(feed, cams, true, SyntheticRoom.ALL);
    CoveragePlanner p = new CoveragePlanner();
    p.reset();
    GuidanceState st = null;
    boolean sawSpin = false;
    for (float[] v : rows) {
      float[][] a = axes(v[4], v[5], v[6], v[7]);
      float[] cam = {v[1] - first[1], v[2] - first[2], v[3] - first[3]};
      st = p.tick(v[0], cam, a[0], a[1], true, CoveragePlanner.GOOD, feed);
      sawSpin |= st.main.kind == GuidanceHint.Kind.SPIN;
    }
    assertNotNull(st);
    System.out.printf("scan #2 path in a 4 x 5 m box: coverage %d %%, done %b%n", st.coveragePct, st.roomDone);
    assertTrue("coverage " + st.coveragePct, st.coveragePct < GuidanceConfig.DONE_COVERAGE);
    assertTrue(!st.roomDone);
    assertTrue("the spin hint was shown", sawSpin);
  }
}
