#!/usr/bin/env bash
# Build COLMAP 4.2.0 against Ceres 2.3 (CUDA + cuDSS) into the micromamba env bs-colmap2 (D-078). EXPERIMENT:
# bs-colmap and run_full.sh are not touched. Since D-082 (2026-11-30) toolpaths.colmap() uses this build when it exists.
#
#   scripts/build_colmap_cudss.sh            # create env if missing, download, configure, build, install, check
#   JOBS=4 scripts/build_colmap_cudss.sh     # fewer parallel compile jobs (less RAM)
#   STEP=env scripts/build_colmap_cudss.sh   # only create the env (no compile)
#
# Env vars: ENV_NAME (bs-colmap2), JOBS (6), CUDA_ARCH (89 = RTX 4000 Ada / 40xx; 86 = RTX 30xx), STEP (all|env).
# The compile refuses to start while a pipeline run is going (STEP=env does not) (R-058 died of OOM next to parallel work); FORCE=1 overrides.
# Log: tools/colmap2-build/build-<timestamp>.log
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ENV_NAME=${ENV_NAME:-bs-colmap2}
MAMBA=${MAMBA_EXE:-$(command -v micromamba || echo "$HOME/.local/bin/micromamba")}
MAMBA_ROOT=${MAMBA_ROOT_PREFIX:-$HOME/micromamba}
PREFIX=$MAMBA_ROOT/envs/$ENV_NAME
JOBS=${JOBS:-6}
CUDA_ARCH=${CUDA_ARCH:-89}
STEP=${STEP:-all}
VERSION=4.2.0
SHA256=b61731fb1a4a33609e64fb353fe589d483be6a73878a5965b7d32ae23fb22fc5   # github.com/colmap/colmap 4.2.0 tarball, 2026-11-19
WORK=$ROOT/tools/colmap2-build
SRC=$WORK/colmap-$VERSION
BUILD=$WORK/build-$VERSION
mkdir -p "$WORK"
LOG=$WORK/build-$(date +%Y%m%d-%H%M%S).log
exec > >(tee -a "$LOG") 2>&1

say() { echo "[$(date +%H:%M:%S)] $*"; }


say "env $ENV_NAME at $PREFIX"
if [[ ! -x "$PREFIX/bin/cmake" ]]; then
    say "creating $ENV_NAME from envs/linux/colmap2.yml"
    "$MAMBA" create -y -r "$MAMBA_ROOT" -f "$ROOT/envs/linux/colmap2.yml"
fi
"$MAMBA" list -r "$MAMBA_ROOT" -n "$ENV_NAME" | grep -E "^\s*(ceres-solver|libcudss|cuda-version|cuda-nvcc|suitesparse|eigen) " || true
[[ "$STEP" == env ]] && { say "STEP=env: done"; exit 0; }

# the compile uses many cores and GBs of RAM: never next to a pipeline run (the env step above only downloads)
if [[ "${FORCE:-0}" != 1 ]] && pgrep -f "^[^ ]*colmap (global_mapper|mapper|patch_match_stereo)|^bash scripts/run_full\.sh|run_v8\.py --dataset" >/dev/null; then
    say "a pipeline run is going (pgrep matched); not starting. Wait for it, or FORCE=1."
    pgrep -af "^bash scripts/run_full\.sh|run_v8\.py --dataset" | cut -c1-160
    exit 2
fi

if [[ ! -d "$SRC" ]]; then
    TAR=$WORK/colmap-$VERSION.tar.gz
    [[ -f "$TAR" ]] || curl -fL -o "$TAR" "https://github.com/colmap/colmap/archive/refs/tags/$VERSION.tar.gz"
    echo "$SHA256  $TAR" | sha256sum -c -
    tar -C "$WORK" -xzf "$TAR"
fi

run() { "$MAMBA" run -r "$MAMBA_ROOT" -n "$ENV_NAME" "$@"; }

say "configure (CUDA arch $CUDA_ARCH, GUI / OpenGL / CGAL off, conda PoseLib / faiss / ONNX)"
run cmake -S "$SRC" -B "$BUILD" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$PREFIX" \
    -DCMAKE_PREFIX_PATH="$PREFIX" \
    -DCMAKE_CUDA_COMPILER="$PREFIX/bin/nvcc" \
    -DCMAKE_CUDA_ARCHITECTURES="$CUDA_ARCH" \
    -DCUDA_ENABLED=ON -DGUI_ENABLED=OFF -DOPENGL_ENABLED=OFF -DCGAL_ENABLED=OFF \
    -DTESTS_ENABLED=OFF -DCCACHE_ENABLED=OFF \
    -DFETCH_POSELIB=OFF -DFETCH_FAISS=OFF -DFETCH_ONNX=OFF \
    -DCMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES="$PREFIX/include/onnxruntime/core/session"   # conda onnxruntime-cpp exports include/onnxruntime only; keeps the activation CXXFLAGS (R-061)
grep -E "^(Ceres_VERSION|CERES_VERSION|CUDAToolkit_VERSION|CMAKE_CUDA_ARCHITECTURES)" "$BUILD/CMakeCache.txt" || true

say "build with $JOBS jobs"
time run cmake --build "$BUILD" -j "$JOBS"
run cmake --install "$BUILD"

say "checks"
"$PREFIX/bin/colmap" -h 2>&1 | head -3
echo "linked:"; ldd "$PREFIX/bin/colmap" | grep -E "ceres|cudss|cholmod|cusparse" || true
grep -hE "define CERES_(VERSION_(MAJOR|MINOR|REVISION)|NO_CUDA|NO_CUDSS|USE_CUDA)" \
    "$PREFIX"/include/ceres/internal/config.h "$PREFIX"/include/ceres/version.h 2>/dev/null || true
say "done; log $LOG"
