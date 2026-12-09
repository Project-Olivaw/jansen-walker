"""Checks on the Jansen solver. Run: python3 sim/test_linkage.py"""

from __future__ import annotations

import math
import unittest

from linkage import Links, analyse, clearances, foot_path, load_params, solve

PAIRS = {
    ("O", "A"): "m",
    ("A", "C"): "j",
    ("A", "E"): "k",
    ("B", "C"): "b",
    ("B", "D"): "d",
    ("C", "D"): "e",
    ("B", "E"): "c",
    ("D", "F"): "f",
    ("E", "F"): "g",
    ("E", "G"): "i",
    ("F", "G"): "h",
}


class LinkageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.params = load_params()
        cls.links = Links.from_params(cls.params)

    def test_link_lengths_hold_over_a_full_turn(self) -> None:
        for deg in range(360):
            pose = solve(self.links, deg)
            for (start, end), name in PAIRS.items():
                self.assertAlmostEqual(
                    math.dist(pose[start], pose[end]), getattr(self.links, name), places=6
                )

    def test_no_branch_flip(self) -> None:
        previous = solve(self.links, 0)
        for step in range(1, 721):
            pose = solve(self.links, step / 2)
            for name in pose:
                self.assertLess(math.dist(pose[name], previous[name]), 2.0, name)
            previous = pose

    def test_foot_path_is_closed_and_below_the_axle(self) -> None:
        path = foot_path(self.links, 360)
        self.assertLess(math.dist(path[0], path[-1]), 2.0)
        self.assertTrue(all(z < -60 * self.scale for _, z in path))

    @property
    def scale(self) -> float:
        return self.params["linkage"]["scale_mm_per_unit"]

    def test_gait_is_in_the_known_jansen_range(self) -> None:
        gait = analyse(self.links, 180.0)
        self.assertTrue(55 * self.scale < gait.stride_mm < 75 * self.scale)
        self.assertTrue(15 * self.scale < gait.step_height_mm < 30 * self.scale)
        self.assertGreaterEqual(gait.stance_fraction, 0.5)
        self.assertLess(gait.bob_mm, 3.0 * self.scale)

    def test_members_that_share_a_layer_keep_a_gap(self) -> None:
        layers = self.params["layers"]
        gaps = clearances(self.links, layers["k_bow_mm"])
        bar, k_width = layers["bar_width_mm"], layers["k_width_mm"]
        margin = 1.0
        self.assertGreater(
            gaps["post_B_to_bowed_k"],
            layers["post_neck_diameter_mm"] / 2 + k_width / 2 + margin,
        )
        eye = 6.0  # radius of an insert eye
        for name in ("eye_C_to_bowed_k", "eye_D_to_bowed_k", "eye_F_to_bowed_k"):
            self.assertGreater(gaps[name], eye + k_width / 2 + margin, name)
        for name in ("j_to_c", "j_to_f", "c_to_f", "upper_to_lower_triangle"):
            self.assertGreater(gaps[name], bar + margin, name)
        head = 3.5  # washer radius at the crank pin
        for name in ("pin_A_to_upper_triangle", "pin_A_to_lower_triangle"):
            self.assertGreater(gaps[name], head + bar / 2 + margin, name)

    def test_chain_closes_on_a_whole_number_of_links(self) -> None:
        drive, chassis = self.params["drive"], self.params["chassis"]
        links = 2 * chassis["axle_spacing_mm"] / drive["chain_pitch_mm"] + drive["sprocket_teeth"]
        self.assertEqual(links, drive["chain_links"])

    def test_front_and_rear_legs_do_not_reach_each_other(self) -> None:
        # Front legs reach forward and rear legs backward, so only the crank ends face each
        # other: each sweeps the crank radius plus an 8 mm eye behind its axle.
        crank_reach = self.links.m + 8.0
        self.assertGreater(self.params["chassis"]["axle_spacing_mm"], 2 * crank_reach + 10.0)

    def test_fixed_pivots_land_on_the_chassis_wall(self) -> None:
        chassis = self.params["chassis"]
        self.assertGreater(chassis["front_overhang_mm"], self.links.a + 15.0)
        self.assertGreater(chassis["rear_overhang_mm"], self.links.a + 15.0)

    def test_chassis_fits_the_printer(self) -> None:
        chassis = self.params["chassis"]
        length = (
            chassis["axle_spacing_mm"]
            + chassis["front_overhang_mm"]
            + chassis["rear_overhang_mm"]
            + 2 * chassis["wall_mm"]
        )
        self.assertLessEqual(length, 200.0)

    def test_torque_margin(self) -> None:
        from report import torque_report

        phasing = self.params["phasing"]
        gait = analyse(self.links, phasing["rear_right_deg"] - phasing["front_left_deg"])
        report = torque_report(self.params, gait.peak_lift_slope_mm_per_rad)
        self.assertGreater(report["margin"], 1.5)


if __name__ == "__main__":
    unittest.main()
