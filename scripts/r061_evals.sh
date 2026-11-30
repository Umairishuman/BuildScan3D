#!/usr/bin/env bash
# R-061 error 11: run_full.sh ends with exit 1 after "all done" when its GPU monitor subshell has died (set -e +
# pipefail: the train.log grep finds no step line at the start of training), so r061_series.sh logged the scan #3
# downstream runs as FAILED and skipped eval_offpath. This runs the three evals after r061_extra.sh has finished.
#   screen -dmS r061e bash -c 'scripts/r061_evals.sh; echo "[finished: press Enter to close]"; read'
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
MM=$HOME/.local/bin/micromamba
S3=dataset/scan_003_6de634cbb8b2; OUT=dataset/r061
exec > >(tee -a "$OUT/evals.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
say "waiting for 'R-061 extra end' in $OUT/extra.log"
until [[ -f $OUT/extra.log ]] && grep -q "R-061 extra end" "$OUT/extra.log"; do sleep 60; done
for t in r061c1 r061c2 r061g; do
    M=$S3/work_${t}_sfm/gs_$t
    grep -q "^=== all done" "$M/run_full.log" 2>/dev/null || { say "skip $t: run_full did not reach 'all done'"; continue; }
    say "=== eval_$t"
    "$MM" run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py \
        --work $S3/work_${t}_sfm --out $M/eval_offpath --models $t=$M/splat.ply
    say "=== eval_$t exit $?"
done
say "R-061 evals end"
