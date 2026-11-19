#!/usr/bin/env bash
# R-061 follow-up: a third CPU run and a second GPU run of the scan #3 map stage, so the CPU-vs-CPU noise and the
# GPU-vs-GPU repeatability rest on more than two runs (two CPU runs left the reprojection error and the size ratio
# at the edge of their spread, 2026-11-19). Waits for r061_series.sh to log its end, then runs one step at a time.
#   screen -dmS r061x bash -c 'scripts/r061_extra.sh; echo "[finished: press Enter to close]"; read'
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
CPU=$HOME/micromamba/envs/bs-colmap/bin/colmap
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
S3=dataset/scan_003_6de634cbb8b2; OUT=dataset/r061
exec > >(tee -a "$OUT/extra.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
say "waiting for 'R-061 series end' in $OUT/series.log"
until grep -q "R-061 series end" "$OUT/series.log"; do sleep 60; done
say "series ended; extra runs start"
scripts/sfm_map_test.sh $S3 r1112 r061c3 "$CPU" --retrieval 20; say "c3 exit $?"
scripts/sfm_map_test.sh $S3 r1112 r061g2 "$GPU" --retrieval 20; say "g2 exit $?"
"$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan3_all.json \
    --runs c1=$S3/work_r061c1_sfm c2=$S3/work_r061c2_sfm c3=$S3/work_r061c3_sfm g=$S3/work_r061g_sfm g2=$S3/work_r061g2_sfm
say "R-061 extra end"
