package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class SpinDetectorTest {
  private static final float DT = 0.2f;   // 5 Hz, like the coverage executor

  @Test
  public void fastSpinOnOneSpot() {
    SpinDetector s = new SpinDetector();
    boolean any = false;
    for (int i = 0; i <= 10; i++) {                         // 180 deg in 2 s, 5 cm sway
      any |= s.update(i * DT, 0.005f * i, 0f, Angles.rad(18f * i), false);
    }
    assertTrue(any);
    assertTrue(s.spinning());
  }

  @Test
  public void slowTurningOnOneSpotLikeScan2() {
    SpinDetector s = new SpinDetector();
    for (int i = 0; i <= 60; i++) {                         // 10 deg/s for 12 s, standing
      s.update(i * DT, 0f, 0f, Angles.wrap(Angles.rad(2f * i)), false);
    }
    assertTrue(s.spinning());
  }

  @Test
  public void walkingWhileTurningIsNotASpin() {
    SpinDetector s = new SpinDetector();
    for (int i = 0; i <= 75; i++) {                         // 0.4 m/s along a line, looking left and right
      float heading = Angles.rad(30f * (float) Math.sin(i * 0.5));
      assertFalse("tick " + i, s.update(i * DT, 0.08f * i, 0f, heading, false));
    }
    assertEquals(0, s.warnings());
  }

  @Test
  public void slowPanWhileStandingIsNotASpin() {
    SpinDetector s = new SpinDetector();
    for (int i = 0; i <= 75; i++) {                         // 30 deg over 3 s, then hold
      float heading = Angles.rad(Math.min(30f, 2f * i));
      assertFalse(s.update(i * DT, 0f, 0f, heading, false));
    }
  }

  @Test
  public void walkingAwayEndsTheSpinButSwayingDoesNot() {
    SpinDetector s = new SpinDetector();
    int i = 0;
    for (; i <= 10; i++) s.update(i * DT, 0f, 0f, Angles.rad(18f * i), false);
    assertTrue(s.spinning());
    // keep turning while swaying up to 0.4 m around the spot: stays on (no flicker between 0.3 and 0.6 m)
    for (int k = 0; k < 20; k++, i++) {
      float sway = 0.4f * (float) Math.sin(k * 0.6);
      assertTrue("tick " + k, s.update(i * DT, sway, 0f, Angles.wrap(Angles.rad(18f * i)), false));
    }
    // walk 1 m away
    boolean off = false;
    for (int k = 1; k <= 10; k++, i++) {
      off |= !s.update(i * DT, 0.1f * k + 0.4f, 0f, Angles.wrap(Angles.rad(18f * i)), false);
    }
    assertTrue(off);
  }

  @Test
  public void stoppingToTurnEndsTheSpin() {
    SpinDetector s = new SpinDetector();
    int i = 0;
    for (; i <= 10; i++) s.update(i * DT, 0f, 0f, Angles.rad(18f * i), false);
    assertTrue(s.spinning());
    float h = Angles.wrap(Angles.rad(180f));
    for (int k = 0; k < 20; k++, i++) s.update(i * DT, 0f, 0f, h, false);
    assertFalse(s.spinning());
  }

  @Test
  public void noWarningOnceTheLoopIsClosed() {
    SpinDetector s = new SpinDetector();
    for (int i = 0; i <= 20; i++) {
      assertFalse(s.update(i * DT, 0f, 0f, Angles.wrap(Angles.rad(18f * i)), true));
    }
    assertEquals(0, s.warnings());
  }
}
