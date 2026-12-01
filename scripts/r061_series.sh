#!/usr/bin/env bash
# R-061 test series (D-078): CPU vs GPU (cuDSS) COLMAP map stage, then the rest of the pipeline on scan #3.
# One step at a time; a failed step is logged and the series goes on with the steps that do not depend on it.
#   screen -dmS r061 bash -c 'scripts/r061_series.sh; echo "[finished: press Enter]"; read'
# Log: dataset/r061/series.log (gitignored), comparison JSONs next to it; per-step logs in each work_<tag>_sfm/r061/.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
CPU=$HOME/micromamba/envs/bs-colmap/bin/colmap
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
MM=$HOME/.local/bin/micromamba
S3=dataset/scan_003_6de634cbb8b2; S6=dataset/scan_006_1e457a214ce1
RECIPE=(--sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr)
OUT=dataset/r061; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
declare -A OK
step() {   # step <name> <command...>
    local n=$1; shift; say "=== $n: $*"; local t0=$SECONDS
    if "$@"; then OK[$n]=1; say "=== $n ok ($(( (SECONDS - t0) / 60 )) min)"; else say "=== $n FAILED (exit $?)"; fi
}
ok() { [[ -n "${OK[$1]:-}" ]]; }
say "R-061 series start, commit $(git rev-parse --short HEAD); GPU colmap: $GPU"

# 1. scan #3 map stage: CPU twice (noise), GPU once
step s3_c1 scripts/sfm_map_test.sh $S3 r1112 r061c1 "$CPU" --retrieval 20
step s3_c2 scripts/sfm_map_test.sh $S3 r1112 r061c2 "$CPU" --retrieval 20
step s3_g  scripts/sfm_map_test.sh $S3 r1112 r061g  "$GPU" --retrieval 20
step s3_cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan3.json \
    --runs c1=$S3/work_r061c1_sfm c2=$S3/work_r061c2_sfm g=$S3/work_r061g_sfm r031=$S3/work_r1112_sfm

# 2. scan #6 map stage, GPU (speed on the large scan); R-059 is the first CPU reference
step s6_g scripts/sfm_map_test.sh $S6 r1119b6 r061g6 "$GPU" --retrieval 20

# 3. scan #3 downstream on the three copies (same current code, same split), then off-path scores
for t in r061c1 r061c2 r061g; do
    k=s3_${t#r061}; ok "$k" || { say "skip downstream $t (map step failed)"; continue; }
    step "full_$t" scripts/run_full.sh $S3 $t --from export -- "${RECIPE[@]}" --split $S3/offpath_test.txt
    ok "full_$t" && step "eval_$t" "$MM" run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py \
        --work $S3/work_${t}_sfm --out $S3/work_${t}_sfm/gs_$t/eval_offpath --models $t=$S3/work_${t}_sfm/gs_$t/splat.ply
done

# 4. scan #6 CPU repeat (noise on the large scan), then compare
step s6_c2 scripts/sfm_map_test.sh $S6 r1119b6 r061c6b "$CPU" --retrieval 20
step s6_cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan6.json \
    --runs r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm g6=$S6/work_r061g6_sfm
say "R-061 series end; ok: ${!OK[*]}"
