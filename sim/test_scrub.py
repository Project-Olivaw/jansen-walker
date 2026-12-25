"""Tests for the sliding feet and the chain setting. Run: python3 -m unittest discover sim"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from linkage import Links, load_params, segment_distance
from scrub import LEGS, for_video, leg, least_sliding, margins, rest, scrub_mm_per_rad, tooth_deg

BONES = (("O", "A"), ("A", "C"), ("A", "E"), ("B", "E"), ("D", "F"), ("B", "C"), ("B", "D"), ("C", "D"), ("E", "F"), ("F", "G"), ("E", "G"))


class ScrubTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.params = load_params()
        cls.links = Links.from_params(cls.params)
        cls.built = cls.params["phasing"]["rear_chain_teeth_back"]

    def test_one_tooth_is_36_degrees(self) -> None:
        self.assertEqual(tooth_deg(self.params), 36.0)

    def test_the_chains_as_built_slide_least(self) -> None:
        loss = {n: scrub_mm_per_rad(self.links, self.params, n) for n in (-1, 0, 1, 2)}
        self.assertEqual(min(loss, key=loss.__getitem__), self.built)
        self.assertLess(loss[1], 0.3 * loss[0])

    def test_the_hardest_moment_is_far_easier_as_built(self) -> None:
        built, drawn = (margins(self.links, self.params, n) for n in (self.built, 0))
        self.assertLess(built["peak_nm"], 0.4 * drawn["peak_nm"])
        self.assertGreater(built["margin"], 1.5)    # the repo's limit; the stall torque is a quoted figure

    def test_the_weight_is_carried_whole(self) -> None:
        for deg in range(0, 360, 20):
            feet = rest(self.links, self.params, deg, self.built)["feet"]
            self.assertAlmostEqual(sum(f["load"] for f in feet.values()), 1.0, places=2)

    def test_feet_at_one_speed_do_not_slide(self) -> None:
        slide, forward = least_sliding([(-80, 40), (70, -40), (10, 40)], [-15.0] * 3, [0.3, 0.4, 0.3])
        self.assertLess(max(abs(v) for q in slide for v in q), 1e-3)
        self.assertAlmostEqual(forward, 15.0, places=2)

    def test_front_and_rear_legs_never_come_near_each_other(self) -> None:
        for teeth in (0, 1, 2):
            for deg in range(0, 360, 6):
                f, r = (leg(self.links, self.params, n, deg, teeth) for n in ("FL", "RL"))
                near = min(segment_distance(f[a], f[b], r[c], r[d]) for a, b in BONES for c, d in BONES)
                self.assertGreater(near, 40.0)      # bars are 10 mm wide

    def test_the_rule_in_the_manual_works_whichever_end_is_the_front(self) -> None:
        """One motor's dots up, the other's one tooth outwards. Walking forward, the tops move to the front."""
        for front, rear in (("up", "out"), ("out", "up")):
            ahead = {"up": 0.0, "out": tooth_deg(self.params)}
            self.assertEqual(ahead[front] - (-ahead[rear]), 36.0)       # outwards is forward in front, backward behind

    def test_it_walks_backward_as_well_as_forward(self) -> None:
        """Turned round and with the cranks going the other way, it is the same robot."""
        for deg in range(0, 360, 30):
            for name, (fore, side) in LEGS.items():
                there = next(n for n, k in LEGS.items() if k == (-fore, -side))
                a = leg(self.links, self.params, name, deg, 1)["G"]
                b = leg(self.links, self.params, there, 36.0 - deg, 1)["G"]
                self.assertAlmostEqual(a[0], -b[0], places=6)
                self.assertAlmostEqual(a[1], b[1], places=6)

    def test_the_video_plays_todays_numbers(self) -> None:
        path = Path(__file__).resolve().parents[1] / "video" / "src" / "scrub.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(for_video(self.links, self.params))),
                         "run python3 sim/scrub.py --video")


if __name__ == "__main__":
    unittest.main()
