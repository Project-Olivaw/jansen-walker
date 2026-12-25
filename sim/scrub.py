"""What the feet lose by sliding, from geometry alone: no simulator, no motor, no dynamics.

Feet that are on the floor together do not move back at the same speed, and the hull can only follow
one of them. The others slide under load, and the motors pay for it. The robot is taken as moving
slowly: at every crank angle it rests on three contacts, and it moves over the floor in the way that
slides least.

Run: python3 sim/scrub.py            compares the ways the chains can go on
     python3 sim/scrub.py --video    also writes video/src/scrub.json, what the video's drawing plays
"""

from __future__ import annotations

import json
import math
import sys
from itertools import combinations
from pathlib import Path

from linkage import Links, Point, load_params, solve

GRAVITY = 9.81
FRICTION = 0.7          # TPU on a floor: estimated, not measured
SOLE_MM = 9.0           # CAD: the sole is an arc of this radius about the foot pivot G, so it rolls
PAD_Y_MM = 39.5         # CAD: the middle of a foot pad, from the robot's centre line
PAD_WIDTH_MM = 32.0
COM_MM = (0.52, -6.37)  # hardware/cad/hull/check.json, no voice: forward of the middle, above the axles
HULL_G = 78.5           # hardware/cad/hull/check.json, no voice: what the hull adds to params.toml [mass]

LEGS = {"FL": (1, 1), "FR": (1, -1), "RL": (-1, 1), "RR": (-1, -1)}  # front or rear, left or right
Vec = tuple[float, float, float]


def robot_g(params: dict) -> float:
    return sum(params["mass"].values()) + HULL_G


def tooth_deg(params: dict) -> float:
    return 360.0 / params["drive"]["sprocket_teeth"]


def leg(links: Links, params: dict, name: str, crank_deg: float, teeth_back: float) -> dict[str, Point]:
    """Joints of one leg in the robot frame (x forward, z up from the axles). The crank walks forward."""
    fore, side = LEGS[name]
    own = crank_deg + (0.0 if side > 0 else 180.0) - (teeth_back * tooth_deg(params) if fore < 0 else 0.0)
    axle = params["chassis"]["axle_spacing_mm"] / 2
    joints = solve(links, own if fore > 0 else 180.0 - own)
    return {n: (fore * (axle - p[0]), p[1]) for n, p in joints.items()}


def solve3(m: list[Vec], v: Vec) -> Vec | None:
    """m x = v by Cramer's rule; None when the rows are not independent."""
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-9:
        return None
    x, y, z = v
    return (
        (x * (e * i - f * h) - b * (y * i - f * z) + c * (y * h - e * z)) / det,
        (a * (y * i - f * z) - x * (d * i - f * g) + c * (d * z - y * g)) / det,
        (a * (e * z - y * h) - b * (d * z - y * g) + x * (d * h - e * g)) / det,
    )


def least_sliding(at: list[Point], speed: list[float], load: list[float]) -> tuple[list[Point], float]:
    """How each contact slides (x, y), and how fast the hull goes forward, when load times sliding is least."""
    vx, vy, turn = -sum(w * s for w, s in zip(load, speed)), 0.0, 0.0
    slide: list[Point] = []
    for _ in range(300):
        slide = [(vx - turn * y + s, vy + turn * x) for (x, y), s in zip(at, speed)]
        weight = [w / max(math.hypot(*q), 1e-4) for w, q in zip(load, slide)]
        rows, rhs = [[0.0] * 3 for _ in range(3)], [0.0] * 3
        for (x, y), s, w in zip(at, speed, weight):
            for row, target in (((1.0, 0.0, -y), -s), ((0.0, 1.0, x), 0.0)):
                for i in range(3):
                    rhs[i] += w * row[i] * target
                    for j in range(3):
                        rows[i][j] += w * row[i] * row[j]
        best = solve3([tuple(r) for r in rows], tuple(rhs))  # type: ignore[arg-type]
        if best is None:
            break
        vx, vy, turn = best
    return slide, vx


def rest(links: Links, params: dict, crank_deg: float, teeth_back: float) -> dict:
    """How the robot stands at this crank angle, and how its feet slide per radian of crank."""

    def soles(t: float) -> dict[str, tuple[float, float, float]]:
        out = {}
        for name in LEGS:
            j = leg(links, params, name, t, teeth_back)
            shin = math.atan2(j["G"][0] - j["E"][0], j["G"][1] - j["E"][1]) % (2 * math.pi)
            out[name] = (*j["G"], -SOLE_MM * shin)          # the round sole rolls as the shin turns
        return out

    step = 0.01
    now, before, after = soles(crank_deg), soles(crank_deg - step), soles(crank_deg + step)
    contacts = []
    for name, (_, side) in LEGS.items():
        rate = [(q - p) / math.radians(2 * step) for p, q in zip(before[name], after[name])]
        for edge in (-0.5, 0.5):                            # a sole is a line: its two ends
            x, z, _ = now[name]
            contacts.append((name, x, side * PAD_Y_MM + edge * PAD_WIDTH_MM, z, rate[0] + rate[2]))
    best = None
    for tri in combinations(contacts, 3):
        plane = solve3([(x, y, 1.0) for _, x, y, _, _ in tri], tuple(c[3] for c in tri))  # type: ignore[arg-type]
        if plane is None:
            continue
        a, b, c = plane
        if min(z - (a * x + b * y + c) for _, x, y, z, _ in contacts) < -1e-6:
            continue                                        # another foot would be through the floor
        size = math.sqrt(a * a + b * b + 1)
        height = (COM_MM[1] - a * COM_MM[0] - c) / size     # of the centre of mass, square to the floor
        under = (COM_MM[0] + a * height / size, b * height / size)      # where the weight points on the floor
        load = solve3([tuple(k[i] for k in tri) for i in (1, 2)] + [(1.0, 1.0, 1.0)], (*under, 1.0))  # type: ignore
        if load is None or min(load) < -1e-3:
            continue
        if best is None or height < best[0]:                # rocking: it falls to the lower of the two
            best = (height, plane, tri, [max(0.0, w) for w in load])
    assert best, "no way to stand"
    height, plane, tri, load = best
    slide, forward = least_sliding([(k[1], k[2]) for k in tri], [k[4] for k in tri], load)
    feet = {name: {"load": 0.0, "slide": 0.0} for name in LEGS}
    for k, w, q in zip(tri, load, slide):
        feet[k[0]]["load"] += w
        feet[k[0]]["slide"] += w * math.hypot(*q)           # mm per radian, times the share of the weight
    return {"plane": plane, "height": height, "forward": forward, "feet": feet, "loss": sum(f["slide"] for f in feet.values())}


def turn(links: Links, params: dict, teeth_back: float, poses: int = 180) -> list[dict]:
    return [rest(links, params, 360.0 * n / poses, teeth_back) for n in range(poses)]


def scrub_mm_per_rad(links: Links, params: dict, teeth_back: float, poses: int = 180) -> float:
    """Sliding per radian of crank, weighted by the load on each foot: the mean over a turn."""
    return sum(p["loss"] for p in turn(links, params, teeth_back, poses)) / poses


def torque_nm(params: dict, scrub_mm: float, friction: float = FRICTION) -> float:
    """Mean torque on both axles together that only pays for the sliding."""
    return friction * robot_g(params) / 1000.0 * GRAVITY * scrub_mm / 1000.0


def peak_nm(links: Links, params: dict, teeth_back: float, friction: float = FRICTION, poses: int = 180) -> float:
    """The hardest moment of a turn: lifting the robot and sliding the feet at the same time."""
    turned = turn(links, params, teeth_back, poses)
    weight, step = robot_g(params) / 1000.0 * GRAVITY, 2 * math.pi / poses
    return max(weight * ((turned[(n + 1) % poses]["height"] - turned[n - 1]["height"]) / (2 * step) + friction * p["loss"]) / 1000.0
               for n, p in enumerate(turned))


def margins(links: Links, params: dict, teeth_back: float) -> dict[str, float]:
    """The motors' stall torque over what the hardest moment needs, with report.py's own losses."""
    from report import DRIVETRAIN_EFFICIENCY, torque_report

    stall = torque_report(params, 1.0)["stall_torque_both_nm"]
    peak = peak_nm(links, params, teeth_back)
    return {"sliding_nm": torque_nm(params, scrub_mm_per_rad(links, params, teeth_back)), "peak_nm": peak,
            "margin": stall / (peak / DRIVETRAIN_EFFICIENCY)}


def for_video(links: Links, params: dict, poses: int = 90) -> dict:
    """Both ways of putting the chains on, pose by pose, in the robot's side view."""
    out = {"note": "Written by sim/scrub.py --video. Calculated, not measured.", "poses": poses, "friction": FRICTION, "ways": {}}
    for teeth in (0, params["phasing"]["rear_chain_teeth_back"]):
        rows, turned = [], turn(links, params, teeth, poses)
        for n, p in enumerate(turned):
            a, b, c = p["plane"]
            legs = {}
            for name, (_, side) in LEGS.items():
                j = leg(links, params, name, 360.0 * n / poses, teeth)
                lean = b * side * PAD_Y_MM + c                # so that a loaded foot is on the floor line
                legs[name] = [round(v, 1) for k in "OABCDEFG" for v in (j[k][0], j[k][1] - lean)]
            rows.append({"slope": round(a, 4), "forward": round(p["forward"], 1), "legs": legs, "load": {k: round(f["load"], 3) for k, f in p["feet"].items()},
                         "loss": {k: round(torque_nm(params, f["slide"]) * 1000, 1) for k, f in p["feet"].items()}})
        mean = torque_nm(params, scrub_mm_per_rad(links, params, teeth)) * 1000
        out["ways"][str(teeth)] = {"mean_mnm": round(mean, 1), "peak_mnm": round(peak_nm(links, params, teeth) * 1000), "rows": rows}
    return out


def main() -> None:
    params = load_params()
    links = Links.from_params(params)
    print(f"Robot with its hull, {robot_g(params):.0f} g, friction {FRICTION}. Calculated, not measured.")
    print("  chains, teeth back    lost to sliding    hardest moment    stall torque / need")
    for teeth in (-1, 0, 1, 2):
        m = margins(links, params, teeth)
        built = "   <- as built" if teeth == params["phasing"]["rear_chain_teeth_back"] else ""
        print(f"  {teeth:+d} {m['sliding_nm'] * 1000:30.1f} mNm {m['peak_nm'] * 1000:13.1f} mNm {m['margin']:18.2f}{built}")
    if "--video" in sys.argv:
        path = Path(__file__).resolve().parents[1] / "video" / "src" / "scrub.json"
        path.write_text(json.dumps(for_video(links, params), separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"wrote {path.name}, {path.stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
