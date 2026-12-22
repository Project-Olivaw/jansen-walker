"""Slice every hull STL with OrcaSlicer's command line (if it is installed), supports off, and
collect what the slicer warns about: floating regions (a piece that needs supports), empty layers
(a piece that falls apart). Run from the repository root after build.py:

    python3 hardware/cad/hull/slicecheck.py

The printer is described by plain settings written here (220 x 220 bed, 0.4 mm nozzle, 0.2 mm
layers, four walls, 40 % infill, no supports), not the owner's Orca presets, so the result does
not depend on a local setup. Writes hardware/cad/hull/slicecheck.json.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ORCA = "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"
MACHINE = {"type": "machine", "name": "plain 220", "from": "user", "printer_technology": "FFF", "gcode_flavor": "klipper",
           "printable_area": ["0x0", "220x0", "220x220", "0x220"], "printable_height": "240",
           "nozzle_diameter": ["0.4"], "printer_settings_id": "plain 220", "version": "2.5.4.0"}
PROCESS = {"type": "process", "name": "plain 0.2", "from": "user", "layer_height": "0.2",
           "initial_layer_print_height": "0.2", "enable_support": "0", "wall_loops": "4",
           "sparse_infill_density": "40%", "print_settings_id": "plain 0.2", "version": "2.5.4.0"}
FILAMENT = {"type": "filament", "name": "plain PLA", "from": "user", "filament_type": ["PLA"],
            "filament_settings_id": ["plain PLA"], "filament_diameter": ["1.75"], "version": "2.5.4.0"}
WATCH = ("floating regions", "empty layers", "needs support", "can't be printed", "can’t be printed")


def slice_one(stl, work):
    stl = os.path.abspath(stl)
    log = os.path.join(work, os.path.basename(stl) + ".log")
    cmd = [ORCA, "--debug", "3", "--logfile", log, "--datadir", os.path.join(work, "data"),
           "--load-settings", "machine.json;process.json", "--load-filaments", "filament.json",
           "--slice", "0", "--outputdir", os.path.join(work, "out"), stl]
    for _ in range(2):                  # the Orca command line hangs now and then under load: one retry
        try:
            r = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=300)
            break
        except subprocess.TimeoutExpired:
            r = None
    if r is None:
        return dict(sliced=False, warnings=["the slicer timed out twice"])
    text = open(log, errors="ignore").read() if os.path.exists(log) else r.stdout + r.stderr
    warn = sorted({line.split("warnings:")[-1].strip() if "warnings:" in line else line.strip()
                   for line in text.splitlines() if any(w in line for w in WATCH)})
    return dict(sliced=r.returncode == 0, warnings=warn)


def main():
    if not os.path.exists(ORCA):
        print("not sliced: OrcaSlicer is not installed")
        return 0
    work = tempfile.mkdtemp(prefix="hull-slice-")
    os.makedirs(os.path.join(work, "data", "system"))
    os.makedirs(os.path.join(work, "out"))
    for name, d in (("machine", MACHINE), ("process", PROCESS), ("filament", FILAMENT)):
        json.dump(d, open(os.path.join(work, name + ".json"), "w"))
    res = {}
    for stl in sorted(glob.glob(os.path.join(ROOT, "hardware/cad/stl/1-body/hull_*.stl"))):
        res[os.path.basename(stl)[:-4]] = r = slice_one(stl, work)
        print("%-24s %s %s" % (os.path.basename(stl)[:-4], "sliced" if r["sliced"] else "FAILED",
                               "; ".join(r["warnings"]) or "no warnings"))
    ver = subprocess.run([ORCA, "--help"], capture_output=True, text=True).stdout.split(":")[0].strip()
    json.dump(dict(slicer=ver, settings="0.2 mm layers, 4 walls, 40 % infill, supports off", pieces=res),
              open(os.path.join(HERE, "slicecheck.json"), "w"), indent=1)
    bad = [k for k, r in res.items() if not r["sliced"] or r["warnings"]]
    print("slicer: " + ("every piece sliced without supports and without warnings" if not bad else
                        "warnings on " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
