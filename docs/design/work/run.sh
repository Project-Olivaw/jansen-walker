#!/usr/bin/env bash
# Builds, checks and draws the shell concepts of docs/design/2026-12-redesign.md.
#   ./run.sh            all three concepts
#   ./run.sh a          one concept (no contact sheet)
# Scratch output (STEP files, meshes, check results) goes to $JW_OUT (default: a temp folder);
# the pictures go to docs/design/img/. Nothing under hardware/ is written.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(git -C "${HERE}" rev-parse --show-toplevel)"
export JW_OUT="${JW_OUT:-$(mktemp -d)}"
KEYS=("${@:-a b c}")
read -r -a KEYS <<< "${KEYS[*]}"
CQ=(uv run --python 3.12 --with cadquery python)
VIEW=(uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy --with scipy python)
cd "${HERE}"

[[ -f "${JW_OUT}/mesh/index.json" ]] || \
  "${VIEW[@]}" "${ROOT}/docs/manual/tools/step2mesh.py" "${ROOT}/hardware/cad/model/walker-assembly.step" "${JW_OUT}/mesh" >/dev/null
"${CQ[@]}" build.py "${JW_OUT}" "${KEYS[@]}"
for k in "${KEYS[@]}"; do
  "${VIEW[@]}" "${ROOT}/docs/manual/tools/step2mesh.py" "${JW_OUT}/concept_${k}.step" "${JW_OUT}/mesh_${k}" >/dev/null
  "${VIEW[@]}" check.py "${JW_OUT}/mesh" "${JW_OUT}/mesh_${k}" "${JW_OUT}/concept_${k}.json" "${JW_OUT}/check_${k}.json"
done
"${VIEW[@]}" render.py "${JW_OUT}/mesh" "${HERE}/../img" "${KEYS[@]}"
echo ">> scratch: ${JW_OUT}"
