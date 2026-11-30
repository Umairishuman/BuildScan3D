package com.buildscan3d.app.guidance;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class QualityFeedbackTest {
  private static float t(int i) {
    return i * 0.2f;
  }

  @Test
  public void everyReasonHasATitleAndAFix() {
    for (QualityReason r : QualityReason.values()) {
      assertFalse(r + " title", r.title.trim().isEmpty());
      assertFalse(r + " fix", r.fix.trim().isEmpty());
    }
    assertTrue(QualityReason.TRACKING_LOST_FAST.trackingLost());
    assertFalse(QualityReason.MOTION_BLUR.trackingLost());
    assertTrue(QualityReason.TRACKING_LOST_PLAIN.fix.contains("back to an area"));
    assertEquals("Slow down", QualityReason.MOTION_BLUR.fix);
    assertEquals("Turn on more light", QualityReason.TOO_DARK.fix);
  }

  @Test
  public void badShowsAfterTwoRefreshes() {
    QualityFeedback f = new QualityFeedback();
    assertEquals(QualityReason.OK, f.update(QualityReason.OK, QualityFeedback.GOOD, 0f).reason);
    assertEquals(QualityReason.OK, f.update(QualityReason.MOTION_BLUR, QualityFeedback.BAD, t(1)).reason);
    QualityFeedback.Card c = f.update(QualityReason.MOTION_BLUR, QualityFeedback.BAD, t(2));
    assertEquals(QualityReason.MOTION_BLUR, c.reason);
    assertEquals(QualityFeedback.BAD, c.severity);
    assertEquals("Moving too fast", c.title());
  }

  @Test
  public void warnAndGoodAlternatingDoesNotFlicker() {
    QualityFeedback f = new QualityFeedback();
    f.update(QualityReason.OK, QualityFeedback.GOOD, 0f);
    for (int i = 1; i <= 30; i++) {
      QualityReason r = i % 2 == 0 ? QualityReason.OK : QualityReason.TOO_DARK;
      int sev = i % 2 == 0 ? QualityFeedback.GOOD : QualityFeedback.WARN;
      assertEquals(QualityReason.OK, f.update(r, sev, t(i)).reason);
    }
  }

  @Test
  public void recoveryNeedsTheBetterStateToHold() {
    QualityFeedback f = new QualityFeedback();
    f.update(QualityReason.TOO_DARK, QualityFeedback.BAD, 0f);
    for (int i = 1; i <= 9; i++) {
      assertEquals("tick " + i, QualityReason.TOO_DARK, f.update(QualityReason.OK, QualityFeedback.GOOD, t(i)).reason);
    }
    assertEquals(QualityReason.OK, f.update(QualityReason.OK, QualityFeedback.GOOD, t(10)).reason);
  }

  @Test
  public void nullReasonIsTreatedAsOk() {
    assertEquals(QualityReason.OK, new QualityFeedback().update(null, 7, 0f).reason);
  }
}
