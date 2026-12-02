#!/usr/bin/env bash
# BuildScan3D: the whole v9 / v10 pipeline on Linux or Windows (Git Bash), capture -> 3DGS -> layout -> semantics -> mesh -> web bundle.
# Same commands as STATUS §5 (the Windows recipe), each stage in its own env (envs/linux/, scripts/setup_linux.sh).
#
#   scripts/run_full.sh <dataset_dir> <tag> [--from STAGE] [-- extra run_v8.py args]
#
#   screen -dmS r028 bash -c 'scripts/run_full.sh dataset/scan_x v9 -- --sfm_args "--retrieval 20" --init fmvs \
#       --planar 0.2 --blur 0.0222 --pgsr'          # detached; watch with `screen -r r028`
#   scripts/run_full.sh dataset/scan_x auto1             # = -- --auto, the default (D-120): recipe + analyzer choices,
#                                                        # its reasons in gs_auto1/auto.json
#
# Stages, in order (--from restarts at one; earlier outputs are reused):
#   select sfm [analyze densify] export prior init train ply   run_v8.py (bs-system; nerfstudio parts in bs-ns via
#                                            toolpaths.ns_cmd); analyze / densify only with --auto
#   layout                                   layout.py                         (bs-ns)
#   sem2d                                    semantic2d.py, 2D masks           (semantic-env)
#   sem3d                                    semantic3d.py, labels on Gaussians (bs-ns)
#   verify                                   verify_fixtures.py, CLIP check    (semantic-env)
#   sem3d2                                   semantic3d.py again with verdicts (bs-ns)
#   mesh meshlabels web                      mesh.py, mesh_labels.py, export_web.py (bs-ns; Node for .spz)
#   plan                                     plan_export.py: plan.json / .svg / .dxf in layout/ (CPU, #12)
#   webc                                     the web bundle's splat groups as .sog v2 (D-115, bs-ns, GPU, ~1 min): replaces
#                                            export_web.py's .spz in place; the .spz files move to gs_<tag>/web_spz/. Skipped
#                                            with WEBC=0, or with a warning when tools/splat-transform is not installed
#                                            (scripts/setup_linux.sh step 9); a failure keeps the .spz bundle and goes on (no stages.tsv row then).
# SEMANTICS=0 skips the fixture detection (sem2d / verify / sem3d2); walls / floor / ceiling are still labelled.
# Before anything else capture_gate.py looks at the recording (seconds): unusable ones stop with exit code 3 and the reason
# (CAPTURE_CHECK=0 skips it). After the model exists, a failed stage no longer ends the run: layout / sem2d / sem3d / verify /
# mesh / plan fall back to something simpler, the web bundle is always made, and each failure is a line in
# gs_<tag>/run_warnings.txt, at the end of the log and in the scan's warnings. Only select ... ply and web are fatal.
# Every GPU_EVERY seconds (default 30) a status line shows GPU use, memory, temperature, power and, while training,
# the step and time left (training itself writes only to train.log); also saved to gpu.csv. GPU_EVERY=0 turns it off.
# A run that dies in training continues with: --from train (geo_splatfacto checkpoints every 2500 steps; see R-023
# for --resume). Output: <dataset>/work_<tag>_sfm/gs_<tag>/ (+ run_full.log, stages.tsv), web bundle in
# prototype/web-ui/public/scans/<capture>_<tag>/.
set -euo pipefail

[[ $# -ge 2 ]] || { sed -n 2,22p "$0"; exit 1; }
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
D="$(cd "$1" && pwd)"; TAG="$2"; shift 2
FROM=select
if [[ "${1:-}" == "--from" ]]; then FROM="$2"; shift 2; fi
[[ "${1:-}" == "--" ]] && shift
V8_ARGS=("$@")
# D-120: a new run without run_v8 arguments is --auto. --from without arguments keeps what the run was started as
# (an --auto run left auto.json), so an older hand-set run is not resumed with another recipe.
if [[ ${#V8_ARGS[@]} -eq 0 ]]; then
  if [[ "$FROM" == select || -f "$D/work_${TAG}_sfm/gs_${TAG}/recipe_auto" ||
        -f "$D/work_${TAG}_sfm/gs_${TAG}/auto.json" ]]; then V8_ARGS=(--auto); fi
fi

export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
MM="${BUILDSCAN_MAMBA:-$HOME/.local/bin/micromamba}"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
HERE=src/arcore3dgs
S="$D/work_${TAG}_sfm"; M="$S/gs_${TAG}"
NAME="$(basename "$D")_${TAG}"
WEB_OUT="prototype/web-ui/public/scans/$NAME"

ALL=(select sfm analyze sensor densify export prior init train ply layout sem2d sem3d verify sem3d2 mesh meshlabels web plan webc)
idx() { local i; for i in "${!ALL[@]}"; do [[ "${ALL[$i]}" == "$1" ]] && { echo "$i"; return; }; done; echo "unknown stage: $1" >&2; exit 1; }
FROM_I=$(idx "$FROM")

mkdir -p "$M"
if [[ " ${V8_ARGS[*]} " == *" --auto "* ]]; then touch "$M/recipe_auto"; fi   # auto.json only exists after analyze
LOG="$M/run_full.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== run_full.sh $(date '+%F %T')  dataset=$D tag=$TAG from=$FROM  commit=$(git rev-parse --short HEAD)"
echo "    run_v8 args: ${V8_ARGS[*]:-(none)}"

if [[ -x "$ROOT/nerfstudio-env/Scripts/python.exe" ]]; then   # Windows (Git Bash, RTX 3070 PC): venvs in the repo
  ns()  { "$ROOT/nerfstudio-env/Scripts/python.exe" -u -W ignore "$@"; }
  sem() { "$ROOT/semantic-env/Scripts/python.exe" -u -W ignore "$@"; }
  sys() { python -u "$@"; }
else                                                            # Linux: micromamba envs (scripts/setup_linux.sh)
  ns()  { "$MM" run -n bs-ns python -u -W ignore "$@"; }
  sem() { "$MM" run -n bs-system "$ROOT/semantic-env/bin/python" -u -W ignore "$@"; }
  sys() { "$MM" run -n bs-system python -u "$@"; }
fi

gpu_monitor() {   # one status line every GPU_EVERY s: GPU use / memory / temperature / power (+ training step)
  local every=${GPU_EVERY:-30} q u mu mt t p tr warn
  [[ -f "$M/gpu.csv" ]] || echo "time,util_pct,mem_used_mib,mem_total_mib,temp_c,power_w" > "$M/gpu.csv"
  while sleep "$every"; do
    q=$(nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw \
        --format=csv,noheader,nounits 2>/dev/null | head -1) || continue
    IFS=', ' read -r u mu mt t p <<< "$q"
    echo "$(date '+%F %T'),$u,$mu,$mt,$t,$p" >> "$M/gpu.csv"
    tr=""
    if [[ -n "$(find "$M/train.log" -mmin -1 2>/dev/null)" ]]; then   # training is writing its log
      # || true: under set -e / pipefail a grep with no match here ended the monitor silently (R-136, R-140)
      tr=$(tail -c 4000 "$M/train.log" | tr '\r' '\n' | grep -aE '^[0-9]+ \([0-9.]+%\)' | tail -1 |
           awk '{printf " | train step %s %s, ETA %s %s %s %s", $1, $2, $5, $6, $7, $8}') || true
    fi
    warn=""; [[ "${t:-0}" =~ ^[0-9]+$ && $t -ge 85 ]] && warn="  << HOT"
    printf '  [gpu %s] %s%% | %s / %s MiB | %s C | %s W%s%s\n' "$(date '+%T')" "$u" "$mu" "$mt" "$t" "${p%.*}" "$tr" "$warn"
  done
}
if [[ "${GPU_EVERY:-30}" != 0 ]]; then
  gpu_monitor & MON=$!
  # the trap's status is the script's exit status at a normal end: a monitor that had already stopped made a
  # finished run exit 1 (R-136, R-140); keep the real status
  trap 'rc=$?; kill $MON 2>/dev/null; exit $rc' EXIT
fi
trap 'exit 130' INT; trap 'exit 143' TERM; trap 'exit 129' HUP   # without these a killed run could end with status 0 (R-181)

stage() {   # stage <name> <command...>: skipped before --from, timed, recorded in stages.tsv
  local name=$1; shift
  [[ $(idx "$name") -lt $FROM_I ]] && return 0
  echo; echo "=== [$(date '+%T')] $name"
  local t0=$SECONDS
  "$@"
  local dt=$((SECONDS - t0))
  awk -v d="$(date '+%F %T')" -v n="$name" -v t="$dt" 'BEGIN{printf "%s\t%s\t%.1f min\n", d, n, t/60}' >> "$M/stages.tsv"
  echo "=== [$(date '+%T')] $name done in $((dt / 60)) min $((dt % 60)) s"
}

WARNED=0
warn_run() { echo "WARNING $*"; echo "$*" >> "$M/run_warnings.txt"; WARNED=$((WARNED + 1)); }

try_stage() {   # like stage, but a failure returns its status instead of ending the run (a killed stage still ends it)
  local name=$1; shift
  [[ $(idx "$name") -lt $FROM_I ]] && return 0
  echo; echo "=== [$(date '+%T')] $name"
  local t0=$SECONDS rc=0
  "$@" || rc=$?
  local dt=$((SECONDS - t0))
  if [[ $rc -eq 130 || $rc -eq 143 ]]; then echo "stage $name was stopped ($rc)"; exit $rc; fi
  if [[ $rc -ne 0 ]]; then echo "=== [$(date '+%T')] $name FAILED (exit $rc) after $((dt / 60)) min $((dt % 60)) s"; return $rc; fi
  awk -v d="$(date '+%F %T')" -v n="$name" -v t="$dt" 'BEGIN{printf "%s\t%s\t%.1f min\n", d, n, t/60}' >> "$M/stages.tsv"
  echo "=== [$(date '+%T')] $name done in $((dt / 60)) min $((dt % 60)) s"
}

# 0. is the recording usable at all?
if [[ "$FROM" == select ]]; then
  if [[ -s "$M/run_warnings.txt" ]]; then mv -f "$M/run_warnings.txt" "$M/run_warnings_previous.txt"; fi
  if [[ "${CAPTURE_CHECK:-1}" != 0 ]]; then
    rc=0; sys "$HERE/capture_gate.py" "$D" --json "$M/capture_check.json" || rc=$?
    if [[ $rc -eq 3 ]]; then echo "run stopped: this recording cannot be processed (reasons above)"; exit 3; fi
    if [[ $rc -ne 0 ]]; then warn_run "the capture check itself failed (exit $rc); going on without it"; fi
  fi
fi

# 1. capture -> 3DGS (run_v8.py runs its own stages and resumes with --from_stage)
if [[ $FROM_I -le $(idx ply) ]]; then
  echo; echo "=== [$(date '+%T')] run_v8.py: $FROM -> ply (its own stage times: $M/timing.json)"
  t0=$SECONDS
  sys "$HERE/run_v8.py" --dataset "$D" --tag "$TAG" --from_stage "$FROM" "${V8_ARGS[@]}"
  awk -v d="$(date '+%F %T')" -v n="run_v8 ($FROM-ply)" -v t="$((SECONDS - t0))" 'BEGIN{printf "%s\t%s\t%.1f min\n", d, n, t/60}' >> "$M/stages.tsv"
  FROM_I=$(( $(idx ply) + 1 ))
fi

# 2. room layout, 3. semantics, 4. mesh + web bundle (STATUS §5). Step 4 options on by default since 2026-11-19 (D-075):
#    --raised_max 1.5 --infer_gap 6 (layout), --floor_win 0.06 (sem3d), --clean_ceiling 0.04 (mesh), --square (plan)
# Every stage from here on works on a finished model: failures are reported and worked around, not fatal.
LAYOUT_OK=1; SEM="$M/semantic_v10"; GLB=""
# resumed after the labels: an earlier part of this run fell back to "no labels" and nothing has replaced that since
if [[ $FROM_I -gt $(idx sem3d) && -f "$M/semantic_fallback/semantic.json" &&
      ! "$M/semantic_v10/semantic.json" -nt "$M/semantic_fallback/semantic.json" ]]; then LAYOUT_OK=0; fi
if ! try_stage layout ns "$HERE/layout.py" --ply "$M/splat.ply" --work "$S" --out "$M/layout" --raised_max 1.5 --infer_gap 6; then
  LAYOUT_OK=0; warn_run "the room layout could not be computed: no walls, areas, labels or floor plan"
fi
# every 2nd frame, but at most ~300 frames (R-069: ~12 s per frame on the RTX 3070, 500 frames ~100 min)
SEM_EVERY=2
if [[ -f "$S/frames.json" ]]; then
  NF=$(sys -c "import json,sys; print(len(json.load(open(sys.argv[1]))['frames']))" "$S/frames.json" 2>/dev/null || echo 0)
  [[ "$NF" =~ ^[0-9]+$ && $NF -gt 600 ]] && SEM_EVERY=$(( (NF + 299) / 300 ))
fi
# SEMANTICS=0 (Tayyab, 2026-11-28): no fixture detection. sem2d writes an empty detections file instead (sem2d_empty.py),
# sem3d labels walls / floor / ceiling / openings from the layout only, verify and sem3d2 are skipped (~15 min saved);
# mesh labels, the web bundle and the plan still run. The same happens when the detector fails.
SEM2D=semantic2d_v10; FIXTURES=1
[[ "${SEMANTICS:-1}" == 0 ]] && FIXTURES=0
if [[ $LAYOUT_OK -eq 1 ]]; then
  if [[ $FIXTURES -eq 1 ]]; then
    if ! try_stage sem2d sem "$HERE/semantic2d.py" --work "$S" --every "$SEM_EVERY" --box_thr 0.28 --tiles 640 --out "$SEM2D"; then
      FIXTURES=0; warn_run "the fixture detection failed: no doors, windows, switches, sockets or lights"
    fi
  fi
  if [[ $FIXTURES -eq 0 ]]; then
    SEM2D=semantic2d_none
    try_stage sem2d sys "$HERE/sem2d_empty.py" --work "$S" --out "$SEM2D" || true   # sem3d fails without it and falls back
  fi
  sem3d_run() { ns "$HERE/semantic3d.py" --ply "$M/splat.ply" --work "$S" --layout "$M/layout/layout.json" --out "$M/semantic_v10" --sem2d "$SEM2D" "$@" --floor_win 0.06; }
  if ! try_stage sem3d sem3d_run; then
    LAYOUT_OK=0; warn_run "the labelling failed: the scan has no labels"
  elif [[ $FIXTURES -eq 1 ]]; then
    if ! try_stage verify sem "$HERE/verify_fixtures.py" --work "$S" --sem2d "$SEM2D" --semantic "$M/semantic_v10"; then
      warn_run "the fixture check failed: the detected switches and sockets are unchecked"
    elif ! try_stage sem3d2 sem3d_run --verdicts "$M/semantic_v10/verdicts.json"; then
      warn_run "the second labelling pass failed: the detected switches and sockets are unchecked"
      # it may have stopped half way through its output files: write the first pass again
      if ! sem3d_run; then LAYOUT_OK=0; warn_run "the labelling failed: the scan has no labels"; fi
    fi
  fi
fi
if [[ $LAYOUT_OK -eq 0 ]]; then
  SEM="$M/semantic_fallback"     # its own folder: an earlier run's labels are not overwritten
  sys "$HERE/semantic_fallback.py" --ply "$M/splat.ply" --out "$SEM" --reason "room layout and labels are not available for this scan"
fi
DEPTH=(); [[ " ${V8_ARGS[*]} " == *" --pgsr "* || " ${V8_ARGS[*]} " == *" --auto "* ]] && DEPTH=(--depth unbiased)   # --auto implies --pgsr
if ! try_stage mesh ns "$HERE/mesh.py" --ply "$M/splat.ply" --work "$S" --out "$M/mesh" "${DEPTH[@]}"; then
  warn_run "the surface mesh could not be made"
elif [[ $LAYOUT_OK -eq 1 ]]; then
  if try_stage meshlabels ns "$HERE/mesh_labels.py" --mesh "$M/mesh/mesh.ply" --ply "$M/splat.ply" --semantic "$M/semantic_v10" --layout "$M/layout/layout.json" --clean 0.01 --clean_ceiling 0.04 --glb 400000; then
    [[ -f "$M/mesh/mesh_web.glb" ]] && GLB="$M/mesh/mesh_web.glb"
  else
    warn_run "the surface mesh could not be labelled: the viewer has no mesh"
  fi
fi
# WALL_REFINE=1 (R-195, off by default: one taped room so far): walls moved onto the SfM points, for the numbers only (dimensions, areas,
# plan); labels and mesh keep the original layout. Its own folders, never overwriting; a failure keeps the original numbers.
LAYOUT_NUM="$M/layout/layout.json"; SEM_NUM="$M/semantic_v10/semantic.json"
if [[ "${WALL_REFINE:-0}" == 1 && $LAYOUT_OK -eq 1 ]]; then
  rm -rf "$M/semantic_refined"; mkdir -p "$M/layout_refined"; cp -r "$M/semantic_v10" "$M/semantic_refined"
  echo; echo "=== [$(date '+%T')] layout: wall_refine (WALL_REFINE=1)"; rc=0
  ns "$HERE/wall_refine.py" --layout "$M/layout/layout.json" --ply "$M/splat.ply" --work "$S" \
       --out "$M/layout_refined/layout.json" --semantic "$M/semantic_v10/semantic.json" --semantic_out "$M/semantic_refined/semantic.json" || rc=$?
  if [[ $rc -eq 130 || $rc -eq 143 ]]; then exit $rc; fi
  if [[ $rc -eq 0 ]]; then
    LAYOUT_NUM="$M/layout_refined/layout.json"; SEM_NUM="$M/semantic_refined/semantic.json"; SEM="$M/semantic_refined"
  else
    warn_run "the wall positions could not be refined: the original room dimensions are used"
  fi
fi
QFAIL=(); [[ $LAYOUT_OK -eq 0 ]] && QFAIL=(--layout_failed)
QUALITY=()
if sys "$HERE/scan_quality.py" --work "$S" --model "$M" --out "$M/quality.json" "${QFAIL[@]}"; then QUALITY=(--quality "$M/quality.json"); fi
web_run() { ns "$HERE/export_web.py" --ply "$M/splat.ply" --semantic "$SEM" --glb "$GLB" --out "$WEB_OUT" "${QUALITY[@]}"; }
stage web        web_run
if [[ $LAYOUT_OK -eq 1 ]]; then
  try_stage plan ns "$HERE/plan_export.py" --layout "$LAYOUT_NUM" --semantic "$SEM_NUM" --out "$(dirname "$LAYOUT_NUM")" --title "$(basename "$D") $TAG" --square \
    || warn_run "the floor plan could not be made"
fi

# webc (Zaid, D-115): the bundle's groups as .sog v2 (src/splat_compress/v3_gpu/config.web.json: palette error 3, no pruning
# beyond splats no training view sees), rewritten in place from the bundle `web` just made (scan.json urls, mesh.glb kept).
# The viewer's bundle is valid before and after, so a missing tool or a failure only warns and keeps the .spz files; then
# the stage is not recorded as done (no stages.tsv row) and the run still ends with "all done".
webc_run() {   # 0 = bundle rewritten, 1 = skipped or failed (.spz bundle untouched)
  local tool="$ROOT/tools/splat-transform/node_modules/.bin/splat-transform"
  if [[ "${WEBC:-1}" == 0 ]]; then echo "webc skipped (WEBC=0): the web bundle keeps its .spz files"; return 1; fi
  if [[ ! -e "$tool" && ! -e "$tool.cmd" ]]; then
    echo "WARNING webc skipped: $tool is not installed (scripts/setup_linux.sh, step 9); the web bundle keeps its .spz files"; return 1
  fi
  if ! PYTHONPATH="$ROOT/src" ns -m splat_compress.v3_gpu.bundle "$M/splat.ply" "$SEM" "$WEB_OUT"          --frames-json "$S/frames.json" --config "$ROOT/src/splat_compress/v3_gpu/config.web.json" --device cuda          --set bundle.template="$WEB_OUT"; then
    rm -f "$WEB_OUT"/_*.ply      # the engine's temporary files: up to the model's size, in a folder that gets published (R-185)
    echo "WARNING webc failed (see above): the web bundle keeps its .spz files"; return 1
  fi
  # the bundle folder is published as it is (publish_scan.py): the report holds local paths, keep it with the model
  mv -f "$WEB_OUT/report.json" "$M/webc_report.json"
  mkdir -p "$M/web_spz"      # archived, not deleted (D-049), and outside the folder the viewer and publish_scan.py use
  local f; for f in "$WEB_OUT"/*.spz; do [[ -e "$f" ]] && mv -f "$f" "$M/web_spz/"; done
  return 0
}
if [[ $(idx webc) -ge $FROM_I ]]; then
  echo; echo "=== [$(date '+%T')] webc"
  t0=$SECONDS
  if webc_run; then
    dt=$((SECONDS - t0))
    awk -v d="$(date '+%F %T')" -v n="webc" -v t="$dt" 'BEGIN{printf "%s\t%s\t%.1f min\n", d, n, t/60}' >> "$M/stages.tsv"
    echo "=== [$(date '+%T')] webc done in $((dt / 60)) min $((dt % 60)) s"
  else
    echo "=== [$(date '+%T')] webc not done: the web bundle keeps its .spz files"
  fi
fi

if [[ $WARNED -gt 0 ]]; then echo; echo "$WARNED problem(s) in this run (also in $M/run_warnings.txt):"; tail -n "$WARNED" "$M/run_warnings.txt" | sed 's/^/  - /'; fi
echo; echo "=== all done $(date '+%F %T'): model $M, web bundle $WEB_OUT"
cat "$M/stages.tsv" 2>/dev/null || true   # absent when only a skipped / failed webc ran (--from webc)
