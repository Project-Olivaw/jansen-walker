"""Print the numbers the CAD prompt and the BOM depend on, and write sim/out/leg.svg.

Run: python3 sim/report.py
"""

from __future__ import annotations

import math
from pathlib import Path

from linkage import Links, analyse, clearances, envelope, foot_path, load_params, solve

OUT_DIR = Path(__file__).resolve().parent / "out"
GRAVITY = 9.81
DRIVETRAIN_EFFICIENCY = 0.5  # printed chain, plain pivots, carpet: a deliberate pessimistic guess
L298N_DROP_V = 2.0
PACK_NOMINAL_V = 11.1

BARS = (("O", "A"), ("A", "C"), ("A", "E"), ("B", "E"), ("D", "F"))
TRIANGLES = (("B", "C", "D"), ("E", "F", "G"))


def torque_report(params: dict, slope_mm_per_rad: float) -> dict[str, float]:
    mass_kg = sum(params["mass"].values()) / 1000.0
    motor = params["motor"]
    duty = params["electronics"]["max_duty_permille"] / 1000.0
    motor_v = (PACK_NOMINAL_V - L298N_DROP_V) * duty
    stall_each = motor["stall_torque_at_6v_nm"] * motor_v / 6.0
    # Virtual work: lifting the whole robot by dz per crank radian needs m * g * dz/dtheta.
    ideal = mass_kg * GRAVITY * slope_mm_per_rad / 1000.0
    needed = ideal / DRIVETRAIN_EFFICIENCY
    return {
        "mass_kg": mass_kg,
        "motor_voltage_v": motor_v,
        "stall_torque_both_nm": 2 * stall_each,
        "peak_torque_ideal_nm": ideal,
        "peak_torque_with_losses_nm": needed,
        "margin": 2 * stall_each / needed,
    }


def write_svg(links: Links, pose_deg: float, path: Path) -> None:
    x_min, x_max, z_min, z_max = envelope(links)
    pad = 12.0
    width, height = x_max - x_min + 2 * pad, z_max - z_min + 2 * pad

    def xy(point: tuple[float, float]) -> str:
        return f"{point[0] - x_min + pad:.2f},{z_max - point[1] + pad:.2f}"

    pose = solve(links, pose_deg)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.1f} {height:.1f}" '
        f'width="{width * 4:.0f}" height="{height * 4:.0f}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<polygon points="{}" fill="none" stroke="#2a78d6" stroke-width="0.8"/>'.format(
            " ".join(xy(p) for p in foot_path(links))
        ),
    ]
    for tri in TRIANGLES:
        points = " ".join(xy(pose[name]) for name in tri)
        parts.append(
            f'<polygon points="{points}" fill="#f28c28" fill-opacity="0.35" '
            'stroke="#c65f00" stroke-width="1.2"/>'
        )
    for start, end in BARS:
        parts.append(
            f'<polyline points="{xy(pose[start])} {xy(pose[end])}" fill="none" '
            'stroke="#222222" stroke-width="1.6" stroke-linecap="round"/>'
        )
    for name, point in pose.items():
        x, y = xy(point).split(",")
        parts.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#222222"/>')
        parts.append(
            f'<text x="{float(x) + 2.5:.2f}" y="{float(y) - 2.5:.2f}" font-size="5" '
            f'font-family="Helvetica, Arial, sans-serif" fill="#222222">{name}</text>'
        )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> None:
    params = load_params()
    links = Links.from_params(params)
    phasing = params["phasing"]
    rear_offset = phasing["rear_right_deg"] - phasing["front_left_deg"]
    gait = analyse(links, rear_offset)
    pose_deg = phasing["assembly_crank_deg"]

    print(f"Scale: {params['linkage']['scale_mm_per_unit']} mm per Jansen unit")
    print("\nFoot path and trot (front legs forward, rear legs mirrored)")
    print(f"  stride per support period   {gait.stride_mm:7.1f} mm")
    print(f"  travel per crank turn       {2 * gait.stride_mm:7.1f} mm")
    print(f"  step height                 {gait.step_height_mm:7.1f} mm")
    print(f"  lowest foot below axle      {-gait.lowest_foot_z_mm:7.1f} mm")
    print(f"  single-foot stance fraction {gait.stance_fraction:7.2f}")
    print(f"  body bob                    {gait.bob_mm:7.1f} mm")
    print(f"  peak body rise              {gait.peak_lift_slope_mm_per_rad:7.1f} mm per rad")
    way = "towards" if gait.stance_direction > 0 else "away from"
    print(f"  crank turning CCW in the leg frame walks {way} the fixed pivot")

    rpm = params["motor"]["no_load_rpm_at_6v"] * 0.6
    speed = 2 * gait.stride_mm * rpm / 60.0
    print(f"  speed at about {rpm:.0f} rpm loaded  {speed:7.0f} mm/s")

    print("\nCentre-line clearances over a full turn (mm)")
    for name, value in clearances(links, params["layers"]["k_bow_mm"]).items():
        print(f"  {name:28s}{value:7.1f}")

    x_min, x_max, z_min, z_max = envelope(links)
    print("\nLeg envelope in the leg frame (mm)")
    print(f"  x {x_min:7.1f} .. {x_max:6.1f}    z {z_min:7.1f} .. {z_max:6.1f}")

    print("\nTorque")
    for name, value in torque_report(params, gait.peak_lift_slope_mm_per_rad).items():
        print(f"  {name:28s}{value:8.3f}")

    print(f"\nJoint coordinates at crank {pose_deg:.0f} degrees (leg frame, mm)")
    for name, point in solve(links, pose_deg).items():
        print(f"  {name}  x {point[0]:8.2f}   z {point[1]:8.2f}")

    drive = params["drive"]
    pitch_diameter = drive["chain_pitch_mm"] / math.sin(math.pi / drive["sprocket_teeth"])
    links_needed = 2 * params["chassis"]["axle_spacing_mm"] / drive["chain_pitch_mm"]
    links_needed += drive["sprocket_teeth"]
    print("\nChain")
    print(f"  sprocket pitch diameter     {pitch_diameter:7.2f} mm")
    print(f"  links for the axle spacing  {links_needed:7.2f}")

    svg = OUT_DIR / "leg.svg"
    write_svg(links, pose_deg, svg)
    print(f"\nWrote {svg}")


if __name__ == "__main__":
    main()
