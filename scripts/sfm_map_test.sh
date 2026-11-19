#!/usr/bin/env bash
# Rerun only the SfM map stage (then undistort + export) of an already processed scan on a COPY of its database,
# with a chosen COLMAP binary: CPU vs GPU (cuDSS) solver test, R-061 / D-078. Never touches the source folders.
#
#   scripts/sfm_map_test.sh <dataset_dir> <src_tag> <new_tag> <colmap_binary> [extra sfm_colmap.py args]
#   scripts/sfm_map_test.sh dataset/scan_003_6de634cbb8b2 r1112 r061c1 ~/micromamba/envs/bs-colmap/bin/colmap --retrieval 20
#
# Makes <dataset>/work_<new_tag>/ (copy of work_<src_tag>: frames.json + images) and <dataset>/work_<new_tag>_sfm/
# (copy of database.db), runs sfm_colmap.py --stage map, undistort, export with /usr/bin/time -v (wall time, peak
# RSS) while sampling GPU memory every 2 s, then `colmap model_analyzer`. Results in work_<new_tag>_sfm/r061/.
# Continue the pipeline afterwards with: scripts/run_full.sh <dataset_dir> <new_tag> --from export -- <run_v8 args>
# Refuses if the new folders exist or a pipeline run is going (FORCE=1 skips the run check only).
set -euo pipefail
[[ $# -ge 4 ]] || { sed -n 2,13p "$0"; exit 1; }
ROOT=$(cd "$(dirname "$0")/.." && pwd)
D=$(cd "$1" && pwd); SRC=$2; NEW=$3; BIN=$(readlink -f "$4"); shift 4
EXTRA=("$@")
PY=${PY:-$HOME/micromamba/envs/bs-system/bin/python}
W0=$D/work_$SRC; S0=$D/work_${SRC}_sfm; W=$D/work_$NEW; S=$D/work_${NEW}_sfm; R=$S/r061

[[ -x "$BIN" ]] || { echo "no colmap binary: $BIN"; exit 1; }
[[ -f "$S0/database.db" && -f "$W0/frames.json" ]] || { echo "source $S0/database.db or $W0/frames.json missing"; exit 1; }
[[ ! -e "$W" && ! -e "$S" ]] || { echo "refusing: $W or $S exists"; exit 1; }
if [[ "${FORCE:-0}" != 1 ]] && pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|^[^ ]*python[^ ]* -u src/arcore3dgs/run_v8\.py" >/dev/null; then
    echo "a pipeline run is going; not starting"; pgrep -af "^bash scripts/run_full\.sh" | cut -c1-160; exit 2
fi

mkdir -p "$R"
exec > >(tee -a "$R/test.log") 2>&1
say() { echo "[$(date '+%F %T')] $*"; }
say "sfm_map_test: dataset=$D src=$SRC new=$NEW bin=$BIN extra=${EXTRA[*]:-(none)} commit=$(git -C "$ROOT" rev-parse --short HEAD)"
"$BIN" -h 2>&1 | head -2
say "copy work_$SRC -> work_$NEW"; cp -a "$W0" "$W"
say "copy database.db ($(du -h "$S0/database.db" | cut -f1))"; cp -a "$S0/database.db" "$S/database.db"
cmp -s "$S0/database.db" "$S/database.db" && say "database copy identical (cmp)"

nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv,noheader -lms 2000 > "$R/gpu.csv" &
GPID=$!
trap 'kill $GPID 2>/dev/null || true' EXIT

for st in map undistort export; do
    say "stage $st"
    /usr/bin/time -v -o "$R/time_$st.txt" "$PY" "$ROOT/src/arcore3dgs/sfm_colmap.py" --work "$W" --out "$S" \
        --pairs arcore --colmap "$BIN" --stage "$st" "${EXTRA[@]}"
    grep -E "Elapsed \(wall|Maximum resident" "$R/time_$st.txt" | sed 's/^\s*/    /'
done
kill $GPID 2>/dev/null || true

"$BIN" model_analyzer --path "$S/sparse/0" > "$R/model_analyzer.log" 2>&1 || say "model_analyzer failed"
grep -vE "^\s*$" "$R/model_analyzer.log" | tail -12
grep -E "done in|cuDSS|CUDA" "$S/global_mapper.log" | sed 's/^/    /' | cut -c1-170
awk -F', ' '{gsub(/ MiB/,"",$2); if ($2+0>m) m=$2+0} END {print "    peak GPU memory used (whole GPU): " m " MiB"}' "$R/gpu.csv"
awk -F', ' '{gsub(/ %/,"",$3); if ($3+0>0) n++} END {print "    GPU samples with utilisation > 0: " n+0 " of " NR}' "$R/gpu.csv"
say "done: $S"
