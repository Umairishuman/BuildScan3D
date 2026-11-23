#!/usr/bin/env bash
# R-116: test of sfm_colmap.py's GPU out-of-memory fallback (feature/gpu-oom-fallback), after the R-109 failure.
# Runs from this worktree (its sfm_colmap.py), on the main checkout's datasets. Waits for the r105 / r109 / r114 series.
#   1. tests/test_sfm_gpu_fallback.py with a tiny runner (no pytest in the project envs; CI runs it with pytest)
#   2. R-109's setup again: VRAM pre-filled so ~8 GB stays free, scan #6 map stage with D-092's T1 options
#      (--GlobalMapper.ba_ceres_use_gpu 0); expected: GP fails on the GPU, the map step reruns on the CPU, a model.
#      Then compare_sfm.py against R-059 / r061c6b (CPU) and R-105 (T1).
#   screen -dmS r116 bash -c 'cd ../BuildScan3D-wt-gpufallback && scripts/r116_fallback_test.sh; echo "[finished: press Enter]"; read'
set -uo pipefail
WT=$(cd "$(dirname "$0")/.." && pwd); cd "$WT"
MAIN=${MAIN:-$(cd "$WT/../BuildScan3D" && pwd)}
GPU=$HOME/micromamba/envs/bs-colmap2/bin/colmap
PY=$HOME/micromamba/envs/bs-system/bin/python
TPY=$HOME/micromamba/envs/bs-ns/bin/python
S6=$MAIN/dataset/scan_006_1e457a214ce1
OUT=$MAIN/dataset/r116; mkdir -p "$OUT"
exec > >(tee -a "$OUT/series.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
busy() { pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|^[^ ]*python[^ ]* -u src/arcore3dgs/(run_v8|train_[a-z0-9_]*)\.py" >/dev/null; }
freegb() { free -g | awk '/^Mem/{print $7}'; }

say "R-116, worktree $WT @ $(git rev-parse --short HEAD); waiting for the r105 / r109 / r114 series and pipeline jobs"
while pgrep -f "^bash scripts/r1(05|09|14)_series\.sh" >/dev/null || busy || (( $(freegb) < 25 )); do sleep 60; done
say "ready: free RAM $(freegb) GB, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"

say "=== unit test"
"$PY" - <<'EOF'
import pathlib, sys, tempfile, traceback, types
m = types.ModuleType("pytest"); m.fixture = lambda f: f; sys.modules["pytest"] = m
sys.path.insert(0, "tests")
import test_sfm_gpu_fallback as t
bad = 0
for name in [n for n in dir(t) if n.startswith("test_")]:
    try:
        getattr(t, name)(t.setup(pathlib.Path(tempfile.mkdtemp())))
        print("PASS", name)
    except Exception:
        bad += 1; print("FAIL", name); traceback.print_exc()
sys.exit(bad)
EOF
say "=== unit test exit $?"

say "=== real run: filler + map stage"
"$TPY" -u - <<'EOF' > "$OUT/filler.log" 2>&1 &
import time, torch
free, total = torch.cuda.mem_get_info()
x = torch.empty(max(free - 8 * 1024**3, 0), dtype=torch.uint8, device="cuda"); x.fill_(1); torch.cuda.synchronize()
f2, _ = torch.cuda.mem_get_info()
print(f"filler holds {x.numel()/2**20:.0f} MiB; GPU free now {f2/2**20:.0f} MiB of {total/2**20:.0f}", flush=True)
while True: time.sleep(30)
EOF
FILL=$!; trap 'kill $FILL 2>/dev/null || true' EXIT
i=0; until grep -q "filler holds" "$OUT/filler.log" 2>/dev/null; do sleep 2; (( ++i > 60 )) && { say "filler did not start"; exit 1; }; done
say "$(cat "$OUT/filler.log")"
timeout 150m scripts/sfm_map_test.sh $S6 r1119b6 r116fb "$GPU" --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"
rc=$?; (( rc == 124 )) && { pkill -f work_r116fb; sleep 10; pkill -9 -f work_r116fb; }
kill $FILL 2>/dev/null; say "=== real run exit $rc (124 = 150 min limit); filler stopped"
W=$S6/work_r116fb_sfm
ls -la $W/gpu_fallback.json $W/global_mapper_gpu_failed.log 2>&1; cat $W/gpu_fallback.json 2>/dev/null
[[ -f $W/frames.json ]] && "$PY" src/arcore3dgs/compare_sfm.py --out $OUT/compare_r116.json --runs \
    r059=$S6/work_r1119b6_sfm c6b=$S6/work_r061c6b_sfm t1=$S6/work_r105t1_sfm fb=$W
say "R-116 end"
