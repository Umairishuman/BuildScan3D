#!/usr/bin/env bash
# Checks before T1 (GP on the GPU, BA on the CPU, --GlobalMapper.ba_ceres_use_gpu 0) becomes a default (D-092):
#   R-114  T1 repeat on scan #6 (run-to-run noise of its times and model)                       tag r114t1
#   R-115  downstream on R-105's T1 map (run_full.sh --from export, R-059's recipe, GPU COLMAP for PatchMatch as
#          R-101): train + layout + semantics + mesh + web; then eval_offpath on the same 116 training views as R-101
#          (R-059, R-101, T1 splats) and compare_sfm r059 / c6b / g6 / t1 / t1 repeat
# Starts after scripts/r109_series.sh (T5 - T8) ends; one GPU job at a time, >= 25 GB free RAM before each.
#   screen -dmS r114 bash -c 'scripts/r114_series.sh; echo "[finished: press Enter]"; read'
# Log: dataset/r114/series.log (gitignored), free RAM every minute in dataset/r114/ram.log.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
MM=$HOME/.local/bin/micromamba
S6=dataset/scan_006_1e457a214ce1
OUT=dataset/r114; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
declare -A OK
step() {
    local n=$1; shift; say "=== $n: $*"; local t0=$SECONDS
    if "$@"; then OK[$n]=1; say "=== $n ok ($(( (SECONDS - t0) / 60 )) min)"; else say "=== $n FAILED (exit $?)"; fi
}
busy() { pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|^[^ ]*python[^ ]* -u src/arcore3dgs/(run_v8|train_[a-z0-9_]*)\.py" >/dev/null; }
freegb() { free -g | awk '/^Mem/{print $7}'; }
ready() {
    local i=0
    while busy || (( $(freegb) < 25 )); do
        (( i++ == 0 )) && say "waiting: busy=$(busy && echo yes || echo no), free RAM $(freegb) GB"
        (( i > 60 )) && { say "still not ready after 60 min: skipping"; return 1; }
        sleep 60
    done
    say "ready: free RAM $(freegb) GB, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
}
map() { local n=$1; shift; ready || { say "=== $n skipped (not ready)"; return; }; step "$n" "$@"; }

say "r114 series, commit $(git rev-parse --short HEAD); waiting for scripts/r105_series.sh / r109_series.sh and pipeline jobs"
while pgrep -f "^bash scripts/r1(05|09)_series\.sh" >/dev/null || busy; do sleep 60; done
( while true; do echo "$(date '+%F %T') $(free -m | awk '/^Mem/{print $3, $7}')" >> "$OUT/ram.log"; sleep 60; done ) &
RAMPID=$!; trap 'kill $RAMPID 2>/dev/null || true' EXIT

# R-114: T1 repeat
map r114 scripts/sfm_map_test.sh $S6 r1119b6 r114t1 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"

# R-115: downstream on R-105's map
map r115 env BUILDSCAN_COLMAP="$GPU" scripts/run_full.sh $S6 r105t1 --from export -- \
    --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr
W1=$S6/work_r105t1_sfm
if [[ -f $W1/gs_r105t1/splat.ply ]]; then      # run_full.sh may exit 1 with complete outputs (R-061 error 11)
    cp $S6/work_r071g6_sfm/offpath_test.txt $W1/offpath_test.txt
    step r115_eval "$MM" run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py --work $W1 --out $W1/eval_trainviews \
        --models r059=$S6/work_r1119b6_sfm/gs_r1119b6/splat.ply r071=$S6/work_r071g6_sfm/gs_r071g6/splat.ply t1=$W1/gs_r105t1/splat.ply
fi
runs=(r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm g6=$S6/work_r061g6_sfm t1=$W1)
[[ -f $S6/work_r114t1_sfm/frames.json ]] && runs+=(t1b=$S6/work_r114t1_sfm)
step cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan6_t1rep.json --runs "${runs[@]}"
say "r114 series end; ok: ${!OK[*]}"
