#!/usr/bin/env bash
# Step 3.19 tests T5 - T8 (COMPLETION_PLAN "Step 3.19 in detail"); starts after scripts/r105_series.sh (T0 - T4) ends.
#   T6  R-110  scan #7 map stage on the GPU (VRAM model: peak VRAM vs observations, with scan #3 / #6)   tag r110g7
#   T5  R-109  scan #6 GP on the GPU with the VRAM pre-filled so only ~8 GB stays free (like the RTX 3070):
#              crash, error or silent CPU fallback? Filler = torch tensor in bs-ns; map stage only, 90 min limit  r109v8
#   T7  R-111  scan #6, --GlobalMapper.keep_max_num_tracks 400000 (scan #6 keeps 752,167 tracks)              r111k4
#       R-112  scan #6, --GlobalMapper.keep_max_num_tracks 200000                                             r112k2
#   T8  R-113  scan #6 all CPU with GLOG_v=2 (Ceres full report: why CPU GP uses one of 28 threads)           r113c
# Scan #6 tests run on copies of R-059's database (work_r1119b6), scan #7 on a copy of R-040's (work_r1118); binary
# bs-colmap2. One GPU job at a time; each waits for no other pipeline job and >= 25 GB free RAM (R-058 OOM).
#   screen -dmS r109 bash -c 'scripts/r109_series.sh; echo "[finished: press Enter]"; read'
# Log: dataset/r109/series.log (gitignored), free RAM every minute in dataset/r109/ram.log.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
TPY=$HOME/micromamba/envs/bs-ns/bin/python
S6=dataset/scan_006_1e457a214ce1; S7=dataset/scan_007_e6d4f090f88e
OUT=dataset/r109; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
declare -A OK
step() {   # step <name> <command...>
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

say "r109 series (T5 - T8), commit $(git rev-parse --short HEAD); waiting for scripts/r105_series.sh and pipeline jobs"
while pgrep -f "^bash scripts/r105_series\.sh" >/dev/null || busy; do sleep 60; done
( while true; do echo "$(date '+%F %T') $(free -m | awk '/^Mem/{print $3, $7}')" >> "$OUT/ram.log"; sleep 60; done ) &
RAMPID=$!; FILLPID=; trap 'kill $RAMPID $FILLPID 2>/dev/null || true' EXIT

# T6: scan #7 on the GPU
map t6 scripts/sfm_map_test.sh $S7 r1118 r110g7 "$GPU" --retrieval 20

# T5: VRAM pre-filled so ~8 GB stays free
t5() {
    "$TPY" -u - <<'EOF' > "$OUT/filler.log" 2>&1 &
import time, torch
free, total = torch.cuda.mem_get_info()
leave = 8 * 1024**3
x = torch.empty(max(free - leave, 0), dtype=torch.uint8, device="cuda"); x.fill_(1); torch.cuda.synchronize()
f2, _ = torch.cuda.mem_get_info()
print(f"filler holds {x.numel()/2**20:.0f} MiB; GPU free now {f2/2**20:.0f} MiB of {total/2**20:.0f}", flush=True)
while True: time.sleep(30)
EOF
    FILLPID=$!
    local i=0; until grep -q "filler holds" "$OUT/filler.log" 2>/dev/null; do
        sleep 2; (( ++i > 60 )) && { say "filler did not start"; cat "$OUT/filler.log"; kill $FILLPID; return 1; }; done
    say "$(cat "$OUT/filler.log"); nvidia-smi: $(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader)"
    timeout 90m scripts/sfm_map_test.sh $S6 r1119b6 r109v8 "$GPU" --retrieval 20; local rc=$?
    if (( rc == 124 )); then   # timeout stops only the script: stop its sfm_colmap.py / colmap children too
        pkill -f "work_r109v8" ; sleep 10; pkill -9 -f "work_r109v8"; say "T5 hit the 90 min limit: children stopped"
    fi
    kill $FILLPID 2>/dev/null; wait $FILLPID 2>/dev/null; FILLPID=
    say "T5 map test exit $rc (124 = 90 min limit); filler stopped, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
    return $rc
}
map t5 t5

# T7: fewer tracks for global positioning
map t7a scripts/sfm_map_test.sh $S6 r1119b6 r111k4 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.keep_max_num_tracks 400000"
map t7b scripts/sfm_map_test.sh $S6 r1119b6 r112k2 "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.keep_max_num_tracks 200000"

# T8: all CPU, Ceres full report
map t8 env GLOG_v=2 scripts/sfm_map_test.sh $S6 r1119b6 r113c "$GPU" --retrieval 20 \
    --mapper_args="--GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0"

runs=(r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm g6=$S6/work_r061g6_sfm)
for t in r109v8 r111k4 r112k2 r113c; do [[ -f $S6/work_${t}_sfm/frames.json ]] && runs+=($t=$S6/work_${t}_sfm); done
step cmp "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan6_t5t8.json --runs "${runs[@]}"
[[ -f $S7/work_r110g7_sfm/frames.json ]] && step cmp7 "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_scan7.json \
    --runs r1118=$S7/work_r1118_sfm g7=$S7/work_r110g7_sfm
say "r109 series end; ok: ${!OK[*]}"
