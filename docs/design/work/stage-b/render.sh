#!/usr/bin/env bash
# Colour renders of the walker with the Vanguard hull (Blender, Cycles). From the repository root:
#   docs/design/work/stage-b/render.sh            all pictures (a few minutes on an M3)
#   SAMPLES=32 docs/design/work/stage-b/render.sh  quick drafts
# Writes docs/design/img/hull-{hero,side,top,back,stride,eye}.png. Scratch meshes go to OUT.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "${HERE}/../../../.." && pwd)"
OUT="${OUT:-$(mktemp -d)}"
IMG="${REPO}/docs/design/img"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
STRIDE="${STRIDE:-90}"
cd "${REPO}"
CAD=(uv run --python 3.12 --with cadquery --with fonttools --with shapely python hardware/cad/hull/build.py)
"${CAD[@]}" --render "${OUT}/base" > /dev/null
"${CAD[@]}" --render "${OUT}/eye" --with eye > /dev/null
uv run --python 3.12 --with pyvista --with numpy --with scipy python "${HERE}/pose_meshes.py" \
  "${OUT}/base" "${OUT}/stride" "${STRIDE}"
cat > "${OUT}/job.json" <<JSON
{"mesh": "${OUT}/base", "samples": ${SAMPLES:-160}, "light": ${LIGHT:-0.5}, "shots": [
 {"out": "${IMG}/hull-hero.png", "az": 38, "el": 20, "size": [1600, 1000], "fill": 0.82, "lens": 70},
 {"out": "${IMG}/hull-side.png", "az": 90, "el": 4, "size": [1400, 900], "fill": 0.86, "lens": 100},
 {"out": "${IMG}/hull-top.png", "az": 180, "el": 88, "size": [1000, 1200], "fill": 1.3, "lens": 100},
 {"out": "${IMG}/hull-back.png", "az": 215, "el": 22, "size": [1400, 1000], "fill": 0.82, "lens": 70},
 {"out": "${IMG}/hull-stride.png", "az": 140, "el": 14, "size": [1400, 1000], "fill": 0.82, "lens": 70,
  "mesh": "${OUT}/stride"},
 {"out": "${IMG}/hull-eye.png", "az": 24, "el": 12, "size": [1200, 900], "fill": 0.7, "lens": 85,
  "target": "head", "mesh": "${OUT}/eye"}]}
JSON
"${BLENDER}" -b --factory-startup -P "${HERE}/render_blender.py" -- "${OUT}/job.json" > "${OUT}/blender.log" 2>&1 \
  || { tail -30 "${OUT}/blender.log"; exit 1; }
echo ">> pictures in ${IMG}/hull-*.png, scratch in ${OUT}"
