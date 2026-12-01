#!/usr/bin/env bash
# Step 3.19 tests T0 - T4 on scan #6 (COMPLETION_PLAN "Step 3.19 in detail"), replaces the stopped scan #3 series
# (R-102, scripts/r072_series.sh). Waits until no pipeline run is going (R-101), then:
#   T0  R-101 score: offpath_test.txt = every 10th frame of R-101's frames.json (training views), eval_offpath.py on
#       the R-059 and R-101 splats, compare_sfm.py r059 / c6b / g6 / r071 (R-101 re-extracted features: own database)
#   T1  R-105  GP on the GPU, BA on the CPU        --GlobalMapper.ba_ceres_use_gpu 0
#   T2  R-106  skip BA's fixed-rotation pass        --GlobalMapper.ba_skip_fixed_rotation_stage 1
#   T3  R-107  2 BA rounds instead of 3             --GlobalMapper.ba_num_iterations 2
#   T4  R-108  cuDSS with CPU threads               CUDSS_THREADING_LIB=.../libcudss_mtlayer_gomp.so.0
# Each Tn is a map stage on a copy of R-059's database (work_r1119b6, tags r105t1 - r105t4) with the GPU binary
# bs-colmap2, so the references are R-059 + r061c6b (CPU) and r061g6 (GPU) on the same database. Then compare_sfm.py
# over all of them. One GPU job at a time; before each map run it waits for >= 25 GB free RAM (a scan #6 map run peaks
# at 24 - 28 GB, R-058 OOM) and no other pipeline job (the Step 4 session may run one).
#   screen -dmS r105 bash -c 'scripts/r105_series.sh; echo "[finished: press Enter]"; read'
# Log: dataset/r105/series.log (gitignored) + free RAM every minute in dataset/r105/ram.log.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
MM=$HOME/.local/bin/micromamba
S6=dataset/scan_006_1e457a214ce1
OUT=dataset/r105; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
declare -A OK
step() {   # step <name> <command...>
    local n=$1; shift; say "=== $n: $*"; local t0=$SECONDS
    if "$@"; then OK[$n]=1; say "=== $n ok ($(( (SECONDS - t0) / 60 )) min)"; else say "=== $n FAILED (exit $?)"; fi
}
busy() { pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|^[^ ]*python[^ ]* -u src/arcore3dgs/(run_v8|train_[a-z0-9_]*)\.py" >/dev/null; }
freegb() { free -g | awk '/^Mem/{print $7}'; }
ready() {  # wait for no other pipeline job and >= 25 GB available RAM (max 60 min), else skip the step
    local i=0
    while busy || (( $(freegb) < 25 )); do
        (( i++ == 0 )) && say "waiting: busy=$(busy && echo yes || echo no), free RAM $(freegb) GB"
        (( i > 60 )) && { say "still not ready after 60 min: skipping"; return 1; }
        sleep 60
    done
    say "ready: free RAM $(freegb) GB, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
}
( while true; do echo "$(date '+%F %T') $(free -m | awk '/^Mem/{print $3, $7}')" >> "$OUT/ram.log"; sleep 60; done ) &
RAMPID=$!; trap 'kill $RAMPID 2>/dev/null || true' EXIT

say "r105 series (T0 - T4), commit $(git rev-parse --short HEAD); waiting for running pipeline jobs (R-101) to end"
while busy; do sleep 60; done                      # process check, not screen names (R-061 error 10)
say "no pipeline job running; free RAM $(freegb) GB"

# T0. R-101 score: both splats rendered from R-101's cameras at every 10th exported frame (training views)
W71=$S6/work_r071g6_sfm
if [[ -f $W71/gs_r071g6/splat.ply && ! -f $W71/offpath_test.txt ]]; then
    "$PY" -c "import json; f=json.load(open('$W71/frames.json'))['frames']; print('\n'.join(x['name'] for x in f[::10]))" > $W71/offpath_test.txt
    say "offpath_test.txt: $(wc -l < $W71/offpath_test.txt) frames"
fi
[[ -f $W71/gs_r071g6/splat.ply ]] && step t0_eval "$MM" run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py \
    --work $W71 --out $W71/eval_trainviews --models r059=$S6/work_r1119b6_sfm/gs_r1119b6/splat.ply r071=$W71/gs_r071g6/splat.ply
step t0_cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_r059_r071.json --runs \
    r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm g6=$S6/work_r061g6_sfm r071=$W71

# T1 - T4: scan #6 map stage on copies of R-059's database
map() {   # map <name> <command...>
    local n=$1; shift
    ready || { say "=== $n skipped (not ready)"; return; }
    step "$n" "$@"
}
map t1 scripts/sfm_map_test.sh $S6 r1119b6 r105t1 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"
map t2 scripts/sfm_map_test.sh $S6 r1119b6 r105t2 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_skip_fixed_rotation_stage 1"
map t3 scripts/sfm_map_test.sh $S6 r1119b6 r105t3 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_num_iterations 2"
map t4 env CUDSS_THREADING_LIB=$HOME/micromamba/envs/bs-colmap2/lib/libcudss_mtlayer_gomp.so.0 \
    scripts/sfm_map_test.sh $S6 r1119b6 r105t4 "$GPU" --retrieval 20

runs=(r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm g6=$S6/work_r061g6_sfm)
for t in 1 2 3 4; do [[ -f $S6/work_r105t${t}_sfm/frames.json ]] && runs+=(t$t=$S6/work_r105t${t}_sfm); done
step cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan6_t1t4.json --runs "${runs[@]}"
say "r105 series end; ok: ${!OK[*]}"
