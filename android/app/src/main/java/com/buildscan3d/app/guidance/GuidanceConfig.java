package com.buildscan3d.app.guidance;

/**
 * Every threshold and weight of the live capture guidance (docs/progress/PATHFINDING_PLAN.md, D-107, D-113).
 *
 * All values are INITIAL values to tune on the phone. Only the spin values were checked against recorded walks
 * (the pose traces of scan #2, #3 and #6, see the plan section 4.4); nothing here was measured on a device.
 */
public final class GuidanceConfig {
  private GuidanceConfig() {}

  /** Master switch: false = the capture screen shows no guidance (a bad hint must not block a release). */
  public static final boolean GUIDANCE_ENABLED = true;

  // ---- voxels (must match CoverageMap) ----
  public static final float VOXEL = 0.10f;        // m
  /** A voxel counts for the planner once raw depth has hit it this often (one hit = often noise). */
  public static final int MIN_HITS = 2;
  /** A surface is "covered" when seen from at least this many of the 8 azimuth bins (also the green dots). */
  public static final int MIN_DIRS = 3;
  /** Change records kept for the planner before CoverageMap falls back to a full resync. */
  public static final int MAX_CHANGES = 50_000;

  // ---- floor grid ----
  public static final float CELL = 0.20f;         // m, floor-grid cell
  public static final int GRID = 128;             // cells per side (25.6 m)
  public static final int LEVELS = 64;            // 10 cm height levels per column
  public static final float LEVEL_H = 0.10f;      // m
  public static final float LEVELS_BELOW_START = 2.4f;  // level 0 starts this far below the start camera height

  // ---- floor / ceiling height ----
  public static final float FLOOR_FALLBACK_BELOW_START = 1.4f;  // typical phone height (assumption)
  public static final float CEIL_FALLBACK_ABOVE_FLOOR = 2.6f;
  public static final int PEAK_MIN_COLUMNS = 20;
  public static final float PEAK_FRACTION = 0.3f;
  public static final float FLOOR_BELOW_CAM = 0.6f;
  public static final float CEIL_ABOVE_CAM = 0.3f;
  public static final float HEIGHT_MOVE_MIN = 0.10f;  // a new estimate must differ this much, twice in a row
  public static final int HEIGHT_EVERY_TICKS = 5;     // ~1 s at 5 Hz

  // ---- wall columns ----
  public static final float WALL_BAND_LO = 0.3f;  // m above the floor
  public static final float WALL_BAND_HI = 2.0f;
  public static final int WALL_MIN_LEVELS = 4;    // >= 40 cm of vertical extent
  public static final float FLOOR_TOL = 0.10f;
  public static final float CEIL_TOL = 0.15f;

  // ---- sectors and room centre ----
  public static final int SECTORS = 16;
  public static final int CENTRE_MIN_WALLS = 20;
  public static final float CENTRE_MAX_STEP = 0.10f;   // m per tick
  public static final float LOOP_DEADZONE = 0.5f;      // path cells this close to the centre do not count for the loop

  // ---- spin ("walk, don't spin") ----
  // fast spin: COMPLETION_PLAN 1.15 (b). It never fired on the three recorded walks (max 74 deg in 3 s).
  public static final float SPIN_FAST_WINDOW_S = 3f;
  public static final float SPIN_FAST_TURN_DEG = 90f;
  public static final float SPIN_FAST_DISP_M = 0.3f;
  // slow turning on one spot: what scan #2 did (704 deg in 97 s within ~1.1 x 1.3 m). Replayed on the recorded pose
  // traces (5 Hz, with the exit rules below) the warning is on 28 % of scan #2 (3 times), 0 % of scan #3 and 7 % of
  // scan #6 (4 times) (plan section 4.4; scan #2's trace is the test fixture scan002_poses_5hz.csv).
  public static final float SPIN_SLOW_WINDOW_S = 10f;
  public static final float SPIN_SLOW_TURN_DEG = 75f;
  public static final float SPIN_SLOW_DISP_M = 0.5f;
  // leave the spin state after walking away from where it started, or after turning stops
  public static final float SPIN_EXIT_DISP_M = 0.6f;
  public static final float SPIN_EXIT_WINDOW_S = 3f;
  public static final float SPIN_EXIT_TURN_DEG = 10f;

  // ---- target choice ----
  public static final float BEHIND_PENALTY = 1.5f;     // m added to targets against the walking direction
  public static final float STICKY_BONUS = 0.5f;       // m taken off the current target
  public static final float SWITCH_GAIN = 0.30f;       // another target must score this much lower ...
  public static final float SWITCH_HOLD_S = 2f;        // ... for this long
  // m from the wall to walk to. The plan said 1.2 m; lowered because with 45-degree azimuth bins ">= 3 directions"
  // needs > 90 degrees of viewing angle on a surface: a synthetic 4 x 5 m room walked at 1.0 m from the walls scores
  // 57 % coverage, at 0.5 m 78 % (no occlusion, all depth confident; tests/CoverageTest).
  public static final float STANDOFF = 0.8f;
  public static final float FOLLOW_DIST = 2.0f;        // closer than this and facing the wall: "keep walking along"
  public static final float FOLLOW_FACING_DEG = 60f;
  public static final float TURN_AROUND_DEG = 135f;
  public static final float AHEAD_DEG = 30f;
  public static final float LOOP_DECIDE_WALK = 2.0f;   // m walked before the loop direction is (re)decided
  public static final float LOOP_DECIDE_MIN_DEG = 10f;
  public static final float UNSEEN_RADIUS = 1.5f;      // m from the centre for a "not seen yet" sector target
  public static final float ARROW_EMA = 0.5f;
  public static final float PITCH_DEGENERATE = 70f;    // beyond this the forward vector says little about heading

  // ---- tilt ----
  public static final float FOOTPRINT_PITCH = 30f;
  public static final float FOOTPRINT_SCALE = 0.35f;
  public static final float FOOTPRINT_MIN = 0.3f;
  public static final float FOOTPRINT_MAX = 1.5f;
  public static final float FOOTPRINT_MAX_RANGE = 8f;
  public static final float TILT_NEAR_R = 2.5f;
  public static final float TILT_LEVEL_PITCH = 20f;
  public static final float TILT_SEEN_FRAC = 0.5f;
  public static final float HOLD_PITCH = 60f;
  public static final float HOLD_S = 4f;
  public static final float HOLD_SEEN_FRAC = 0.8f;
  public static final float TILT_DELAY_S = 15f;

  // ---- room done ----
  // The plan said 75 %; 65 % because a perimeter loop at 0.6 m from the walls of the synthetic room scores 75 %
  // with perfect depth (see STANDOFF). Real rooms will score lower (occlusion, plain walls): tune on the phone.
  public static final int DONE_COVERAGE = 65;
  public static final int DONE_LOOP_SECTORS = 12;
  public static final int DONE_CEILING = 60;
  public static final int DONE_FLOOR = 60;
  public static final float DONE_MIN_S = 60f;
  public static final float DONE_MIN_OK = 0.7f;

  // ---- rate limiting ----
  public static final int ENTER_TICKS = 3;
  public static final int ENTER_TICKS_BAD = 2;
  public static final float MIN_SHOW_S = 2f;
  public static final float RECOVER_S = 1.5f;
  public static final float DIST_ROUND = 0.5f;

  // ---- mini-map ----
  public static final int PATH_MAX_POINTS = 200;
  public static final float PATH_MIN_STEP = 0.10f;
  public static final float MAP_MARGIN = 1.0f;
}
