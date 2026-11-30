package com.buildscan3d.app.guidance;

/**
 * Why the live image quality is what it is, and what the person should do about it (plan 3.6). QualityMonitor
 * sets one per frame next to its GOOD / WARN / BAD level; the quality card shows the title and the fix.
 */
public enum QualityReason {
  OK("Good", "Keep going"),
  TRACKING_STARTING("Starting tracking", "Move the phone slowly"),
  TRACKING_LOST_DARK("Tracking lost: too dark", "Add light, then move slowly back to an area you already recorded"),
  TRACKING_LOST_FAST("Tracking lost: moving too fast", "Move slowly back to an area you already recorded"),
  TRACKING_LOST_PLAIN("Tracking lost: plain surface",
      "Aim at a corner or edge, then move back to an area you already recorded"),
  TRACKING_LOST_OTHER("Tracking lost", "Move slowly back to an area you already recorded"),
  CAMERA_UNAVAILABLE("Camera unavailable", "Close other apps that use the camera"),
  TRACKING_ERROR("Tracking error", "Stop and start the recording again"),
  MOTION_BLUR("Moving too fast", "Slow down"),
  IMAGE_BLURRY("Image blurry", "Hold the phone steady"),
  LOW_TEXTURE("Plain surface", "Keep a corner, edge or object in view"),
  TOO_DARK("Too dark", "Turn on more light"),
  TOO_BRIGHT("Too bright", "Avoid pointing at windows or lamps");

  public final String title;
  public final String fix;

  QualityReason(String title, String fix) {
    this.title = title;
    this.fix = fix;
  }

  public boolean trackingLost() {
    switch (this) {
      case TRACKING_STARTING:
      case TRACKING_LOST_DARK:
      case TRACKING_LOST_FAST:
      case TRACKING_LOST_PLAIN:
      case TRACKING_LOST_OTHER:
      case CAMERA_UNAVAILABLE:
      case TRACKING_ERROR:
        return true;
      default:
        return false;
    }
  }
}
