"""Can the sizes of this scan be trusted? Verdict for the viewer, from what the run already recorded.

"doubtful" when any of these holds (values seen on our models, 2026-12-01):
  cameras   fewer than half of the cameras with an ARCore pose agree with ARCore after the scale fit (align_inliers /
            align_trusted): newRoom 0.74 - 0.77, bedroom 0.77 - 0.79; scan_009 0.12 - 0.23, lecture hall 0.12
            (both known to be wrong), or fewer than 50 such cameras
  sensors   the camera path came from the motion sensors (run_v8.py --auto, route "sensor path")
  scale     sfm_scale_check.py found a shrunken part
  rotations gravity and the gyroscope over 5 / 15 s confirm fewer than 90 % of the cameras (camera_check.py): newRoom, bedroom
            and R-145 99 %; models with parts upside down 3 - 5 % (R-191)
  layout    the floor was not seen, or the room height is outside 2.0 - 5.0 m
"ok" is no accuracy claim: it only means that none of these warning signs was found. "unknown": nothing to judge from.

  python src/arcore3dgs/scan_quality.py --work <work_sfm> --model <gs dir> [--layout_failed] [--out quality.json]
Writes {"scale": ok | doubtful | unknown, "reasons": [...], "warnings": [...]}; warnings also carries capture_gate.py's
and run_full.sh's (run_warnings.txt). export_web.py --quality puts it into scan.json.
"""
import argparse
import json
import os

MIN_INLIER_SHARE = 0.5
MIN_TRUSTED = 50
MIN_CONFIRMED = 0.9
ROOM_H = (2.0, 5.0)


def _load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def judge(report, scale_check, layout, sensor_path, cameras=None):
    """(verdict, reasons) from the parsed files; any of them may be None."""
    reasons, known = [], False
    trusted, inl = (report or {}).get("align_trusted"), (report or {}).get("align_inliers")
    if trusted is not None and inl is not None:
        known = True
        if trusted < MIN_TRUSTED:
            reasons.append(f"only {trusted} cameras have an ARCore position to take the scale from")
        elif inl < MIN_INLIER_SHARE * trusted:
            reasons.append(f"only {100 * inl / trusted:.0f}% of the cameras agree with ARCore's positions")
    if sensor_path:
        known = True
        reasons.append("the camera path was partly rebuilt from the motion sensors (too little texture in the images)")
    if scale_check and scale_check.get("verdict") not in (None, "ok"):
        known = True
        reasons.append("a part of the model has a different scale")
    if cameras and cameras.get("frames"):
        known = True
        share = cameras.get("confirmed", 0) / cameras["frames"]
        if share < MIN_CONFIRMED:
            reasons.append(f"gravity and the gyroscope confirm only {100 * share:.0f}% of the camera directions")
    if layout:
        h = layout.get("height")
        if str(layout.get("floor_source") or "").startswith("not seen"):
            reasons.append("the floor was not seen")
        if isinstance(h, (int, float)) and h == h and not ROOM_H[0] <= h <= ROOM_H[1]:
            reasons.append(f"the room height ({h:.2f} m) is implausible")
    return ("doubtful" if reasons else "ok" if known else "unknown"), reasons


def quality(work, model, layout_failed=False):
    sensor = os.path.exists(os.path.join(work, "sensor_path", "sensor_path.json")) and \
        not os.path.exists(os.path.join(model, "sensor_path_failed.txt"))
    layout = None if layout_failed else _load(os.path.join(model, "layout", "layout.json"))
    verdict, reasons = judge(_load(os.path.join(work, "report.json")), _load(os.path.join(model, "sfm_scale_check.json")),
                             layout, sensor, _load(os.path.join(model, "camera_check.json")))
    warnings = list((_load(os.path.join(model, "capture_check.json")) or {}).get("warn", []))
    rw = os.path.join(model, "run_warnings.txt")
    if os.path.exists(rw):
        with open(rw, encoding="utf-8") as f:
            warnings += [ln.strip() for ln in f if ln.strip()]
    # disk space is a matter for whoever runs the pipeline, not for the people who look at the scan
    warnings = [w for w in dict.fromkeys(warnings) if "disk space" not in w]
    return dict(scale=verdict, reasons=reasons, warnings=warnings)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--layout_failed", action="store_true")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    q = quality(a.work, a.model, a.layout_failed)
    with open(a.out or os.path.join(a.model, "quality.json"), "w") as f:
        json.dump(q, f, indent=1)
    print(f"scale: {q['scale']}" + (f" ({'; '.join(q['reasons'])})" if q["reasons"] else ""))
    for w_ in q["warnings"]:
        print("  warning:", w_)
