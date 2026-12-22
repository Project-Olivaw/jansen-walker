#!/usr/bin/env bash
# Builds, checks and draws the round-two concepts of docs/design/2026-12-redesign.md.
#   ./run.sh                 all three concepts, round one's B for the hero, sheet and hero pictures
#   ./run.sh quick d         one concept: build and two preview pictures only
# Scratch output goes to $JW_OUT (default: a temp folder); pictures go to docs/design/img/.
# Nothing under hardware/ is written.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(git -C "${HERE}" rev-parse --show-toplevel)"
export JW_OUT="${JW_OUT:-$(mktemp -d)}"
IMG="${HERE}/../../img"
CQ=(uv run --python 3.12 --with cadquery --with fonttools --with shapely python)
VIEW=(uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy --with scipy python)
cd "${HERE}"

mesh() {   # <key>: STEP of one concept -> meshes
  "${VIEW[@]}" "${ROOT}/docs/manual/tools/step2mesh.py" "${JW_OUT}/concept_$1.step" "${JW_OUT}/mesh_$1" >/dev/null
}
[[ -f "${JW_OUT}/mesh/index.json" ]] || \
  "${VIEW[@]}" "${ROOT}/docs/manual/tools/step2mesh.py" "${ROOT}/hardware/cad/model/walker-assembly.step" "${JW_OUT}/mesh" >/dev/null
[[ -f "${JW_OUT}/envelope.npz" ]] || "${VIEW[@]}" envelope.py "${JW_OUT}/mesh" "${JW_OUT}/envelope.npz"

if [[ "${1:-}" == "quick" ]]; then
  shift
  "${CQ[@]}" build2.py "${JW_OUT}" "$@"
  for k in "$@"; do mesh "$k"; "${VIEW[@]}" check2.py quick "${JW_OUT}" "$k"; done
  "${VIEW[@]}" render2.py "${JW_OUT}/mesh" "${JW_OUT}/preview" quick "$@"
  echo ">> previews: ${JW_OUT}/preview"
  exit 0
fi

KEYS=(d e f)
"${CQ[@]}" build2.py "${JW_OUT}" proof "${KEYS[@]}" b
"${VIEW[@]}" "${ROOT}/docs/manual/tools/step2mesh.py" "${JW_OUT}/new_material.step" "${JW_OUT}/mesh_new" >/dev/null
for k in "${KEYS[@]}" b; do
  mesh "$k"
  "${VIEW[@]}" check2.py full "${JW_OUT}" "$k"
done
"${VIEW[@]}" render2.py "${JW_OUT}/mesh" "${IMG}" views "${KEYS[@]}"
"${VIEW[@]}" render2.py "${JW_OUT}/mesh" "${IMG}" sheet "${KEYS[@]}"
"${VIEW[@]}" render2.py "${JW_OUT}/mesh" "${IMG}" hero "${FAVOURITE:-e}" b
"${VIEW[@]}" render2.py "${JW_OUT}/mesh" "${IMG}" voice "${KEYS[@]}"
{ "${VIEW[@]}" summary.py "${JW_OUT}" "${KEYS[@]}"; echo; "${VIEW[@]}" summary.py "${JW_OUT}" voice "${KEYS[@]}"
  for k in "${KEYS[@]}"; do echo; "${VIEW[@]}" summary.py "${JW_OUT}" parts "$k"; done; } > "${JW_OUT}/summary.md"
echo ">> scratch: ${JW_OUT}"
