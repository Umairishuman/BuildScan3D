# Live capture guidance ("pathfinding") in the app: plan

Status: designed 2026-11-30 (Track D step 1); **planner logic and tests built 2026-11-30 (step 2)**, on-screen UI not
yet (step 3). Decisions: **D-107** (supersedes D-106), **D-113** (Umair's answers to section 11: spin warning only
until the loop is closed, green dots at >= 3 directions, minimal core only before the freeze, scan #2 pose trace
allowed as a test fixture). Branch: `feature/app-pathfinding`. Related: COMPLETION_PLAN.md row 1.15 (a) – (e),
STATUS §7.7 / §7.8 (capture protocol), D-064 (light theme), D-111 (upload token ships in the same app release).

Nothing in this file is measured on a phone. Every threshold is an **initial value to tune** and every cost is an
**estimate**; both are marked where they appear. Where the code departs from this design, section 12 says so.

---

## 1. What the person has to be told, and what we have today

From the recordings (D-107): walking along the walls works better than standing still and turning, and the person
cannot tell which parts of the room are not recorded yet. While recording, the screen has to answer:

1. **Where to walk next**: an arrow and a short text toward the nearest under-covered wall area; prefer a loop along
   the walls; warn when the person stands in one place and spins.
2. **How to tilt**: "Tilt up, the ceiling is not covered" / "Tilt down, the floor" / "Hold level".
3. **What is left**: a small top-down mini-map (room outline, path walked, covered / uncovered wall), the % of the
   room covered from at least 3 directions, and a clear "room done" state.

Plus: a quality card instead of the bare good / bad banner, and an end-of-recording summary card.

### 1.1 What the code already gives us (read 2026-11-30)

| Piece | Where | What it provides | Thread |
|---|---|---|---|
| Voxel map | `CoverageMap.java` | `HashMap<Long,int[]>`: 10 cm voxel → `{directionMask, hits}`. Mask = 16 bits, bit `azBin*2 + elBin`; `azBin` = 8 bins of the voxel→camera ray azimuth, `elBin` = 1 when the camera is > ~10° above the voxel (`dy/len > 0.17`), else 0 | `addDepth` on `CaptureLogger`'s `io` executor (5 Hz raw depth, 160×90, stride 3, confidence ≥ 128, 0.2 – 5 m) |
| Visible-voxel projection | `CoverageMap.project()` | dots for the GL overlay, red 1 dir / yellow 2 – 3 / green ≥ 4 | `coverageExec` (single thread), scheduled from `CaptureActivity.drawCoverage` every ≥ 200 ms, single-flight via `coverageBusy` |
| Quality | `QualityMonitor.update()` | `Level` GOOD / WARN / BAD + a free-text `message`; angular / linear speed EMA; predicted blur px; Laplacian texture; brightness; overexposure; ARCore tracking failure reason | GL thread, every frame (image stats every 5th frame) |
| "Coverage" text | `QualityMonitor.coverageText()` | ceiling ✓/✗, floor ✓/✗, yaw directions n/8, **from where the phone faces only** (spinning on one spot scores 8/8: COMPLETION_PLAN 1.15 (a)) | GL thread |
| Banner | `CaptureActivity.updateQuality()` → `tv_quality` | coloured `TextView`, refreshed at ~5 Hz on the UI thread; vibration on BAD | UI thread |
| End dialog | `CaptureActivity.stopRecording()` | `AlertDialog` with `verdict()` + `summary()` + `coverageMap.summary()` as one block of text | UI thread |
| Planes | `Config.PlaneFindingMode.HORIZONTAL_AND_VERTICAL` | enabled, but no code reads planes while recording (only the sample's `PlaneRenderer` when not recording) | — |

Two facts that shape the design:

- **The voxel direction mask already measures parallax, not facing.** A voxel's bins come from the voxel→camera ray,
  so a person who spins on one spot gives every voxel one azimuth bin (two at a bin edge). Counting "≥ 3 azimuth bins
  per wall column" is therefore the right coverage measure for 1.15 (a); it rewards walking and not turning. No new
  data has to be collected.
- **The elevation bit does not say "ceiling covered".** Ceiling voxels are always seen from below (`elBin = 0`) and
  floor voxels from above (`elBin = 1`). Ceiling / floor coverage must come from *where* voxels are (height bands) and
  from where the camera looked (pitch + footprint), not from the elevation bit.

---

## 2. Scope: minimal core vs nice-to-have

Feature freeze is **2026-12-03 evening**; the app is built by CI only (no Android SDK on this PC) and can be tested
only on Umair's phone. Hence the split:

| # | Item | Core (must ship) | Nice-to-have (only if time is left) |
|---|---|---|---|
| G1 | Floor grid from the voxels, floor / ceiling height, wall columns | ✓ | line fitting into straight wall segments |
| G2 | Coverage % (wall columns seen from ≥ 3 azimuth bins) + "room done" | ✓ | per-height-band check ("pass this wall again at knee height") |
| G3 | Spin detector ("Walk, don't spin") with hysteresis | ✓ | — |
| G4 | Target choice: nearest under-covered wall area, loop preference, stickiness | ✓ (straight-line distance) | BFS walking distance on the floor grid around furniture |
| G5 | Arrow + one-line hint on the capture screen | ✓ (2-D arrow, UI thread) | ground arrow drawn in AR (would touch the GL thread: not planned) |
| G6 | Tilt hint (up / down / level) from ceiling / floor footprints + pitch | ✓ | roll warning ("hold the phone straight") |
| G7 | Mini-map (outline, path, covered / uncovered wall, target, camera) | ✓ simple version | auto-align to the main wall direction, tap to enlarge |
| G8 | Quality card (icon, reason, fix) with rate limiting | ✓ | own vector icons per reason (core uses one coloured shape + text) |
| G9 | End-of-recording summary card | ✓ | mini-map image in the card; "still missing: Continue / Stop anyway" before Stop (1.15 (e)) |
| G10 | JUnit tests + `testDebugUnitTest` in CI | ✓ | offline replay of a recorded scan through the planner (§9.1) |
| G11 | `guidance.csv` log per recording (hint, coverage %, planner ms) | — | ✓ (needs a server field to be uploaded, §7) |

If time runs short, cut in this order: G7 nice parts → G9 mini-map → G6 "hold level" → G7 entirely (keep the %).
G3 + G4 + G5 + G2 + G8 are the answer to D-107 and should not be cut.

---

## 3. Data structures (plain Java, package `com.buildscan3d.app.guidance`)

World frame = ARCore world: metres, **+Y up** (gravity-aligned), X / Z horizontal. The floor plane is X / Z.

### 3.1 `VoxelChange` feed (new, filled by `CoverageMap`)

`CoverageMap.addDepth()` already holds the lock while it updates voxels. It additionally appends one record per voxel
whose state changed in a way the planner cares about: the voxel is new, its mask gained a bit, or its `hits` reached
`MIN_HITS` (2, initial). Record = `long key, int mask, int hits` in three parallel growable arrays (no objects).

- `CoverageMap.drainChanges(VoxelSink sink)`: under the lock, hands every record to `sink.accept(key, mask, hits)` and
  empties the buffer. `VoxelSink` is a one-method interface in the `guidance` package.
- Bounded: if the buffer passes 50 000 records (planner stalled), it is dropped and `needsResync` is set; the next
  drain then walks the whole map once (`sink.accept` for every voxel). Initial value.
- `clear()` also clears the buffer and sets `needsResync`.
- The key encoding (`(x+32768)<<32 | (y+32768)<<16 | (z+32768)`, 10 cm) moves into a pure helper
  `guidance.VoxelKey` (`pack`, `x`, `y`, `z`, `centre`) so tests and `CoverageMap` share it.

### 3.2 `FloorGrid`

Fixed 2-D grid on the floor plane, **20 cm cells, 128 × 128** (25.6 m × 25.6 m) centred on the camera position at
the start of the recording; anything outside is ignored (a known limit for large halls, §10). Struct-of-arrays, all
allocated once (≈ 16 384 cells):

| Field | Type | Meaning |
|---|---|---|
| `levels[c]` | `short[64]`, lazily allocated per column | OR of the voxel masks per 10 cm height level, levels from `y0 − 2.4 m` to `y0 + 4.0 m` (`y0` = start camera height) |
| `levelCount[64]` | `int` | how many columns have each level occupied (for the floor / ceiling estimate) |
| `dirty[c]` | `boolean` + an int list | columns touched since the last tick |
| `kind[c]` | `byte` | `UNKNOWN`, `FLOOR`, `WALL`, `WALL_COVERED` (derived each tick for dirty columns) |
| `azMask[c]` | `byte` | the 8 azimuth bins seen in the wall band of the column (elevation bits folded) |
| `visited[c]` | `byte` | camera was above this cell (path, saturating count) |
| `ceilSeen[c]`, `floorSeen[c]` | `byte` | footprint hits while the camera looked up / down (§4.6), saturating |

Memory (estimate): fixed arrays ≈ 16 384 × ~6 B ≈ 100 KB; lazily allocated `levels` ≈ 128 B per occupied column,
≈ 2 000 columns for a 5 × 5 m room ≈ 256 KB.

### 3.3 `RoomModel` (derived each tick)

`floorY`, `ceilY` (or `NaN`), `centre` (x, z), bounding box of wall columns, 16 `Sector`s around `centre`
(22.5° each) with `wallCells`, `coveredCells`, `nearestUncovered` (cell index), `coveragePct`, `ceilingPct`,
`floorPct`, `loopSectorsVisited`, `done`.

### 3.4 `PoseSample` ring and `SpinDetector`

Ring of the last 30 samples (6 s at 5 Hz): `t` (s), position (x, y, z), heading (rad, from the display-oriented
forward vector projected on the floor), pitch (deg). `SpinDetector` reads it; state `NORMAL` / `SPINNING`.

### 3.5 `GuidanceHint` and `GuidanceState` (output, immutable)

```
enum HintKind { NONE, TRACKING_PAUSED, FIX_QUALITY, SPIN, WALK_TO_TARGET, FOLLOW_WALL, TURN_TO_UNSEEN,
                TILT_UP, TILT_DOWN, HOLD_LEVEL, ROOM_DONE }

final class GuidanceHint { HintKind kind; int priority; String text; float arrowDeg /* NaN = no arrow */;
                           int targetId /* cell or sector, for stickiness */; }

final class GuidanceState {             // one per tick, handed to the UI thread
  GuidanceHint main;                    // walk / spin / done
  GuidanceHint tilt;                    // second line, may be NONE
  int coveragePct, ceilingPct, floorPct; boolean roomDone;
  MiniMap map;                          // snapshot for the mini-map view
}

final class MiniMap {                   // compact copy, no references into the planner
  int w, h; float originX, originZ, cell; byte[] kinds;  // cropped to the room bbox + 1 m
  float[] path;                         // x,z polyline, decimated to ≤ 200 points
  float camX, camZ, camHeadingRad; float targetX = NaN, targetZ = NaN;
}
```

### 3.6 `QualityReason` and `QualityFeedback`

```
enum QualityReason { OK, TRACKING_STARTING, TRACKING_LOST_DARK, TRACKING_LOST_FAST, TRACKING_LOST_PLAIN,
                     TRACKING_LOST_OTHER, TRACKING_ERROR, MOTION_BLUR, IMAGE_BLURRY, LOW_TEXTURE,
                     TOO_DARK, TOO_BRIGHT }
```

Each value has a severity (GOOD / WARN / BAD, set by `QualityMonitor` as today), a short **reason** text and a **fix**
text, kept in one table in `QualityReason`:

| Reason | Card title | Fix line |
|---|---|---|
| `TRACKING_LOST_*` | Tracking lost (too dark / moving too fast / plain surface) | Move slowly back to an area you already recorded |
| `TRACKING_STARTING` | Starting tracking | Move the phone slowly |
| `MOTION_BLUR` | Moving too fast | Slow down (dim light makes it worse) |
| `IMAGE_BLURRY` | Image blurry | Hold the phone steady |
| `LOW_TEXTURE` | Plain surface | Keep a corner, edge or object in view |
| `TOO_DARK` | Too dark | Turn on more light |
| `TOO_BRIGHT` | Too bright | Avoid pointing at windows or lamps |
| `OK` | Good | Keep going |

`QualityFeedback` (pure) turns the per-frame stream into what the card shows (rate limiting, §4.9).

---

## 4. Algorithm (one planner tick, on `coverageExec`, ~5 Hz)

Input per tick: `nowS`, camera position, display-oriented forward vector (from the `viewMatrix` the GL thread already
computes, cloned into the task together with the MVP that is cloned today), whether tracking is on, and the latest
`QualityReason` severity (a volatile field written by `updateQuality`).

```
tick():
  1. drain CoverageMap changes → FloorGrid.apply(key, mask, hits)       (only hits >= MIN_HITS count)
  2. pose ring push; visited[cell(cam)]++
  3. every 1 s (every 5th tick): re-estimate floorY / ceilY (§4.1); if it moved >= 10 cm mark all columns dirty
  4. reclassify dirty columns (§4.2); update footprints (§4.6)
  5. sectors + coverage % + room-done (§4.3, §4.7)
  6. spin detector (§4.4); target choice (§4.5); tilt advice (§4.6)
  7. HintArbiter picks main + tilt hint with rate limiting (§4.9) → GuidanceState → UI thread
```

### 4.1 Floor and ceiling height

`levelCount[L]` counts columns with level `L` occupied. Floors and ceilings are large horizontal surfaces, so they show
as peaks.

- `floorY` = centre of the lowest level `L` below `camY − 0.6 m` whose count ≥ max(20, 0.3 × the largest count below
  `camY − 0.6 m`). Fallback before that exists: `y0 − 1.4 m` (typical phone height; an assumption).
- `ceilY` = same from the top, above `camY + 0.3 m`; fallback `NaN` (unknown) → footprints use `floorY + 2.6 m`.
- Smoothed: a new estimate replaces the old one only when it differs by ≥ 10 cm on two consecutive estimates.

All numbers are initial values. ARCore horizontal planes would be a second source, but reading them means a
`session.getAllTrackables()` call on the GL thread, so not in the core.

### 4.2 Wall columns (room outline) from the voxels

For each dirty column, with `fy = floorY`:

- **wall band** = levels in `[fy + 0.3 m, fy + 2.0 m]`. The column is `WALL` when ≥ 4 levels (≥ 40 cm of vertical
  extent) of the band are occupied. Tables (a thin horizontal top) are not walls; cupboards and tall furniture are,
  which is fine: they need the same coverage. (Initial values.)
- `azMask[c]` = OR over the band's levels of the 8 azimuth bits (fold `bit azBin*2` and `azBin*2+1`).
- `WALL_COVERED` when `popcount(azMask) ≥ MIN_DIRS` (**3**, as asked; the GL dots still use ≥ 4 for green, see §11).
- `FLOOR` when a level within ±10 cm of `fy` is occupied and the column is not a wall.

A single noisy voxel cannot make a wall (needs 4 levels and `hits ≥ 2` per voxel). Straight-line fitting of wall
segments is nice-to-have; the core treats every wall column as a piece of wall, grouped by sector for text and %.

### 4.3 Sectors, room centre and coverage %

- `centre` = middle of the wall columns' bounding box once there are ≥ 20 wall columns, else the start position.
  Smoothed (moves at most 10 cm per tick) so sectors do not jump.
- 16 sectors of 22.5° around `centre`. Per sector: `wallCells`, `coveredCells`, nearest uncovered wall column.
- **Coverage %** = `100 × Σ_sectors covered_s / (Σ_sectors wall_s + missing)`, where `missing` = for every sector
  with **no** wall columns, the mean `wall_s` of the non-empty sectors. This stops one well-covered wall from reading
  100 % at the start: sectors never looked at count as uncovered. (Initial rule; doors and windows without depth make
  a sector look empty, which is why "done" does not require 100 %.)
- `ceilingPct` / `floorPct` = interior cells with `ceilSeen` / `floorSeen` ÷ interior cells, where interior = columns
  inside the wall bounding box that are not `WALL` (an approximation for non-convex rooms, §10).

### 4.4 Spin detection ("Walk, don't spin")

Over a window of the last **3 s** of pose samples (initial):

- `turn` = sum of |Δheading| (unwrapped), `disp` = max horizontal distance of any sample from the window's first.
- **Enter `SPINNING`** when `turn > 90°` and `disp < 0.3 m` (COMPLETION_PLAN 1.15 (b) numbers; initial values).
- **Leave `SPINNING`** only when, over the last 2 s, `disp > 0.5 m` **or** the turn rate stays below 20°/s. The gap
  between 0.3 m and 0.5 m is the hysteresis that keeps the hint from flickering.
- Slow panning while standing (e.g. 30° in 3 s to film one wall) is not a spin.
- **Protocol conflict:** STATUS §7.8 asks for "360° turns from 2 – 3 points in the middle of the room" after the
  perimeter loops. Proposal: the spin warning is shown only **until the loop is closed** (§4.7 criterion L); after
  that, a turn in the middle of the room is allowed and gets no warning. Umair to confirm (§11).

### 4.5 Target choice (where to walk next) and loop preference

Candidates: every sector with uncovered wall columns (target = its nearest uncovered column to the camera) and every
sector with no wall columns at all (target = a point 1.5 m from `centre` in the sector's direction, hint
`TURN_TO_UNSEEN`).

Score (lower is better), initial weights:

```
score = dist(cam, target)                       // metres, straight line (core); BFS on FloorGrid (nice-to-have)
      + 1.5 × (target is behind the walking direction around the centre ? 1 : 0)   // loop preference
      − 0.5 × (target sector == current target sector ? 1 : 0)                      // stickiness
```

- **Walking direction around the room** = sign of the camera's bearing change around `centre` over the last ~2 m
  walked (clockwise or counter-clockwise); unset until then. "Behind" = sector bearing on the other side of the
  camera's bearing. This makes the person continue the loop along the walls instead of zig-zagging back.
- **Standoff:** the walk point is the wall column moved 1.2 m toward `centre` (raw depth reaches 5 m, but parallax
  and depth confidence are better closer). When the camera is already within 2 m of the target column and facing it
  within 60°, the hint is `FOLLOW_WALL` ("Keep walking along this wall") with the arrow along the wall in the loop
  direction, not into it.
- **Switching target** (hysteresis): keep the current target until it becomes covered, or another candidate's score
  is ≥ 30 % lower for 2 s (10 ticks). Initial values.
- **Arrow angle** = target bearing − camera heading, wrapped to ±180°, smoothed (EMA on the unit vector, α = 0.5).
  |angle| > 135° → text "Turn around: …". Heading comes from the **display-oriented** forward vector (the view
  matrix), so the arrow is right in portrait and landscape (the activity is `screenOrientation="locked"`). When the
  phone points steeply up or down (|pitch| > 70°), the floor-projected forward vector degenerates; use the screen-up
  axis projected on the floor instead.

Texts (short, one line, the side words follow the arrow): "Walk to the wall on your left · 2.1 m", "Keep walking
along this wall", "Turn around: the wall behind you is not recorded", "Look to your right: not recorded yet".

### 4.6 Tilt advice (up / down / level)

Footprints: on each tick with tracking, if pitch > 30°, intersect the forward ray with `y = ceilY` (or the fallback)
and mark `ceilSeen` for cells within radius `r = clamp(0.35 × distance, 0.3, 1.5) m` of the hit; same for
`floorSeen` with `y = floorY` when pitch < −30°. Columns with ceiling / floor voxels count as seen too. (Initial
values. Footprints are needed because plain ceilings give little confident raw depth, §10.)

Rules, in order, evaluated for the **neighbourhood** = interior cells within 2.5 m of the camera:

1. pitch > 60° or < −60° for more than 4 s **and** that surface is ≥ 80 % seen in the neighbourhood →
   `HOLD_LEVEL` "Hold level: this part of the ceiling / floor is done".
2. ceiling seen < 50 % in the neighbourhood and pitch < 20° → `TILT_UP` "Tilt up: the ceiling here is not covered".
3. floor seen < 50 % in the neighbourhood and pitch > −20° → `TILT_DOWN` "Tilt down: the floor here is not covered".
4. otherwise `NONE`.

The tilt hint is the **second line** under the walk hint, not a competitor: the person walks along the wall and
tilts the phone as they go (this matches the protocol's loop 2 "at knee height tilted up"). It is held back for the
first 15 s of a recording so the start is not a wall of instructions.

### 4.7 "Room done"

All of these, checked once per second (initial values):

- **C** coverage % ≥ 75;
- **L** loop closed: the camera has stood in ≥ 12 of the 16 sectors (visited path bearings around `centre`);
- **U** ceilingPct ≥ 60 and floorPct ≥ 60;
- **T** recording ≥ 60 s and ≥ 70 % of tracked frames not BAD (from `QualityMonitor`'s counters).

Once reached, `done` stays on (coverage cannot go down). The screen then shows a green "Room done: you can stop
(or keep filling the red parts)" and a short vibration once. Nothing stops automatically.

### 4.8 Main-hint priority

| Priority | Kind | When |
|---|---|---|
| 1 | `TRACKING_PAUSED` | tracking lost: walk arrow hidden, the quality card carries the message |
| 2 | `FIX_QUALITY` | quality BAD: walk text dimmed to "Fix the image first", arrow hidden |
| 3 | `SPIN` | `SpinDetector` = `SPINNING` (and loop not yet closed): "Walk, don't spin: take a few steps along the wall" |
| 4 | `ROOM_DONE` | §4.7 |
| 5 | `WALK_TO_TARGET` / `FOLLOW_WALL` / `TURN_TO_UNSEEN` | §4.5 |

### 4.9 Rate limiting and hysteresis (`HintArbiter`, `QualityFeedback`)

Both use the same small debouncer (pure, time passed in, so tests need no clock):

- a **new** message must be the winner for **3 consecutive ticks** (~0.6 s) before it is shown;
- a shown message stays at least **2 s**, unless the new one has a **higher** priority / severity (then it shows
  after its 3 ticks, BAD quality after 2);
- going to a **better** state (BAD → WARN → GOOD) needs the better state to hold **1.5 s**;
- an update of the **same** hint kind and target (e.g. the distance changing from 2.1 m to 1.8 m) changes the text in
  place and does not reset the timers; distances are rounded to 0.5 m so they do not tick constantly.

All four numbers are initial values. The arrow itself updates every tick (rotated with a 150 ms animation on the UI
thread), only its text is debounced.

---

## 5. Cost per tick (estimate, not measured)

| Step | Work | Estimate |
|---|---|---|
| Drain changes | ≤ one depth map per tick: 160 × 90 at stride 3 = 1 620 samples, so ≤ 1 620 change records, usually far fewer (most samples hit an existing voxel without a new bit) | ≤ 1 620 array writes + column OR |
| Re-classify dirty columns | ≤ a few hundred columns × 64 levels | ~10⁴ simple ops |
| Floor / ceiling estimate | 64 levels, once per second | negligible |
| Footprint | ≤ ~150 cells (r = 1.5 m at 20 cm) | negligible |
| Sectors, %, target | loop over occupied columns (~2 000 in a 5 × 5 m room, estimate) | ~10⁴ ops |
| Mini-map snapshot | copy the bbox crop (≤ ~60 × 60 bytes) + path (≤ 200 points) | small allocation per tick |

Total: on the order of 10⁴ – 10⁵ simple operations, estimated at ~1 – 3 ms per tick on a mid-range phone. For
comparison, the existing `project()` on the same executor already iterates the **whole** voxel map every tick (voxel
count not measured either). The planner runs right after `project()` in the same task, so it adds no new thread and
nothing on the GL thread: the only GL-thread change is cloning the 16-float view matrix next to the MVP clone that
already happens. **To measure:** the planner times itself (`plannerMs`), shown in a debug line and, if G11 is built,
written to `guidance.csv`.

---

## 6. UI mock (portrait; light theme, D-064 colours from `res/values/colors.xml`)

```
┌──────────────────────────────────────┐
│ [logo]      1920x1080 @ 30 FPS    [⋮]│
│ ┌──────────────────────────────────┐ │   quality card: white bs_card, 4 dp left
│ │ ●  Moving too fast               │ │   accent in bs_good / bs_warn / bs_bad,
│ │    Slow down                     │ │   title bs_text, fix bs_text_secondary.
│ └──────────────────────────────────┘ │   GOOD collapses to a small "● Good" pill.
│                            ┌───────┐ │
│                            │▓▓▓▓▓▓▓│ │   mini-map card, 120 dp (§6.1)
│     (camera image with     │▓  ·· ▒│ │
│      red / yellow / green  │▓ ·  ▲▒│ │
│      coverage dots)        │▓▓▓▒▒▒▒│ │
│                            │ 64 %  │ │   coverage % under the map
│                            └───────┘ │
│                                      │
│ ┌──────────────────────────────────┐ │   guidance card (bs_card)
│ │  ↖   Walk to the wall on your    │ │   arrow 40 dp, bs_primary; rotates
│ │      left · 2 m                  │ │   main hint, bs_text, 16 sp
│ │      ⤒ Tilt up: ceiling here     │ │   tilt line, bs_text_secondary, 14 sp
│ └──────────────────────────────────┘ │
│                02:41                 │
│                 ( ● )                │   record button (unchanged)
└──────────────────────────────────────┘

Spin warning (replaces the walk text, card accent bs_warn):
│ │  [feet] Walk, don't spin: take a few steps along the wall │
Room done (card accent bs_good, one vibration):
│ │  [check] Room done · you can stop, or fill the red parts   │
```

([feet] and [check] stand for vector drawables; no emoji in the app text.)

### 6.1 Mini-map (top-down, 20 cm cells)

```
 ┌──────────────────────┐   legend (in the help sheet, not on screen)
 │ ███████▒▒▒▒▒▒        │   █ wall seen from ≥ 3 directions (bs_good)
 │ █     ·  ·  ▒        │   ▒ wall seen from 1 – 2 directions (bs_warn)
 │ █   ·      · ▒       │   ? sector not seen yet (dashed edge, bs_bad)
 │ █  ·   ▲     ▒ ?     │   · path walked (bs_primary, thin)
 │ █   ·  ·     ▒       │   ▲ you, pointing where the phone faces
 │ ████████▒▒▒  ◎       │   ◎ next target
 └──────────────────────┘
```

Room-fixed orientation (the start heading points up), scaled to fit the room's bounding box + 1 m. Heading-up was
rejected for the core: at 5 Hz it would rotate in jumps. Drawn by a new Android `MiniMapView` on the UI thread from
the `MiniMap` snapshot (`Canvas.drawRect` per cell, ≤ ~3 600 cells, plus one `Path`).

### 6.2 End-of-recording summary card (replaces the text `AlertDialog`)

```
┌──────────────────────────────────────┐
│  Room recorded              ✓ Ready  │   or "Record again?" in bs_bad when verdict() != null
│                                      │
│  Image quality   ███████████░░  82 % │   good frames % (QualityMonitor counters)
│  Room coverage   █████████░░░░  71 % │   ≥ 3 directions (§4.3)
│  Ceiling ✓   Floor ✓   Loop closed ✓ │
│                                      │
│  Not recorded well:                  │
│   • the wall to the right of where   │   uncovered sectors, named relative to the
│     you started                      │   start heading (front / right / back / left)
│   • the far-left corner              │
│                                      │
│  [ Upload & Process ]  Scans   Close │   same three actions as today
└──────────────────────────────────────┘
```

`verdict()` keeps its current role: if it returns a warning, it is the card's first line. The old text summary
(`QualityMonitor.summary()`, `CoverageMap.summary()`) stays available behind a "Details" link so nothing is lost.

---

## 7. Classes and files

### 7.1 New plain-Java classes (no `android.*`, no `com.google.ar.*`), `app/src/main/java/com/buildscan3d/app/guidance/`

| Class | Job |
|---|---|
| `VoxelKey` | pack / unpack voxel keys (moved out of `CoverageMap`, same encoding) |
| `VoxelSink` | `accept(long key, int mask, int hits)` |
| `FloorGrid` | §3.2: apply voxel changes, levels, dirty columns, classify columns, footprints, visited |
| `RoomModel` | §3.3 / §4.1 / §4.3 / §4.7: floor / ceiling estimate, centre, sectors, %, done |
| `SpinDetector` | §4.4 |
| `TargetChooser` | §4.5: candidates, score, loop direction, stickiness, arrow angle |
| `TiltAdvisor` | §4.6 |
| `Debouncer` | §4.9, generic over a message key + priority |
| `HintArbiter` | §4.8 / §4.9: picks main + tilt hint |
| `GuidanceHint`, `GuidanceState`, `MiniMap` | immutable outputs (§3.5) |
| `CoveragePlanner` | façade: `reset(x0, y0, z0, heading0)`, `tick(nowS, cam[3], fwd[3], up[3], tracking, severity, VoxelFeed)` → `GuidanceState`, `summary()` → `CaptureSummary` |
| `CaptureSummary` | numbers + uncovered-sector names for the end card |
| `QualityReason` | §3.6 enum + texts |
| `QualityFeedback` | §4.9 debounced card state from the per-frame reason stream |
| `GuidanceConfig` | every threshold and weight of §4 as named constants in one place (all initial values), plus `GUIDANCE_ENABLED` |

`VoxelFeed` is the one-method interface `CoveragePlanner` uses to drain changes (`CoverageMap` implements it), so
tests feed synthetic voxels without ARCore.

### 7.2 Existing files that change

| File | Change |
|---|---|
| `CoverageMap.java` | record changes in `addDepth` (§3.1), `implements VoxelFeed`, use `VoxelKey`; `project()` / `summary()` unchanged |
| `QualityMonitor.java` | each branch of `update()` also sets `r.reason` (a `QualityReason`); `message` kept (other code / logs); `trackingMessage()` maps to the enum; expose good-frame % for "room done" T and the card. `coverageText()` and the yaw / ceiling counters stay (no longer shown while recording) |
| `CaptureActivity.java` | own a `CoveragePlanner`; in the `coverageExec` task after `project()` call `planner.tick(...)` and post the `GuidanceState` to the UI thread; clone `viewMatrix` next to the MVP; `startRecording` → `planner.reset(...)`, `stopRecording` → summary card instead of the text dialog; `updateQuality` → `QualityFeedback` on the UI thread (already 5 Hz) and a volatile severity for the planner |
| `res/layout/activity_main.xml` | `tv_quality` → `include` of a new quality card; new guidance card (arrow + 2 lines) above the record button; mini-map card at the right; `tv_coverage` kept but `gone` |
| `res/values/colors.xml` | maybe soft tints (`bs_good_soft`, `bs_warn_soft`, `bs_bad_soft`) for card accents |
| `android/app/build.gradle` | `testImplementation 'junit:junit:4.13.2'` |
| `.github/workflows/ci.yml` | Android job: `./gradlew testDebugUnitTest` before the build step (a CI change: say so in the PR) |
| `android/CHANGELOG.md` | lines under "Unreleased" (D-068) |
| `MAP.md` §6 | rows for the new classes, views and layouts |

### 7.3 New Android-side files

`MiniMapView.java` (View), `res/layout/view_quality_card.xml`, `res/layout/view_guidance.xml`,
`res/layout/dialog_capture_summary.xml`, `res/drawable/ic_guide_arrow.xml`, `res/drawable/bg_hint_card.xml`
(nice-to-have: `ic_q_*.xml` icons per reason).

### 7.4 Not changed

`CaptureLogger` (the depth → `addDepth` path stays as it is), the GL renderer and shaders, the recording files the
server reads. `guidance.csv` (G11) would be a new file; `server/main.py` accepts only named upload fields, so it
would stay on the phone unless a field is added (server change, not in this PR).

---

## 8. Unit tests (`android/app/src/test/java/com/buildscan3d/app/guidance/`, JUnit 4)

Synthetic rooms are built by a test helper `SyntheticRoom` that emits voxel changes for a box room (walls, floor,
ceiling, optional table / cupboard) as seen from a list of camera positions, computing the masks with the same rule
as `CoverageMap.addDepth` (azimuth bin of the voxel→camera ray, elevation bit).

| Test class | Cases |
|---|---|
| `VoxelKeyTest` | pack / unpack round trip incl. negative coordinates; same keys as the current `CoverageMap.key()` |
| `FloorGridTest` | change lands in the right column and level; outside the grid ignored; `hits < 2` ignored; dirty list; resync rebuild equals incremental result |
| `RoomModelFloorTest` | box room 4 × 5 × 2.7 m: `floorY`, `ceilY` within 10 cm; walls only: floor falls back to `y0 − 1.4`; noise voxels do not move the estimate |
| `WallExtractionTest` | box room → wall columns form the perimeter, interior is `FLOOR`; 0.75 m table top is not a wall; 1.8 m cupboard is a wall |
| `CoverageTest` | walls seen from 1 direction → 0 %; from 3 → 100 %; half the walls → ~50 %; **spinning on one spot in the middle** (all voxels seen from one position) gives a low % (the 1.15 (a) regression); an unseen sector lowers the % |
| `SpinDetectorTest` | 180° in 2 s with 5 cm movement → SPINNING; 1 m walk while turning 90° → NORMAL; 30° slow pan in 3 s → NORMAL; hovering around 0.3 – 0.5 m does not flip back and forth; no warning after loop closed |
| `TargetChooserTest` | nearest uncovered wall chosen; equal distances ahead / behind → ahead in the walking direction; a 10 % better candidate does not switch, a 40 % better one switches after 2 s; covered target → next one; `FOLLOW_WALL` when close and facing |
| `ArrowAngleTest` | target to the left → −90°, right → +90°, behind → `|angle| > 135°` and "Turn around"; phone pitched 80° up uses the screen-up axis |
| `TiltAdvisorTest` | ceiling unseen nearby + level phone → `TILT_UP`; ceiling done, floor not → `TILT_DOWN`; 70° up for 5 s over a seen ceiling → `HOLD_LEVEL`; first 15 s → `NONE` |
| `RoomDoneTest` | all four criteria → done; loop not closed → not done; done stays on |
| `DebouncerTest` | A / B alternating every tick → A stays; higher priority pre-empts after its ticks; minimum show time; same-kind updates change text without resetting |
| `QualityFeedbackTest` | every `QualityReason` has a title and a fix; BAD shows after 2 ticks; WARN / GOOD alternating does not flicker; recovery needs 1.5 s |
| `CaptureSummaryTest` | numbers match the model; uncovered sectors named relative to the start heading |
| `NoAndroidImportsTest` | reads every `.java` file in `src/main/java/com/buildscan3d/app/guidance/` and fails on `import android.` or `import com.google.ar.` |

Optional: `PlannerCostTest` (30 000 synthetic voxels + 1 600 changes per tick, asserts a loose bound such as < 50 ms
on the CI JVM, only to catch an accidental O(n²); it says nothing about the phone).

---

## 9. Order of work (Track D steps 2 – 3)

1. `guidance/` classes + tests (step 2, planner logic). `CoverageMap` change feed. CI step. Commit per class.
2. `QualityReason` in `QualityMonitor` + `QualityFeedback` + quality card (step 3, UI).
3. Guidance card + arrow, then mini-map, then summary card (step 3).
4. CHANGELOG, MAP, push, CI green, then Umair's phone test (§10.2).

### 9.1 Offline replay (nice-to-have, but the only way to tune before the phone)

Every recording already has `depth/*.depth`, `depth/*.conf`, `depth/timestamps.csv`, `poses.csv` (pose + intrinsics)
and `meta.json`. A replay feeding them through `CoverageMap`'s back-projection and the planner at 5 Hz would print the
hints and % over time for recorded rooms, for example scan #2 (camera stayed within 0.8 × 0.7 m: should warn "spin"
and score low) and scan #6 (L-shaped, 7 walls: should approach "done"). This PC has no JDK on the `PATH` (checked
2026-11-30), so it would be a JUnit test reading a recording path from an environment variable, run by whoever has a
JDK (Tayyab's 2026-11-28 session compiled the app with JDK 17, STATUS "Last updated"), or a small Python port (risk: the two copies drift).
A trimmed pose trace from scan #2 as a test fixture would also let `SpinDetectorTest` use real motion; committing it
is Umair's call (it is recording data, though only a few hundred lines of text).

---

## 10. Risks, and what only the phone can tell

### 10.1 Risks

| Risk | Effect | Mitigation in the design |
|---|---|---|
| Plain walls / ceilings give little confident raw depth (confidence ≥ 128) | walls never turn "covered", ceiling never "seen" → nagging hints, "done" unreachable | footprints for ceiling / floor (§4.6); "done" at 75 %, not 100 %; thresholds tunable; worst case the person ignores the hint, nothing blocks recording |
| ARCore drift / re-anchoring (anchors.csv shows ~1 m / 28° jumps happened) | doubled walls, wrong targets | wall columns need 4 levels and `hits ≥ 2`; accepted for the core; a reset button is a nice-to-have |
| Non-convex rooms (scan #6 is L-shaped), open doors, corridors | sectors around one centre mis-assign walls; an open door looks like an unseen sector | targets are wall columns, not sectors; unseen sectors only give a soft "look to your right"; known limit, written in the help text |
| Rooms larger than 25.6 m | outside the grid | ignored beyond the grid; lecture halls are a known limit |
| Spin rule vs protocol's mid-room 360° turns | conflicting advice | no spin warning after the loop is closed (§4.4), Umair to confirm |
| Thresholds wrong for the phone (Infinix X6833B) | hints too eager or never shown | all thresholds in one `GuidanceConfig` class with constants; replay (§9.1) |
| Planner slower than estimated | coverage dots refresh less often (same executor, single-flight) | `plannerMs` measured; the planner can be ticked every 2nd task if needed |
| Person looks at the screen while walking | bumping into furniture | short texts, arrow readable at a glance; no sound; the help text says to look up from the phone |
| One PR with three features (D-107 + quality UI + D-111 token) and one phone test before the freeze | little time to fix what the phone test finds | core / nice split (§2); each part can be switched off by a constant (`GUIDANCE_ENABLED`) so a bad hint does not block the release |

### 10.2 Can only be tested on the phone

- Real tick time (`plannerMs`) and whether the dots still refresh at ~5 Hz; heat / battery over a 4 – 5 min recording.
- Whether the floor / ceiling estimate and the wall columns are right in a real room (raw depth noise, glass, mirrors).
- Arrow direction in the locked orientation, and whether "left / right" match what the person sees.
- Spin thresholds against real walking and turning; whether hints flicker.
- Readability of the cards and the mini-map while walking, in bright and dim rooms.
- The COMPLETION_PLAN 1.15 test: spinning on one spot shows the walk hint and does not score full coverage; a room
  recorded with the hints is marked READY by `buildscan check`; one room recorded with and one without guidance,
  compared on registered frames and the trained model (a pipeline run each).

---

## 11. Questions for Umair (scope of D-107)

1. **Mid-room 360° turns** (§7.8 protocol) vs the spin warning: OK to warn only until the perimeter loop is closed?
2. **"Covered" = ≥ 3 directions** (as asked) while the existing dots turn green at ≥ 4: change the dots to ≥ 3 so
   screen and % agree (recommended), or keep both?
3. **1.15 (e) "still missing: Continue / Stop anyway" before Stop** is listed as nice-to-have here; D-107 does not
   mention it. Keep it out unless time is left?
4. **`guidance.csv`** (G11) would need a new upload field on the server to reach the PC; worth it for the with /
   without guidance comparison, but it is a server change in a different track.
5. **Pose-trace fixture** from scan #2 in the tests (§9.1): allowed in git?

---

## 12. As built (Track D step 2, 2026-11-30) and where it departs from the design

Code: `android/app/src/main/java/com/buildscan3d/app/guidance/` (plain Java), hooks in `CoverageMap`,
`QualityMonitor`, `CaptureActivity`. Tests: `android/app/src/test/java/com/buildscan3d/app/guidance/`, run by the
Android CI job (`./gradlew testDebugUnitTest`). Scope per D-113: minimal core only (no "still missing" list before
Stop, no `guidance.csv`, no BFS distance, no line fitting, no offline replay tool). Not compiled or run on this PC
(no JDK / Android SDK); CI is the only compiler. Nothing tested on a phone.

| Topic | Design (above) | As built | Why / evidence |
|---|---|---|---|
| Spin rule | 3 s window, > 90°, < 0.3 m; leave after > 0.5 m or < 20°/s | **Two enter rules**: fast (3 s, > 90°, < 0.3 m) **or slow** (10 s, > 75°, < 0.5 m). Leave after > 0.6 m from where the spin started, or < 10° turned in 3 s; after leaving only samples from then on count | Replayed in Python on the recorded pose traces at 5 Hz: the design's rule **never fires**, not even on scan #2 (max 74° in any 3 s; scan #2 turned slowly, 704° in 97 s within ~1.1 × 1.3 m). With the as-built rules the warning is on 28 % of scan #2 (3 times), 0 % of scan #3, 7 % of scan #6 (4 times). Without the "only samples from then on" clause it switched on again right after ending (12 warnings on scan #2) |
| Covered column | `popcount(azMask) ≥ 3` | same | — |
| Coverage dots | red 1 / yellow 2–3 / green ≥ 4 of 16 bins | red 1 / yellow 2 / **green ≥ 3 of the 8 azimuth bins** (`VoxelKey.azimuthCount`) | D-113 (green at 3); azimuth bins so the dots and the % use the same measure |
| Stand-off | walk point 1.2 m from the wall | **0.8 m** | With 45° azimuth bins, "≥ 3 directions" needs > 90° of viewing angle on a surface. Synthetic 4 × 5 m box room, every voxel visible and confident, perimeter loop at d from the walls: d = 1.0 m → 57 %, 0.8 → 66 %, 0.7 → 70 %, 0.6 → 75 %, 0.5 → 78 % (Python check of the same rules; the 4 m walls stay at 2 bins when walked at 1 m) |
| Room done: coverage | ≥ 75 % | **≥ 65 %** | same simulation: 75 % needs a loop 0.6 m from the walls with perfect depth; real rooms (occlusion, plain walls) will score lower. **To tune on the phone** |
| Ceiling / floor in a column | seen when ceiling / floor voxels exist | same, plus footprints | — |
| "No walls yet" | not specified | hint kind `START`: "Walk slowly along a wall, about 1 m from it", no arrow | needed before the first walls are mapped |
| Quality reasons | 12 values | + `CAMERA_UNAVAILABLE` (QualityMonitor already had that case) | — |
| Quality card first state | — | the first message shows at once; later changes are rate-limited | nothing to flicker against at the start |
| Planner time base | `nowS` | `System.nanoTime()` since the activity was created, taken on the GL thread when the task is scheduled | — |
| GL-thread cost | clone of the view matrix | clone of the view matrix + one volatile read; `planner.tick` runs in the coverage task after `project()`, wrapped so an exception there cannot stop the coverage dots | — |

### 12.1 Tests (all JVM, synthetic data except the scan #2 trace)

`VoxelKeyTest` (key layout unchanged, direction bit same as before, azimuth fold), `FloorGridTest` (column / level,
noise and out-of-grid ignored, resync = incremental, footprint, visited), `RoomModelTest` (floor / ceiling within
10 cm, fallback, noise, walls vs table vs cupboard, coverage: loop ≥ 70 %, spin on one spot ≤ 5 %, half walked 25 –
60 %, unseen half < 60 %, formula, ceiling / floor %, loop sectors, room-done criteria and stickiness),
`SpinDetectorTest` (fast spin, slow turning, walking, slow pan, sway hysteresis, stop turning, loop closed),
`Scan2FixtureTest` (scan #2's path: warning on ≥ 15 % of ticks and ≥ 2 times; the path in a box room never reaches
"done" and shows the spin hint), `TargetChooserTest` (heading incl. steep pitch, side words, distances, score, behind,
loop direction, switch hysteresis, nearest wall + "turn around", follow the wall, covered target moves on, unseen
sectors, empty room), `TiltAdvisorTest`, `DebouncerTest`, `QualityFeedbackTest`, `CoveragePlannerTest` (loop walk →
room done after 60 s and not at 30 s, spin hint, bad quality / tracking lost first, walk hint with arrow and mini-map,
path bounded, summary names), `NoAndroidImportsTest`.

### 12.2 Capture-screen UI as built (Track D step 3, 2026-11-30) and where it departs from the mock-ups (§6)

Code: `CaptureActivity` (`showQualityCard`, `showGuidance`, `setGuidanceVisible`, `showSummaryCard`), `MiniMapView`,
layouts `view_quality_card.xml`, `view_guidance.xml`, `view_minimap.xml`, `dialog_capture_summary.xml`. Built by CI
only; nothing seen on a phone yet (sizes, colours over the camera image, readability while walking are untested).

| Topic | Mock-up (§6) | As built | Why |
|---|---|---|---|
| UI refresh | posted after each tick | the existing ~5 Hz quality refresh (`updateQuality`, `runOnUiThread`) also reads `guidanceLatest` and redraws the guidance; the mini-map / % only redraw when the planner produced a new state | one UI post per refresh, never faster than the tick; nothing new on the GL thread |
| Tracking lost | `TRACKING_PAUSED` from the planner | the planner is not ticked while tracking is lost (`drawCoverage` returns first), so the UI shows "Tracking paused: follow the card at the top" with a warning mark whenever the quality card's reason is a tracking one | otherwise the last arrow would stay on screen |
| Icons | `[feet]` for the spin warning, per-reason icons nice-to-have | arrow (`ic_guide_arrow`), tick (`ic_guide_check`, room done), one amber "!" mark (`ic_guide_alert`) for spin / fix quality / tracking; the quality card uses a round badge with "✓" or "!" in the severity colour | core scope (G8: one coloured shape + text) |
| Quality card | white card, 4 dp accent | as designed; GOOD shows only "✓ Good" (fix line hidden) | — |
| Mini-map | 120 dp, unseen sectors dashed red, legend in a help sheet | 128 dp; floor cells light blue, objects slate, walls amber / green, path, target ring, phone triangle; **no** dashed unseen sectors and **no** legend sheet; at least 4 m shown so the first steps are not drawn huge | core scope; the summary card names the unseen parts instead |
| Room done | card accent green, one vibration | same, and the % under the map becomes "Room done ✓" in green | — |
| Summary card | quality % from QualityMonitor counters | **image quality = % of frames not marked bad** (`QualityMonitor.notBadPct()`, all frames incl. tracking lost), coverage from `CoveragePlanner.summary()`; ceiling / floor shown as % (no ✓ threshold invented), loop closed yes / no; badge "Ready" (room done) / "Not complete" / "Check" (verdict); "Show details" opens the old text; buttons Upload & Process / Scans / Close | the planner's `goodPct` counts only tracked ticks; no thresholds for a ceiling / floor tick were measured |
| No mini-map image in the summary | nice-to-have (G9) | not built | scope |
