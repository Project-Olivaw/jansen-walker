#!/usr/bin/env bash
# After a change of axle_seat_mm (627ZZ) or crank_pin_seat_mm (623ZZ) in hardware/params.toml: cuts the seats again in
# every part, renews the keel, and writes the print files. About five minutes, no Fusion. Needs uv and OrcaSlicer.
# A print file that you saved from OrcaSlicer is copied to <name>.owner.3mf first; git ignores those copies.
set -euo pipefail
cd "$(dirname "$0")"
PRINT=../print; KIT="$PRINT/olivaw_print"
UV=(uv run -q --python 3.12 --with cadquery)
python3 "$KIT/guard.py" 4 900 "${UV[@]}" python -B seats.py
python3 "$KIT/guard.py" 5 1200 "${UV[@]}" --with fonttools --with shapely python -B hull/build.py --only hull_keel
{ git -C "$PRINT" diff --name-only --relative -- '*.3mf' 2>/dev/null || true; } | while read -r f; do
  cp -n "$PRINT/$f" "$PRINT/${f%.3mf}.owner.3mf" || true
done
# the first bar j, alone: the test of the 623ZZ seat
(cd "$PRINT/orange-pla" && python3 ../olivaw_print/make.py one ../../cad/stl/4-legs/bar_j.stl --spool "orange PLA+" --use fit --infill 40% \
  && mv bar_j-orange-pla-fit.3mf first-bar-j.3mf)
"$PRINT/print.sh"
echo "Done. These texts name the sizes and are not changed by this script: CAD_REPORT.md, ../print/print.toml, ../../docs/manual/tools/content_a.py"
