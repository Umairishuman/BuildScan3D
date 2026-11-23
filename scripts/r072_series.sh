#!/usr/bin/env bash
# R-072 (CPU / GPU split, step A): where the map-stage time goes and which split is fastest, on scan #3 copies.
# Waits until no pipeline run is going (R-071), then 0. scores R-071 vs R-059 (eval_offpath on training views, as
# R-071's entry says), then the map stage of scan #3 six times (one GPU job at a time):
#   a  GPU (cuDSS) default, GLOG_v=2 (Ceres full report: threads, time in linear solver vs evaluation)
#   b  GPU + CUDSS_THREADING_LIB (cuDSS may use CPU threads for its CPU-side steps)
#   c  global positioning on the GPU, bundle adjustment on the CPU (what an 8 GB GPU would run)
#   d  all CPU with the same binary, GLOG_v=2 (confirms why CPU global positioning uses one thread)
#   e  GPU default + --GlobalMapper.ba_skip_fixed_rotation_stage 1 (BA: one pass less per round; accuracy check)
#   f  GPU default + --GlobalMapper.ba_num_iterations 2 (BA: 2 rounds instead of 3; accuracy check)
# then compare_sfm.py against R-061's runs (CPU c1 / c2 / c3, GPU g / g2).
#   screen -dmS r072 bash -c 'scripts/r072_series.sh; echo "[finished: press Enter]"; read'
# Log: dataset/r072/series.log (gitignored); per-run logs in each work_<tag>_sfm/r061/ (sfm_map_test.sh).
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
MM=$HOME/.local/bin/micromamba
S3=dataset/scan_003_6de634cbb8b2; S6=dataset/scan_006_1e457a214ce1
OUT=dataset/r072; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
declare -A OK
step() {   # step <name> <command...>
    local n=$1; shift; say "=== $n: $*"; local t0=$SECONDS
    if "$@"; then OK[$n]=1; say "=== $n ok ($(( (SECONDS - t0) / 60 )) min)"; else say "=== $n FAILED (exit $?)"; fi
}
busy() { pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|^[^ ]*python[^ ]* -u src/arcore3dgs/run_v8\.py" >/dev/null; }

say "R-072 series, commit $(git rev-parse --short HEAD); waiting for running pipeline jobs (R-071) to end"
while busy; do sleep 60; done                      # process check, not screen names (R-061 error 10)
say "no pipeline job running; free RAM $(free -g | awk '/^Mem/{print $7}') GB, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"

# 0. R-071 score: both splats rendered from R-071's cameras at every 10th exported frame (training views)
W71=$S6/work_r071g6_sfm
if [[ -f $W71/gs_r071g6/splat.ply && ! -f $W71/offpath_test.txt ]]; then
    "$PY" -c "import json,sys; f=json.load(open('$W71/frames.json'))['frames']; print('\n'.join(x['name'] for x in f[::10]))" > $W71/offpath_test.txt
fi
[[ -f $W71/gs_r071g6/splat.ply ]] && step r071_eval "$MM" run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py \
    --work $W71 --out $W71/eval_trainviews --models r059=$S6/work_r1119b6_sfm/gs_r1119b6/splat.ply r071=$W71/gs_r071g6/splat.ply
step r071_cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_r059_r071.json --runs r059=$S6/work_r1119b6_sfm r071=$W71

# A. scan #3 map stage, six configurations
step a env GLOG_v=2 scripts/sfm_map_test.sh $S3 r1112 r072a "$GPU" --retrieval 20
step b env CUDSS_THREADING_LIB=$HOME/micromamba/envs/bs-colmap2/lib/libcudss_mtlayer_gomp.so.0 \
    scripts/sfm_map_test.sh $S3 r1112 r072b "$GPU" --retrieval 20
step c scripts/sfm_map_test.sh $S3 r1112 r072c "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"
step d env GLOG_v=2 scripts/sfm_map_test.sh $S3 r1112 r072d "$GPU" --retrieval 20 \
    --mapper_args="--GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0"
step e scripts/sfm_map_test.sh $S3 r1112 r072e "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_skip_fixed_rotation_stage 1"
step f scripts/sfm_map_test.sh $S3 r1112 r072f "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_num_iterations 2"
step cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan3.json --runs \
    c1=$S3/work_r061c1_sfm c2=$S3/work_r061c2_sfm c3=$S3/work_r061c3_sfm g=$S3/work_r061g_sfm g2=$S3/work_r061g2_sfm \
    a=$S3/work_r072a_sfm b=$S3/work_r072b_sfm c=$S3/work_r072c_sfm d=$S3/work_r072d_sfm e=$S3/work_r072e_sfm f=$S3/work_r072f_sfm
say "R-072 series end; ok: ${!OK[*]}"
