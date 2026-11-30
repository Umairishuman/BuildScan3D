package com.buildscan3d.app.guidance;

import static com.buildscan3d.app.guidance.GuidanceConfig.SECTORS;

import java.util.Locale;

/**
 * Where to walk next (plan 4.5): the nearest under-covered wall area, preferring to continue the loop around the
 * room in the direction the person already walks, and keeping the current target unless another one is clearly
 * better for a while.
 */
final class TargetChooser {
  /** Current target sector (-1 = none) and the point the arrow points at. */
  int targetSector = -1;
  float targetX = Float.NaN, targetZ = Float.NaN;
  /** +1 = walking with increasing bearing around the centre (clockwise seen from above), -1 = the other way, 0 = unknown. */
  int loopDir;

  private boolean hasLast;
  private float lastX, lastZ, lastBearing;
  private float walkAcc, turnAcc;
  private int pendingSector = -1;
  private float pendingSince;
  private boolean hasArrow;
  private float arrowVx, arrowVy;

  void reset() {
    targetSector = -1;
    targetX = targetZ = Float.NaN;
    loopDir = 0;
    hasLast = false;
    walkAcc = turnAcc = 0f;
    pendingSector = -1;
    hasArrow = false;
  }

  /** Learns the walking direction around the room centre from the last ~2 m walked. */
  void updateLoopDirection(float camX, float camZ, float centreX, float centreZ) {
    float dx = camX - centreX, dz = camZ - centreZ;
    if (dx * dx + dz * dz < GuidanceConfig.LOOP_DEADZONE * GuidanceConfig.LOOP_DEADZONE) {
      hasLast = false;
      return;
    }
    float b = Angles.bearing(dx, dz);
    if (hasLast) {
      float mx = camX - lastX, mz = camZ - lastZ;
      walkAcc += (float) Math.sqrt(mx * mx + mz * mz);
      turnAcc += Angles.wrap(b - lastBearing);
      if (walkAcc >= GuidanceConfig.LOOP_DECIDE_WALK) {
        if (Math.abs(Angles.deg(turnAcc)) >= GuidanceConfig.LOOP_DECIDE_MIN_DEG) loopDir = turnAcc > 0 ? 1 : -1;
        walkAcc = turnAcc = 0f;
      }
    }
    hasLast = true;
    lastX = camX;
    lastZ = camZ;
    lastBearing = b;
  }

  /** Score of a candidate (lower is better): distance + penalty when behind the walking direction - stickiness. */
  static float score(float dist, boolean behind, boolean current) {
    return dist + (behind ? GuidanceConfig.BEHIND_PENALTY : 0f) - (current ? GuidanceConfig.STICKY_BONUS : 0f);
  }

  /** Is a sector bearing behind the camera's bearing around the centre, for this walking direction? */
  static boolean behind(float sectorBearing, float camBearing, int loopDir) {
    if (loopDir == 0) return false;
    float rel = Angles.wrap(sectorBearing - camBearing);
    return rel * loopDir < -Angles.rad(360f / SECTORS);
  }

  /**
   * Switch from the current target to the best one? Only when the best scores >= 30 % lower for 2 s, or at once
   * when there is no current target (it was covered).
   */
  boolean shouldSwitch(int best, float bestScore, float currentScore, float now) {
    if (best == targetSector) {
      pendingSector = -1;
      return false;
    }
    if (targetSector < 0 || Float.isNaN(currentScore)) {
      pendingSector = -1;
      return true;
    }
    if (bestScore <= (1f - GuidanceConfig.SWITCH_GAIN) * currentScore) {
      if (pendingSector != best) {
        pendingSector = best;
        pendingSince = now;
      }
      if (now - pendingSince >= GuidanceConfig.SWITCH_HOLD_S) {
        pendingSector = -1;
        return true;
      }
      return false;
    }
    pendingSector = -1;
    return false;
  }

  /** The walk hint for this tick (WALK_TO_TARGET, FOLLOW_WALL, TURN_TO_UNSEEN or START). */
  GuidanceHint choose(RoomModel room, FloorGrid g, float camX, float camZ, float heading, float now) {
    float camBearing = Angles.bearing(camX - room.centreX, camZ - room.centreZ);
    boolean seesRoom = room.wallCells >= GuidanceConfig.CENTRE_MIN_WALLS;
    int best = -1;
    float bestScore = Float.MAX_VALUE, currentScore = Float.NaN;
    for (int s = 0; s < SECTORS; s++) {
      float px, pz;
      if (room.secNearest[s] >= 0) {
        int c = room.secNearest[s];
        px = g.cellX(c);
        pz = g.cellZ(c);
      } else if (room.secWall[s] == 0 && seesRoom) {
        float b = RoomModel.sectorBearing(s);
        px = room.centreX + GuidanceConfig.UNSEEN_RADIUS * (float) Math.sin(b);
        pz = room.centreZ - GuidanceConfig.UNSEEN_RADIUS * (float) Math.cos(b);
      } else {
        continue;
      }
      float dx = px - camX, dz = pz - camZ;
      float d = (float) Math.sqrt(dx * dx + dz * dz);
      float sc = score(d, behind(RoomModel.sectorBearing(s), camBearing, loopDir), s == targetSector);
      if (s == targetSector) currentScore = sc;
      if (sc < bestScore) {
        bestScore = sc;
        best = s;
      }
    }
    if (best < 0) {
      targetSector = -1;
      targetX = targetZ = Float.NaN;
      hasArrow = false;
      return new GuidanceHint(GuidanceHint.Kind.START, "Walk slowly along a wall, about 1 m from it", Float.NaN, -1);
    }
    if (shouldSwitch(best, bestScore, currentScore, now)) {
      targetSector = best;
      hasArrow = false;                                     // new target: do not smooth from the old arrow
    }
    int s = targetSector;
    boolean wall = room.secNearest[s] >= 0;
    float wx, wz;
    if (wall) {
      wx = g.cellX(room.secNearest[s]);
      wz = g.cellZ(room.secNearest[s]);
    } else {
      float b = RoomModel.sectorBearing(s);
      wx = room.centreX + GuidanceConfig.UNSEEN_RADIUS * (float) Math.sin(b);
      wz = room.centreZ - GuidanceConfig.UNSEEN_RADIUS * (float) Math.cos(b);
    }
    float dx = wx - camX, dz = wz - camZ;
    float dist = (float) Math.sqrt(dx * dx + dz * dz);
    float relWall = Angles.wrap(Angles.bearing(dx, dz) - heading);

    if (!wall) {
      targetX = wx;
      targetZ = wz;
      float rel = smooth(relWall);
      return new GuidanceHint(GuidanceHint.Kind.TURN_TO_UNSEEN, unseenText(rel), Angles.deg(rel), s);
    }
    if (dist < GuidanceConfig.FOLLOW_DIST && Math.abs(Angles.deg(relWall)) < GuidanceConfig.FOLLOW_FACING_DEG) {
      // close and facing it: walk along the wall in the loop direction (tangent around the centre)
      targetX = wx;
      targetZ = wz;
      int dir = loopDir == 0 ? 1 : loopDir;
      float tangent = camBearing + dir * Angles.PI / 2f;
      float rel = smooth(Angles.wrap(tangent - heading));
      return new GuidanceHint(GuidanceHint.Kind.FOLLOW_WALL, "Keep walking along this wall", Angles.deg(rel), s);
    }
    // walk to a point STANDOFF in front of the wall (toward the centre), not into it
    float cx = room.centreX - wx, cz = room.centreZ - wz;
    float cl = (float) Math.sqrt(cx * cx + cz * cz);
    float px = wx, pz = wz;
    if (cl > 1e-3f) {
      float k = Math.min(GuidanceConfig.STANDOFF, cl) / cl;
      px = wx + cx * k;
      pz = wz + cz * k;
    }
    targetX = px;
    targetZ = pz;
    float rel = smooth(Angles.wrap(Angles.bearing(px - camX, pz - camZ) - heading));
    return new GuidanceHint(GuidanceHint.Kind.WALK_TO_TARGET, walkText(rel, dist), Angles.deg(rel), s);
  }

  /** EMA on the arrow's unit vector, so it does not jump between ticks. */
  private float smooth(float rel) {
    float vx = (float) Math.cos(rel), vy = (float) Math.sin(rel);
    if (hasArrow) {
      float a = GuidanceConfig.ARROW_EMA;
      arrowVx = a * vx + (1 - a) * arrowVx;
      arrowVy = a * vy + (1 - a) * arrowVy;
    } else {
      arrowVx = vx;
      arrowVy = vy;
      hasArrow = true;
    }
    return (float) Math.atan2(arrowVy, arrowVx);
  }

  /** "on your left" / "on your right" / "ahead" / "behind you" from a relative angle (rad). */
  static String side(float rel) {
    float d = Angles.deg(rel);
    if (Math.abs(d) <= GuidanceConfig.AHEAD_DEG) return "ahead";
    if (Math.abs(d) > GuidanceConfig.TURN_AROUND_DEG) return "behind you";
    return d < 0 ? "on your left" : "on your right";
  }

  static String walkText(float rel, float dist) {
    String s = side(rel);
    if (s.equals("behind you")) return "Turn around: walk to the wall behind you · " + distance(dist);
    return "Walk to the wall " + s + " · " + distance(dist);
  }

  static String unseenText(float rel) {
    String s = side(rel);
    if (s.equals("behind you")) return "Turn around: that part of the room is not recorded yet";
    if (s.equals("ahead")) return "Look ahead: that part of the room is not recorded yet";
    return "Look " + (s.equals("on your left") ? "left" : "right") + ": that part of the room is not recorded yet";
  }

  /** Distance rounded to 0.5 m, so the text does not change every tick. */
  static String distance(float d) {
    float r = Math.round(d / GuidanceConfig.DIST_ROUND) * GuidanceConfig.DIST_ROUND;
    if (r < GuidanceConfig.DIST_ROUND) r = GuidanceConfig.DIST_ROUND;
    if (Math.abs(r - Math.round(r)) < 1e-3f) return String.format(Locale.US, "%d m", Math.round(r));
    return String.format(Locale.US, "%.1f m", r);
  }
}
