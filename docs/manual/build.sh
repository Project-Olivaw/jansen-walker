#!/usr/bin/env bash
#
# Rebuilds the assembly manual: pictures, README.md and the PDF.
#   ./build.sh            everything
#   ./build.sh docs       text and PDF only (pictures unchanged)
# Needs uv (https://docs.astral.sh/uv/) for the pictures and Docker for the PDF.
# LATEX_IMAGE: any image with XeLaTeX and latexmk (default texlive/texlive).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../.." && pwd)"
IMAGE="${LATEX_IMAGE:-texlive/texlive:latest}"
cd "${HERE}/tools"

if [[ "${1:-all}" != "docs" ]]; then
  MESH="$(mktemp -d)"
  PY=(uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy python)
  "${PY[@]}" step2mesh.py "${ROOT}/hardware/cad/model/walker-assembly.step" "${MESH}" >/dev/null
  "${PY[@]}" render_all.py "${MESH}" "${HERE}/img" "${ROOT}/hardware/cad/stl"
  rm -rf "${MESH}"
fi

python3 build_docs.py
docker run --rm -v "${HERE}:/work" -w /work/latex --entrypoint latexmk "${IMAGE}" \
  -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex >/dev/null || {
  echo "LaTeX error. Last lines of the log:" >&2
  grep -n -A3 -E '^\./.*:[0-9]+:|^! ' "${HERE}/latex/main.log" | head -40 >&2
  exit 1
}
cp "${HERE}/latex/main.pdf" "${HERE}/jansen-walker-assembly-manual.pdf"
echo ">> PDF: docs/manual/jansen-walker-assembly-manual.pdf"
