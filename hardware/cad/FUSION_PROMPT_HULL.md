# Fusion prompt: put the new hull into the walker design

The 2026-12 redesign replaces the tub chassis (and, if the chosen hull says so, the deck and the
battery tray) with a sci-fi hull modelled in CadQuery. The legs, cranks, couplers, sprockets, chains,
bearings, posts and motors stay as the Fusion scripts build them. This prompt brings the hull into
`model/jansen-walker.f3d` so Fusion stays the full assembly for motion studies, interference checks
and the turntable video.

**Run it only after the hull is finished** (stage B of `docs/design/2026-12-redesign.md`: the files
below exist and `hardware/cad/hull/check.py` passes). Before you start, commit or stash your own
edits in `hardware/cad/fusion/` (`walker_assembly.py`, `walker_video.py`): this prompt changes
`walker_parts_body.py`, `walker_assembly.py` and `walker_export.py`.

**Stage B is done (2026-12-22):** the chosen hull is E Vanguard with D Hauler's open spine
([`docs/design/2026-12-stage-b-vanguard.md`](../../docs/design/2026-12-stage-b-vanguard.md)).
`replaces.txt` reads `chassis` and `deck`; the battery tray stays the Fusion part, coloured black.
The import is `step/1-body/hull_assembly.step` (21 bodies, robot frame). The optional voice parts
and the eye display are not in it.

## The contract the hull keeps

- Source: `hardware/cad/hull/` (CadQuery). Outputs: one STEP and one STL per printed hull piece,
  `hardware/cad/step/1-body/hull_<piece>.step` and `hardware/cad/stl/1-body/hull_<piece>.stl`
  (the STL in print orientation), plus `hardware/cad/step/1-body/hull_assembly.step` with every
  piece in place.
- `hull_assembly.step` is in the walker's robot frame (FUSION_PROMPT.md, "Coordinate frame"):
  origin on the centre line midway between the axles at axle height, +X forward, +Y left, +Z up,
  millimetres. The pieces drop into the design with no transform.
- `hardware/cad/hull/replaces.txt` lists the Fusion bodies the hull replaces (for example
  `chassis`, `deck`, `battery_tray`), one per line. Everything else is still built by Fusion.
- Every functional interface of the old chassis is reproduced exactly: bearing seats (with the
  diameter in `hardware/params.toml`), post holes, motor cradle faces, deck and board mounts, switch cut-out. The
  hull's `check.py` proves this against the old chassis STEP.

## Prompt (paste into Claude Desktop with the Fusion connector)

```text
You are updating an existing Autodesk Fusion design that is built entirely by Python scripts.
Repository: potro (formerly jansen-walker). Scripts: hardware/cad/fusion/ (entry point build_walker.py; parts in
walker_parts_body.py, walker_parts_leg.py, walker_parts_drive.py; assembly and joints in
walker_assembly.py; checks in walker_checks.py; exports in walker_export.py). Read
hardware/cad/FUSION_PROMPT.md (the original design brief) and hardware/cad/FUSION_PROMPT_HULL.md
(this change) before touching anything.

Goal: the body parts listed in hardware/cad/hull/replaces.txt are no longer modelled by the
scripts; they are imported from the CadQuery hull, hardware/cad/step/1-body/hull_assembly.step,
which is already in the robot frame (origin midway between the axles at axle height, +X forward,
+Y left, +Z up, mm). Nothing else in the design may change: legs, cranks, couplers, sprockets,
chains, bearings, posts, motors and every linkage parameter stay exactly as built today.

Do this:
1. In walker_params.py add a script setting USE_HULL = True and HULL_STEP pointing at
   ../step/1-body/hull_assembly.step (relative to the fusion folder). Keep the old tub code path:
   USE_HULL = False must rebuild today's design unchanged.
2. In walker_parts_body.py: when USE_HULL is true, the functions for the replaced bodies import
   their pieces from HULL_STEP into the same components (same component names as today, so
   walker_assembly.py's keys still resolve) instead of modelling them. Import with the
   ImportManager STEP options into the target component, do not move or scale the bodies, and
   name each body after its hull piece (hull_<piece>). Bodies of the hull that replace nothing
   (new pieces) go into a new component "hull".
3. In walker_assembly.py: the chassis component stays grounded and keeps every joint (the crank
   revolutes and the fixed-pivot revolutes take their origins from the skeleton, not from the
   body, so they must not move; verify each joint origin is unchanged to 0.01 mm). Set the colour
   of each hull body from the colour it carries in hull_assembly.step (also the "spool" of each
   piece in hardware/cad/hull/pieces.json: white armour, black keel, deck and spine, orange,
   yellow and ice-blue details), the battery tray black and the legs orange. Do not edit the turntable code in walker_video.py.
4. Rebuild with build_walker.py. Run walker_checks.py and walker_tests.py: every check that passed
   before must pass. Then run Fusion's interference check on the whole assembly at crank angles
   0, 45, 90 ... 315 degrees (walker_state can set crank_angle): no hull body may touch a leg, a
   crank, a chain or a post; report the smallest clearance you find (the hull's own sweep says at
   least 4 mm to the legs and 6 mm to the chains).
5. Report mass and centre of mass of the whole walker from Fusion's physical properties and compare
   them with hardware/cad/CAD_REPORT.md.
6. In walker_export.py: when USE_HULL is true, do not export STL/STEP for the replaced bodies (the
   CadQuery files are the print files); export everything else as before. Re-save
   model/jansen-walker.f3d and export model/walker-assembly.step.
7. Write what you changed and the check results at the end of hardware/cad/CAD_REPORT.md under
   "Hull in Fusion (date)". Do not touch anything under hardware/cad/hull/, stl/1-body/hull_* or
   step/1-body/hull_*: those come from CadQuery.

If an import lands offset or rotated, stop and report the offset instead of moving the bodies by
hand: the fix belongs in the CadQuery export, not in Fusion.
```

## After Fusion

- `git diff hardware/cad/fusion/` should show only the hull switch, the import path and the colour
  map. Commit it with the re-saved `model/jansen-walker.f3d` and `model/walker-assembly.step`.
- Re-render the manual pictures (`docs/manual`, `LATEX_IMAGE=cv-latex-es ./build.sh`): they are
  made from `walker-assembly.step`.
