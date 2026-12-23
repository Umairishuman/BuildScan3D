# Metric scale from known-size objects (object_scale.py), 2026-12-04

Work for Tayyab (agent). Branch `feature/robust-capture`. CPU only, about 10 - 40 s per model (most of it reading `splat.ply`).
Nothing in an existing script or model was changed; outputs of this evaluation are in the agent's scratch folder (not kept).

## Why

The scale of a model comes from ARCore (Sim3 of the SfM cameras to ARCore's), and `scale_check_metric.py` checks it from
six sources, five of which are ARCore seen differently (R-194). On 2026-12-04 the realme's ARCore was found to drift
against the gyroscope since about 2026-11-15, and on Infinix scan #8 the check gave -71.8 % (R-227b). When ARCore is
wrong, no source outside it is strong enough to say so. Objects of a standard size, which the semantics stage already
finds, do not depend on ARCore.

## Method (`src/arcore3dgs/object_scale.py`)

Input: a finished gs folder. It reads `semantic_refined/` (or `semantic_v10/`) `semantic.json`, `layout_refined/` (or
`layout/`) `layout.json` and, for the brick courses only, `splat.ply`.

- **Factor convention** as `scale_check_metric.py`: f = true size / model size (1.01: the model is 1 % too small); sigma is
  relative (of log f). Per instance f = prior / measured.
- **Candidates** come from the accepted AND the rejected fixtures in `semantic.json`, because semantic3d.py's rules are metric
  (a door must be 0.45 - 2 m wide): on scan #8 every door was rejected. The gates here do not use a size: views >= 6,
  >= 1000 Gaussians, height / width 1.6 - 3.6, bottom within -5 % to 15 % of its own top (reaches the floor), in the wall
  plane (into the room between -0.17 and +0.075 of its own height), not a fragment merged into a door, not a second copy of
  an accepted door.
- **Measurements**
  - `door_top`: P97 of the door's Gaussians above the floor (semantic.json "top"), raised by 0.75 % (TOP_BIAS: P99 / P97 of
    the door Gaussians, median of the 7 doors of newRoom `gs_v9final`, measured here from `labels.npy` + `splat.ply`: the
    head of a door is a dense band, P97 is 0.5 - 2 cm under it). Only where the layout found the floor.
  - `door_extent`: the door's own top - bottom, used instead when the floor was not seen (`floor_source` "not seen ...").
  - `door_width`: along its wall.
  - `brick_course`: per layout wall, the opaque Gaussians within 2 % of the room height of the wall plane (not the wall
    labels: on scan #8 they are almost empty); brightness against height, averaged spectra over chunks along the wall
    (a slightly tilted wall does not smear it), score A(f) + A(2f) + 0.5 A(3f) (bed joints are thin lines with strong
    harmonics), parabolic peak. A wall counts as brick if its dominant stripe is >= 8 x the spectrum's median and repeats
    22 - 55 times over the room height (scale-free: 22 - 55 courses of 0.084 m are 1.85 - 4.6 m). The class needs >= 2
    walls that agree.
  - Reported, not combined: `plate` (shortest side of a square-ish socket / switch plate seen in >= 10 frames) and
    `room_height` (plausibility only).
- **Combination.** Per class: outliers more than max(3 MAD, 10 %) from the median are dropped, mean of the logs, sigma =
  sqrt(prior_rel^2 + scatter^2 / n). The prior's error is NOT divided by n: the doors of one building are one size, so
  six doors are not six independent rulers. Classes: inverse-variance mean of the logs, sigma raised by the Birge ratio
  (as `scale_check_metric.combine`). The verdict uses the same wording and the 5 % limit (NFR6).

## Priors (real sizes, 1 sigma)

| Class | Prior | Rel. | Basis |
|---|---|---|---|
| door_top | 2.06 ± 0.055 m | 2.7 % | Interior door heads: UK 1981 mm (6'6") and 2040 mm metric leaves, US 2032 mm (6'8"), the common Pakistani 7 ft (2134 mm) frame; centre of 1.98 - 2.13 m, sigma = range / √12 plus ~2 cm for leaf top vs frame head in the mask. **Not checked against a Pakistani code** (general practice, no document in the repo). |
| door_extent | 1.90 ± 0.10 m | 5.3 % | door_top minus the bottom strip that is not labelled door (0.05 - 0.27 m in the four rooms with accepted doors: newRoom, roomAttemptSadness2, scan_009, scan_014). Derived from the same rooms it is evaluated on. |
| door_width | 0.90 ± 0.12 m | 13 % | Leaves 0.76 - 0.91 m (UK 762 / 838 mm, US 30 - 36 in, Pakistani 2'6" - 3') plus 0 - 0.15 m of frame in the mask. Broad on purpose; gets ~4 % of the weight. |
| brick_course | 0.084 ± 0.005 m | 6.0 % | Pakistani burnt clay brick, nominal 9 x 4½ x 3 in (76 mm high), kiln bricks often 70 - 73 mm; bed joints 8 - 13 mm: course 0.078 - 0.089 m. Not checked against a standard document. An English-format brick (65 + 10 mm) would be 11 % off. |
| plate (not combined) | 0.095 ± 0.020 m | 21 % | BS 1363 single plate 86 mm; Pakistani boards 3 - 4 in on the short side; the mask and 4 cm voxels add ~1 cm. |
| room_height (not combined) | 3.0 ± 0.4 m | 13 % | Pakistani rooms ~2.6 - 3.7 m (9 - 12 ft). Not a known size. |

## Results (2026-12-04)

`scale_check_metric` reference: from the model's `scale_check_metric.json`, from R-194 (`dataset/scale_r194/final.json`), or
run by this agent on 2026-12-04 (CPU, read-only, marked *). The newRoom scale is the only one checked by tape (R-194: one
6.700 m wall, SfM walls -0.21 %).

| Model | object_scale f ± sigma | classes (n) | scale_check f ± sigma, verdict | Difference | Agree within sigma? |
|---|---|---|---|---|---|
| newRoom `work_v9e2e_sfm/gs_v9final` | 1.0046 ± 2.7 % | door_top 1.009 (6), width 0.906 (6) | 0.9992 ± 0.57 %, ok (R-194) | +0.5 % | yes |
| newRoom `work_auto1_sfm/gs_auto1` | 1.0203 ± 2.9 % | door_top 1.026 (5), width 0.901 (4, +1 out) | 1.0017 ± 0.58 %, ok (R-194) | +1.9 % | yes |
| newRoom `work_auto7_sfm/gs_auto7` | 1.0057 ± 2.8 % | door_top 1.011 (4), width 0.893 (4) | 1.0016 ± 0.57 %, ok (*) | +0.4 % | yes |
| newRoom `work_auto5_sfm/gs_auto5` | none | no door instance (only a layout wall gap) | 1.0022 ± 0.58 %, ok (R-194) | - | not measured |
| roomAttemptSadness2 `work_v9pgsr8_sfm/gs_v9pgsr8` | 0.9918 ± 3.3 % | door_top 0.999 (1), width 0.858 (1) | 0.9938 ± 0.57 %, ok (R-194) | -0.2 % | yes |
| roomAttemptSadness2 `work_auto1_sfm/gs_auto1` | 0.9973 ± 3.5 % | door_top 1.005 (1), width 0.857 (1) | 0.9934 ± 0.57 %, ok (R-194) | +0.4 % | yes |
| scan_009 `work_auto11_sfm/gs_auto11` (R-222b) | 1.0330 ± 2.9 % | door_top 1.031 (3), width 1.070 (2, +1 out) | 1.0494 ± 3.65 %, unsure (json) | -1.6 % | yes |
| scan_009 `work_auto10_sfm/gs_auto10` (R-199) | 1.0961 ± 3.0 % "probably wrong" | door_top 1.096 (2), width 1.102 (2) | 1.0605 ± 5.07 %, unsure (*; depth + imu only) | +3.4 % | yes (0.6 sigma) |
| scan_009 `work_auto4_sfm/gs_auto4` (bad model, height 4.27 m) | 0.7606 ± 3.3 % "probably wrong" | door_top 0.764 (1) | 0.7199 ± 13.3 %, unsure (R-194) | +5.6 % | yes |
| scan_007 `work_q3_sfm/gs_q3` (brick, building site) | 1.0220 ± 6.0 % | brick_course 1.022 (4 walls: 0.0828 / 0.0820 / 0.0820 / 0.0820) | 0.9855 ± 1.40 %, ok (json) | +3.7 % | yes (0.6 sigma) |
| **scan_008 `work_q3_sfm/gs_q3` (brick, scale known wrong)** | **0.2890 ± 6.1 % "probably wrong"** | brick_course (2 walls: 0.2836 / 0.2980 model units) | **0.2820 ± 1.45 %, WRONG SCALE (json; points only)** | +2.5 % | **yes: flags it, and agrees on the size of the error** |
| scan_014 `work_q3_sfm/gs_q3` (ARCore unreliable, map bent) | 1.0730 ± 3.3 % | door_top 1.080 (1; the 1.29 m wide one fails the aspect gate) | 1.0134 ± 3.14 %, unsure (json) | +5.9 % | 1.3 combined sigma |
| scan_3028 `work_q3_sfm/gs_q3` | none | no door, no brick wall | 0.8398 ± 8.58 %, unsure (json) | - | not measured |

Readings:

1. **Where the scale is believed right (newRoom x 3, roomAttemptSadness2 x 2), the doors agree with scale_check to
   -0.2 ... +1.9 %**, all within one object_scale sigma (2.7 - 3.5 %). The doors there measure 2.04 - 2.06 m to their head
   (P97 + 0.75 %), near the prior's centre.
2. **Scan #8 is flagged by a source that does not use ARCore**: the brick courses are 0.28 - 0.30 model units apart; with
   0.084 m bricks the model is 3.46 x too large (f 0.289 ± 6.1 %), against scale_check's 0.282 (from ARCore's feature
   points alone). Two independent methods agree that the scan #8 model is about 3.5 x too large.
3. **Scan #7 (same kind of brick site, scale ok)**: courses 0.082 model units on all four walls, f 1.022 ± 6.0 % against
   0.9855: the bricks there are 0.0808 m per course if scale_check is right, inside the prior.
4. **scan_009**: object_scale sees the same 6 % difference between auto10 (R-199) and auto11 (R-222b) as their room
   heights (2.73 / 2.88 m), and calls auto10 ~10 % too small. Either R-199's scale is low or this house's doors are low
   (head 1.88 m in auto10's units); no tape on scan_009, so **not decided**. scale_check on auto10 (+6.1 % ± 5.1 %) points
   the same way.
5. **Plates are not usable yet**: shortest sides 0.045 - 0.137 model units in rooms of correct scale (factors 0.88 - 1.54);
   the 2D mask and the 4 cm voxel components dominate. They stay out of the combination.

## Limits

- Not checked by tape except through newRoom; the priors are general practice, **not verified against a Pakistani
  building code or brick standard**. A house with 2.3 m doors or English-format bricks gives a factor 10 % off, and every
  door of that house shares the error: the sigma says so (>= 2.7 % however many doors), but a house outside the prior is
  not detectable from inside.
- `door_extent` (floor not seen) has not been exercised on a real model with doors: scan #8 had no door that passed the
  gates (its door-like candidates are wall gaps, piles or planks). Its prior is derived from the same four rooms.
- Brick detection margin: on plastered rooms the dominant stripes repeat 12 - 21 or ~118 times, real brick walls 26 - 39
  times (scan #8 26 - 28, scan #7 39); the gate is 22 - 55. One plastered wall (newRoom auto7, wall 1) has a strong stripe
  repeating 19 times (prominence 66), close to the gate; the >= 2 agreeing walls rule is what keeps such a wall out.
  Tested on 2 brick rooms and 11 plastered models only.
- On scan #8 two of the four brick walls returned twice the course (0.54 / 0.58, sub-harmonic, prominence < 8) and were
  dropped; the result rests on two walls.
- Floor tiles were not tried (several common sizes, 0.3 / 0.4 / 0.6 m, make the factor ambiguous by 1.33 - 2x without
  another source).
- The gates and TOP_BIAS were set while looking at these same models ("tuned on the same data").

## How it would plug into scale_check_metric.py (later step, not done)

- Call: `object_scale.as_source(object_scale.check(gs_dir))` returns `dict(factor, sigma, n, classes)` or None
  (`check(model, use=COMBINE_DEFAULT, bricks=True)`). scale_check_metric.check() takes `--dataset/--work`; it needs a new
  optional `--model <gs dir>` to find the semantics (the semantics run after training, so the check would move after
  `sem3d2` in `run_full.sh`, or be run a second time there).
- Source name `objects`, `FLOOR["objects"] = 0.0` (its sigma already contains the prior). Weight = 1 / sigma^2 like the
  others: ~3 % against ~0.6 % for sound ARCore sources, so on a sound scan it gets ~3 - 5 % of the weight and changes
  nothing.
- It is NOT an ARCore source: the SYS_ARCORE term should be added only when an ARCore source is present
  (`if set(names) - {"imu", "objects"}:` instead of `if names != ["imu"]:`).
- More useful than averaging: a separate test in `verdict()`: if |log f_arcore - log f_objects| > 3 sqrt(s_a^2 + s_o^2), say
  "ARCore scale contradicted by objects" and fall back to the object factor (scan #8's case if its ARCore sources had
  looked consistent).
- `scan_quality.py` could show the object factor next to the "Sizes not verified" warning.

## Files

- `src/arcore3dgs/object_scale.py` (new, [experiment]); `tests/test_object_scale.py` (17 tests, synthetic, ~7 s).
- CLI: `python src/arcore3dgs/object_scale.py --model <gs folder> --json <out> [--use_plates] [--no_bricks]`.
