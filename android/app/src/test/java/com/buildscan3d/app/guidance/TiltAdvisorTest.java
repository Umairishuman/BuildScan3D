package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class TiltAdvisorTest {
  @Test
  public void ceilingNotSeenNearbyAndPhoneLevel() {
    assertEquals(GuidanceHint.Kind.TILT_UP, new TiltAdvisor().advise(20f, 20f, 0f, 0.1f, 0.9f));
  }

  @Test
  public void alreadyTiltedUpGivesNoTiltUpHint() {
    assertEquals(GuidanceHint.Kind.NONE, new TiltAdvisor().advise(20f, 20f, 40f, 0.1f, 0.9f));
  }

  @Test
  public void ceilingDoneFloorNot() {
    assertEquals(GuidanceHint.Kind.TILT_DOWN, new TiltAdvisor().advise(20f, 20f, 0f, 0.9f, 0.1f));
  }

  @Test
  public void steepForLongOverADoneCeilingMeansHoldLevel() {
    TiltAdvisor t = new TiltAdvisor();
    GuidanceHint.Kind k = GuidanceHint.Kind.NONE;
    for (int i = 0; i <= 25; i++) k = t.advise(20f + i * 0.2f, 20f + i * 0.2f, 70f, 0.9f, 0.9f);
    assertEquals(GuidanceHint.Kind.HOLD_LEVEL, k);
    assertTrue(TiltAdvisor.hint(k, 70f).text.contains("ceiling"));
    assertTrue(TiltAdvisor.hint(k, -70f).text.contains("floor"));
  }

  @Test
  public void steepForAShortWhileIsFine() {
    TiltAdvisor t = new TiltAdvisor();
    GuidanceHint.Kind k = GuidanceHint.Kind.NONE;
    for (int i = 0; i <= 10; i++) k = t.advise(20f + i * 0.2f, 20f + i * 0.2f, 70f, 0.9f, 0.9f);
    assertEquals(GuidanceHint.Kind.NONE, k);
  }

  @Test
  public void quietDuringTheFirst15Seconds() {
    assertEquals(GuidanceHint.Kind.NONE, new TiltAdvisor().advise(5f, 5f, 0f, 0f, 0f));
  }

  @Test
  public void nothingToJudgeOrAllSeen() {
    assertEquals(GuidanceHint.Kind.NONE, new TiltAdvisor().advise(20f, 20f, 0f, -1f, -1f));
    assertEquals(GuidanceHint.Kind.NONE, new TiltAdvisor().advise(20f, 20f, 0f, 0.9f, 0.9f));
    assertEquals(GuidanceHint.NONE, TiltAdvisor.hint(GuidanceHint.Kind.NONE, 0f));
  }
}
