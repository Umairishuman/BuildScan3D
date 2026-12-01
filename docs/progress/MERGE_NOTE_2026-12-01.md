# Read this first: everything merged into `master` on 2026-12-01

For Umair, Zaid and Tayyab (and their agents). Tayyab asked for it ("keep whats better, and merge that to origin master and
leave a note"); done by Tayyab's agent. Branch `feature/integration`. **Pull `master` before you continue.**

## What is in it

| From | What | Branch / PR |
|---|---|---|
| Umair | Site fixes, server on the v9 pipeline (`--auto` selectable), real dashboard numbers, upload token, 2 December checklist | #45, #46, #47, #48, #49 |
| Zaid | Compression v3, `.sog` web bundles (D-115) and the `webc` stage, measurement markers, R-149 - R-157, R-161 - R-165 | `feat/splat-compress` |
| Tayyab | `--auto` as `run_full.sh` default (D-120), layout rule (R-180), viewer lag fix, usability / security of the viewer, final report, demo script, UAT sheet | `feature/auto-pipeline`, `fix/viewer-perf`, `feature/ux-security` |

## What was chosen where two versions existed

| Choice | Kept | Why |
|---|---|---|
| False walls in the layout | Umair's test (R-159), **applied later** than in `exp/r159-layout-lshape` | As pushed, it opened R-146's closed room (R-183). Applied after the merge step, eight of nine models are identical and scan_009 loses one false piece (R-184). Decision D-126 |
| `.sog` step | Zaid's `webc` stage | D-115. Tayyab's `COMPRESS=sog` script is archived in `scripts/legacy/` |
| Measuring tool | Zaid's markers + Tayyab's prompts | The live ring appears when the mouse rests (no raycast while moving, or the lag comes back). Esc first drops a half-placed point, then stops measuring |

## Please do

**Umair**
1. **Run the layout on scan #6 (R-158's model) with `master`'s `layout.py`.** It was *not* tested there: the scan is not on the
   RTX 3070 PC. Expected: the L-shape, as with your fix. If not, tell Tayyab. Do not merge `exp/r159-layout-lshape` on top.
2. **Server recipe (your D-105, noon 2 December): not decided here.** The server's default is still v9. D-120 only changes
   `run_full.sh` started by hand; the server passes its own arguments. Tayyab and you to settle OD-16.
3. **Install the encoder or `webc` is skipped:** `scripts/setup_linux.sh` step 9 (`tools/splat-transform`). `WEBC=0` switches it off.
4. **App not released.** Any change under `android/` on `master` publishes a release, so `android/` is exactly v0.3.10.
   See "The app" below before merging #50.
5. Server, seen while merging, not changed: both Windows Git Bash paths in `server/pipeline.py` (`_bash()`) contain a backspace
   character instead of `\b`; `depth.zip` is unpacked without a size limit; with no upload token set the server accepts everyone.

**Zaid**
1. Two small fixes in your code (R-185): on Windows `webc` picked npm's Unix launcher instead of the `.cmd`; a failed `webc`
   left its temporary `.ply` (25 MB) in the folder that gets published.
2. Report: check the compression paragraphs in chapter 9 (`chapter8b_evaluation.tex`).
3. `.sog` on a real phone is still not measured.

**Everybody:** read your parts of the report (`TODO(name)` in the sources).

## The app

The app part of `feature/ux-security` (48 dp buttons, double-tap guard, clearer errors, HTTPS-only updates) was compiled but never
run on a phone. It is held back by the commit "chore(android): app held at v0.3.10 for this merge".

**Trap:** git now believes those changes are merged, so merging `feature/ux-security` again brings nothing back. To get them:
`git revert` that commit on a branch (find it with `git log --grep "app held"`), best together with #50 after the phone test.
They merge with #50 (rehearsed: only `CHANGELOG.md` conflicts; the APK builds, 75 unit tests pass).

## Numbers

Tayyab's records moved twice because of clashes: old R-148 / R-149 = **R-180 / R-181**, old D-101 - D-106 = **D-120 - D-125**;
details in TRAINING.md. Next free for Tayyab: R-186, D-127. R-166 - R-179 and D-116 - D-119 are left to Umair and Zaid.

## What was checked, and what was not

Checked: GitHub CI (Python 3.10 - 3.12, web lint / types / build, hygiene) on the branch; `next build` with the local scans and
in deployed mode (the 8 published scans listed, no security-policy errors); measuring in headless Chrome on three local scans and
one published scan, `.spz` and `.sog` (both 2.01 m); `webc` on Windows (R-185); the layout on nine models (R-184).

**Not checked:** a phone, a person in a real browser, a full pipeline run of the merged code from the raw video, the server with a
GPU, scan #6, two partition-like cases (a long real wall that is both weak and broken). On Windows four tests fail that pass on
Linux (a Unix script, symlink rights). The RunPod key in the public history is rotated (Umair, told to Tayyab 2026-12-01).

To undo everything: `git revert -m 1 <the merge commit on master>`.
