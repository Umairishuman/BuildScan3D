#!/usr/bin/env bash
# Zaid's compression (src/splat_compress/v3_gpu) on a finished run: a second web bundle <capture>_<tag>_sog with .sog files
# next to the .spz one. Nothing is replaced: the format is not decided (OD-1).
#
#   scripts/compress_bundle.sh <dataset_dir> <tag> [extra bundle.py args, e.g. --set bundle.drop_fraction=0.1]
#   COMPRESS=sog scripts/run_full.sh <dataset_dir> <tag>      # the same, as the last step of a run
#
# Preset = option A of STATUS 7.10 (Zaid's recommendation, not a decision): SOG v2 (Spark 2.3.1 draws v3 wrongly, R-155),
# --sh-color-error 3, only splats that no scoring view sees are dropped. The scoring uses EVERY frame that is not held out:
# the config's default of 60 views drops splats other views need (R-153).
# report.json has the size and the loss against the original splat (20 held-out views). Needs the encoder once:
#   npm install --ignore-scripts --prefix tools/splat_transform @playcanvas/splat-transform@3.12.0     (Node >= 22, MIT)
set -euo pipefail
[[ $# -ge 2 ]] || { sed -n 2,14p "$0"; exit 1; }
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
D="$(cd "$1" && pwd)"; TAG="$2"; shift 2
cd "$ROOT"
S="$D/work_${TAG}_sfm"; M="$S/gs_${TAG}"; NAME="$(basename "$D")_${TAG}"
WEB="prototype/web-ui/public/scans/$NAME"
BIN="$ROOT/tools/splat_transform/node_modules/.bin/splat-transform"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 PYTHONPATH="$ROOT/src"
if [[ -x "$ROOT/nerfstudio-env/Scripts/python.exe" ]]; then    # Windows (Git Bash): native paths, the .cmd launcher
  PY=("$ROOT/nerfstudio-env/Scripts/python.exe" -u -W ignore)
  BIN="$(cygpath -m "$BIN").cmd"; PYTHONPATH="$(cygpath -w "$ROOT/src")"
else
  export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
  PY=("${BUILDSCAN_MAMBA:-$HOME/.local/bin/micromamba}" run -n bs-ns python -u -W ignore)
fi
for f in "$BIN" "$M/splat.ply" "$M/semantic_v10/labels.npy" "$S/frames.json" "$WEB/scan.json"; do
  [[ -f "$f" ]] || { echo "compress_bundle: missing $f" >&2; exit 1; }
done
mkdir -p "${WEB}_sog"
"${PY[@]}" -m splat_compress.v3_gpu.bundle "$M/splat.ply" "$M/semantic_v10" "${WEB}_sog" --frames-json "$S/frames.json" \
  --device cuda --set bundle.format=sog --set bundle.template="$WEB" --set write.sog.bin="$BIN" \
  --set write.sog.sh_color_error=3 --set significance.stride=1 --set significance.max_views=0 \
  --set significance.exclude_eval_views=true "$@"
