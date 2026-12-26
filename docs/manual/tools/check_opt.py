"""Is anything optional missing in the manual? Run: python3 docs/manual/tools/check_opt.py (no packages, no Docker).

1. Every optional part, screw, wire and pin of the project is named inside a yellow square or on the page that lists the
   options. The list comes from the project's own files where they have one (print.toml, hull/check.json), and from here.
2. olivaw-fw names every pin of this list, if olivaw-fw lies next to this repository.
3. The normal steps know nothing of the options: steps.json carries no optional step, and no normal step asks for an
   optional part."""
import json
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import content_a  # noqa: E402
import content_b  # noqa: E402
import content_opt  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MUST = [
    "0.96 inch", "128 x 64", "M2 x 3", "KY-006", "NPN transistor", "1N4148", "33 Ohm", "1 kOhm", "10 kOhm", "10 uF", "100 kOhm", "22 kOhm",
    "100 nF", "GY-6500", "PAM8403", "speaker 1 W 8 Ohm", "M3 x 6", "M3 washers", "braided sleeve", "steel", "bed 22", "bed 16", "hall sensor",
    "Steering", "lidar", "Mast", "IMU_AXES", "BATTERY_ADC_MODEL", "0x3C", "hot glue", "perforated board"]
PINS = {"battery": 34, "eye SDA": 32, "eye SCL": 33, "buzzer": 4, "motion SDA": 21, "motion SCL": 26, "amplifier": 13, "clip player": 14,
        "clip player 2": 35, "lidar": 25, "lidar 2": 27}
FEATURES = ["potro", "potro,voice", "potro,eyes", "potro,voice,eyes", "potro,twin", "potro,voice,eyes,twin", "potro,twin,uplink"]


def words(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, (tuple, list)):
        for n in node:
            yield from words(n)


blocks = content_a.BLOCKS + content_b.BLOCKS
options = [b for b in blocks if b[0] == "option"]
text = " ".join(words([content_opt.CHOOSE, options]))
bad = []

must = list(MUST) + ["`D%d`" % n for n in PINS.values()]
listed = tomllib.load(open(os.path.join(ROOT, "hardware/print/print.toml"), "rb"))
must += [os.path.basename(p["stl"])[:-4] for p in listed["part"] if p.get("optional") or "optional" in p.get("step", "")]
bad += ["not in the manual: " + m for m in must if m.lower() not in text.lower()]
bad += ["firmware build not in the manual: " + f for f in FEATURES if f + "`" not in text]

in_file = {n for n, v in vars(content_opt).items() if isinstance(v, tuple) and v and v[0] == "option"}
bad += ["square written but not placed: " + n for n in in_file if vars(content_opt)[n] not in options]
used = {p for b in options for s in b[4] if s[0] in ("step", "parts") for _, p in (s[4] if s[0] == "step" else s[1])}
bad += ["in the catalogue, in no square: " + k for k in content_opt.CATALOG if k not in used]
bad += ["normal step asks for an optional part: " + b[1] for b in blocks if b[0] == "step" and any(p in content_opt.CATALOG for _, p in b[4])]
bad += ["optional step in steps.json: " + s for s in re.findall(r"\w-opt \d+", open(os.path.join(HERE, "..", "steps.json")).read())]
for shot in {s[5] for b in options for s in b[4] if s[0] == "step"} | {v[1] for v in content_opt.CATALOG.values()}:
    if not os.path.exists(os.path.join(HERE, "..", "img", shot + ".png")):
        bad.append("picture missing: " + shot)

fw = os.path.join(os.path.dirname(ROOT), "olivaw-fw")
if os.path.isdir(fw):
    code = " ".join(open(os.path.join(d, f)).read() for d, _, fs in os.walk(fw)
                    if "/target" not in d and "/." not in d for f in fs if f.endswith((".rs", ".toml", ".md")))
    for name, n in PINS.items():
        if not re.search(r"GPIO\s?%d\b|GPIO [\d /]*\b%d\b|UART2 on [\d /]*\b%d\b" % (n, n, n), code):
            bad.append("olivaw-fw does not know GPIO %d (%s)" % (n, name))
    features = re.search(r"\[features\](.*?)(\n\[|$)", code, re.S)
    for f in {x for line in FEATURES for x in line.split(",")}:
        if not re.search(r"^%s\s*=" % f, code, re.M):
            bad.append("olivaw-fw has no feature " + f)

for b in bad:
    print("MISSING", b)
print("%d things checked, %d squares, %d optional steps, %d problems" % (len(must) + len(FEATURES), len(options),
      sum(s[0] == "step" for b in options for s in b[4]), len(bad)))
sys.exit(bool(bad))
