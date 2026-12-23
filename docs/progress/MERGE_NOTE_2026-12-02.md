# Merge into `master`, 2026-12-02 (evening)

Merged by Tayyab's agent at Tayyab's request ("yes do that, dont co author yourself"): `feature/robust-capture` → `master` as merge commit
`c725b81`, after GitHub CI run 145 passed on the branch head `26a25bf`. Zaid's `feature/viewer-lod` was merged into the branch first (twice,
the second time with his R-201 / R-202). Nothing under `android/` changed: no app release.

| Area | What | Default |
|---|---|---|
| Recording check | `capture_gate.py`: unusable recordings stop in seconds with the reason (exit 3) | On |
| Failures | A failed stage after training no longer discards the model; fallbacks; warnings shown with the scan | On |
| SfM | COLMAP matcher restarted after its internal check failure; `camera_check.py` (gravity, gyro 5 / 15 s) | On |
| Viewer | "Sizes not verified" note; Zaid's level of detail `?lod=` (D-129), `.rad` files | Note on; LoD opt-in |
| Featureless rooms | `--vi_path` visual-inertial cameras (R-193 / R-199 / R-200) | Off |
| Quality | `--no_pose_opt` (R-196, OD-23), `--plane_priors` (R-198), `WALL_REFINE=1` (R-195), `layout_clean.py` (R-224, not called yet) | Off |
| Report | Raw scores next to aligned ones; R-141 / R-142 artefacts corrected; scan_009 a limitation unless `--vi_path` proves itself | — |

**For Umair:** the server is unchanged; `run_full.sh` now exits 3 with a "capture check STOP:" line for an unusable recording; the app could show
it. Not tested: your Linux PC, the server path, a phone. **For Zaid:** your branch is in; the run numbers collided (his R-201 / R-202 stay, Tayyab's
became R-220 - R-224). Open decisions: OD-23 (camera refinement), the defaults of the switches above, the freeze on 2026-12-03.
