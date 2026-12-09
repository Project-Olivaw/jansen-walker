"""Planar kinematics of one Jansen leg, read from hardware/params.toml.

Leg frame: origin at the crank axle O, +x forward, +z up. The fixed pivot B sits at (-a, -l).
Standard library only, so it runs anywhere with Python 3.11+.
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

PARAMS_PATH = Path(__file__).resolve().parent.parent / "hardware" / "params.toml"
LINK_NAMES = ("a", "l", "m", "j", "k", "b", "d", "e", "c", "f", "g", "i", "h")

Point = tuple[float, float]


def load_params(path: Path = PARAMS_PATH) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


@dataclass(frozen=True)
class Links:
    """Link lengths in millimetres (Jansen units times the scale)."""

    a: float
    l: float  # noqa: E741 - Jansen's own letter
    m: float
    j: float
    k: float
    b: float
    d: float
    e: float
    c: float
    f: float
    g: float
    i: float
    h: float

    @classmethod
    def from_params(cls, params: dict) -> "Links":
        table = params["linkage"]
        scale = table["scale_mm_per_unit"]
        return cls(**{name: table[name] * scale for name in LINK_NAMES})


def circle_intersection(p0: Point, r0: float, p1: Point, r1: float, side: int) -> Point:
    """Intersection of two circles on the chosen side of the directed line p0 -> p1.

    side = +1 picks the point to the left of p0 -> p1, -1 the point to the right.
    Raises ValueError when the circles do not meet (the linkage cannot close).
    """
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dz)
    if dist == 0 or dist > r0 + r1 or dist < abs(r0 - r1):
        raise ValueError("linkage cannot close")
    along = (r0 * r0 - r1 * r1 + dist * dist) / (2 * dist)
    off = math.sqrt(max(r0 * r0 - along * along, 0.0))
    ux, uz = dx / dist, dz / dist
    return (p0[0] + along * ux - side * off * uz, p0[1] + along * uz + side * off * ux)


def solve(links: Links, crank_deg: float) -> dict[str, Point]:
    """Joint positions O, A, B, C, D, E, F, G for one crank angle (degrees, CCW from +x)."""
    theta = math.radians(crank_deg)
    o = (0.0, 0.0)
    a = (links.m * math.cos(theta), links.m * math.sin(theta))
    b = (-links.a, -links.l)
    c = circle_intersection(a, links.j, b, links.b, -1)  # above the A-B line
    e = circle_intersection(a, links.k, b, links.c, +1)  # below the A-B line
    d = circle_intersection(b, links.d, c, links.e, +1)  # behind B
    f = circle_intersection(d, links.f, e, links.g, -1)  # away from B
    g = circle_intersection(e, links.i, f, links.h, +1)  # the foot, below E-F
    return {"O": o, "A": a, "B": b, "C": c, "D": d, "E": e, "F": f, "G": g}


def foot_path(links: Links, steps: int = 360) -> list[Point]:
    return [solve(links, 360.0 * n / steps)["G"] for n in range(steps)]


def point_segment_distance(p: Point, s0: Point, s1: Point) -> float:
    dx, dz = s1[0] - s0[0], s1[1] - s0[1]
    length_sq = dx * dx + dz * dz
    t = 0.0 if length_sq == 0 else ((p[0] - s0[0]) * dx + (p[1] - s0[1]) * dz) / length_sq
    t = min(1.0, max(0.0, t))
    return math.hypot(p[0] - (s0[0] + t * dx), p[1] - (s0[1] + t * dz))


def _cross(o: Point, p: Point, q: Point) -> float:
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def segment_distance(p0: Point, p1: Point, q0: Point, q1: Point) -> float:
    """Shortest distance between two segments, zero when they cross."""
    d1, d2 = _cross(q0, q1, p0), _cross(q0, q1, p1)
    d3, d4 = _cross(p0, p1, q0), _cross(p0, p1, q1)
    if d1 * d2 < 0 and d3 * d4 < 0:
        return 0.0
    return min(
        point_segment_distance(p0, q0, q1),
        point_segment_distance(p1, q0, q1),
        point_segment_distance(q0, p0, p1),
        point_segment_distance(q1, p0, p1),
    )


def triangle_distance(t0: tuple[Point, Point, Point], t1: tuple[Point, Point, Point]) -> float:
    """Shortest distance between the outlines of two triangles."""
    best = math.inf
    for n in range(3):
        for q in range(3):
            best = min(
                best,
                segment_distance(t0[n], t0[(n + 1) % 3], t1[q], t1[(q + 1) % 3]),
            )
    return best


@dataclass(frozen=True)
class Gait:
    """Numbers that describe the foot path and the two-phase trot."""

    stride_mm: float  # ground travel per crank turn of one leg during its stance
    step_height_mm: float  # highest lift of the foot above its lowest point
    lowest_foot_z_mm: float  # lowest foot point, relative to the axle (negative)
    stance_fraction: float  # share of the turn a single foot is within 2 mm of the ground
    bob_mm: float  # body height variation as the two diagonal pairs alternate
    stance_drop_mm: float  # how far the supporting foot is from flat at hand-over
    stance_direction: int  # +1: foot moves towards +x in stance when the crank turns CCW
    peak_lift_slope_mm_per_rad: float  # steepest body rise per radian of crank


def analyse(links: Links, rear_offset_deg: float = 180.0, steps: int = 720) -> Gait:
    """Gait of the four-leg layout: front legs as solved, rear legs mirrored front to back.

    All cranks turn the same way. A mirrored leg at crank angle t moves like the original at
    180 - t, so with the rear crank `rear_offset_deg` ahead of the front-left crank the
    rear-right foot follows z(180 - t - offset). Diagonal pairs: front-left with rear-right,
    front-right with rear-left. A pair carries the body only while both its feet are down, so
    its height is set by the higher of its two feet.
    """
    path = foot_path(links, steps)
    xs = [p[0] for p in path]
    zs = [p[1] for p in path]
    lowest = min(zs)
    stance_fraction = sum(1 for z in zs if z - lowest <= 2.0) / steps

    half = steps // 2
    shift = round(rear_offset_deg * steps / 360.0)
    pair_a = [max(zs[n], zs[(half - n - shift) % steps]) for n in range(steps)]
    pair_b = [max(zs[(n + half) % steps], zs[(-n - shift) % steps]) for n in range(steps)]
    support = [min(pair_a[n], pair_b[n]) for n in range(steps)]

    # Stride: x travel of the front-left foot while its diagonal carries the body.
    owner = [0 if pair_a[n] <= pair_b[n] else 1 for n in range(steps)]
    run_x = [xs[n] for n in range(steps) if owner[n] == 0]
    first = next(n for n in range(steps) if owner[n] == 0 and owner[n - 1] == 1)
    direction = 1 if xs[(first + 5) % steps] > xs[first] else -1

    dtheta = 2 * math.pi / steps
    slope = max((support[n] - support[(n + 1) % steps]) / dtheta for n in range(steps))
    return Gait(
        stride_mm=max(run_x) - min(run_x),
        step_height_mm=max(zs) - lowest,
        lowest_foot_z_mm=lowest,
        stance_fraction=stance_fraction,
        bob_mm=max(support) - min(support),
        stance_drop_mm=max(support) - lowest,
        stance_direction=direction,
        peak_lift_slope_mm_per_rad=slope,
    )


def _bowed_k(a: Point, e: Point, bow: float, samples: int = 12) -> list[Point]:
    """Centre line of bar k as a parabolic bow of sagitta `bow`, on the left of A -> E."""
    dx, dz = e[0] - a[0], e[1] - a[1]
    length = math.hypot(dx, dz)
    nx, nz = -dz / length, dx / length
    points = []
    for n in range(samples + 1):
        t = n / samples
        off = bow * 4 * t * (1 - t)
        points.append((a[0] + t * dx + off * nx, a[1] + t * dz + off * nz))
    return points


def _point_polyline_distance(p: Point, line: list[Point]) -> float:
    return min(point_segment_distance(p, line[n], line[n + 1]) for n in range(len(line) - 1))


def _point_triangle_distance(p: Point, tri: tuple[Point, Point, Point]) -> float:
    return min(point_segment_distance(p, tri[q], tri[(q + 1) % 3]) for q in range(3))


def clearances(links: Links, k_bow: float = 0.0, steps: int = 360) -> dict[str, float]:
    """Smallest centre-line distances over a full turn for members that can meet.

    Subtract half the member widths (and pin or post radii) to get the real gap.
    Layers: X = k, Y = j, c, f, Z = both triangles. The fixed post at B and the insert
    eyes of the Y bars at D reach into layer X; the screw head at A reaches into layer Z.
    """
    names = (
        "post_B_to_straight_k",
        "post_B_to_bowed_k",
        "eye_D_to_bowed_k",
        "eye_F_to_bowed_k",
        "eye_C_to_bowed_k",
        "j_to_c",
        "j_to_f",
        "c_to_f",
        "upper_to_lower_triangle",
        "pin_A_to_upper_triangle",
        "pin_A_to_lower_triangle",
        "post_B_to_crank_pin_A",
    )
    worst = dict.fromkeys(names, math.inf)
    for n in range(steps):
        p = solve(links, 360.0 * n / steps)
        bowed = _bowed_k(p["A"], p["E"], k_bow)
        upper = (p["B"], p["C"], p["D"])
        lower = (p["E"], p["F"], p["G"])
        found = {
            "post_B_to_straight_k": point_segment_distance(p["B"], p["A"], p["E"]),
            "post_B_to_bowed_k": _point_polyline_distance(p["B"], bowed),
            "eye_D_to_bowed_k": _point_polyline_distance(p["D"], bowed),
            "eye_F_to_bowed_k": _point_polyline_distance(p["F"], bowed),
            "eye_C_to_bowed_k": _point_polyline_distance(p["C"], bowed),
            "j_to_c": segment_distance(p["A"], p["C"], p["B"], p["E"]),
            "j_to_f": segment_distance(p["A"], p["C"], p["D"], p["F"]),
            "c_to_f": segment_distance(p["B"], p["E"], p["D"], p["F"]),
            "upper_to_lower_triangle": triangle_distance(upper, lower),
            "pin_A_to_upper_triangle": _point_triangle_distance(p["A"], upper),
            "pin_A_to_lower_triangle": _point_triangle_distance(p["A"], lower),
            "post_B_to_crank_pin_A": math.dist(p["A"], p["B"]),
        }
        for name, value in found.items():
            worst[name] = min(worst[name], value)
    return worst


def envelope(links: Links, steps: int = 360) -> tuple[float, float, float, float]:
    """Bounding box (x_min, x_max, z_min, z_max) of every joint over a full turn."""
    xs: list[float] = []
    zs: list[float] = []
    for n in range(steps):
        for point in solve(links, 360.0 * n / steps).values():
            xs.append(point[0])
            zs.append(point[1])
    return min(xs), max(xs), min(zs), max(zs)
