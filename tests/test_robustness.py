import json
import unittest

from scripts.robustness import ROOT, SCORE, influence, measure, paired_worlds


class PairedInfluenceTests(unittest.TestCase):
    def test_pilot_influence_and_leave_one_out_means(self):
        evidence = ROOT / "evidence"
        result = measure(json.loads((evidence / "pilot.json").read_bytes()))
        self.assertEqual(result, json.loads((evidence / "robustness.json").read_bytes()))
        self.assertEqual(result["panel"]["values"], [3, 2, 3])
        groups = result["contrasts"]
        self.assertEqual(groups["Fresh - reanalysis"]["worlds_favoring_left"], 5)
        self.assertEqual(groups["Adaptive - fixed"]["tied_worlds"], 5)
        self.assertEqual(groups["Adaptive - fixed"]["minimum_omission_sets"][0]["omitted_seeds"], [0, 4])
        self.assertEqual(len(groups["Fresh - reanalysis"]["minimum_omission_sets"]), 4)
        for group in groups.values():
            total = sum(pair["left_log_loss"] - pair["right_log_loss"] for pair in group["paired_worlds"])
            for row in group["leave_one_out"]:
                pair = group["paired_worlds"][row["omitted_seed"]]
                expected = (total - pair["left_log_loss"] + pair["right_log_loss"]) / 9
                self.assertAlmostEqual(expected, row["mean_difference"], places=11)
                self.assertGreater(row["mean_difference"] * group["mean_difference"], 0)
            for row in group["minimum_omission_sets"]:
                self.assertLessEqual(row["mean_difference"] * group["mean_difference"], 0)

    def test_matching_and_spend_are_required(self):
        left = [{"seed": 1, SCORE: 2, "spent": 3}, {"seed": 0, SCORE: 4, "spent": 3}]
        right = [{"seed": 0, SCORE: 2, "spent": 3}, {"seed": 1, SCORE: 3, "spent": 3}]
        pairs = paired_worlds(left, right, 3)
        self.assertEqual([row["difference"] for row in pairs], [2, -1])
        self.assertEqual(influence(pairs)["minimum_omission_sets"], [{"omitted_seeds": [0], "mean_difference": -1}])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            paired_worlds(left, [right[0]] * 2, 3)
        with self.assertRaisesRegex(ValueError, "matched"):
            paired_worlds(left, right[:1], 3)
        with self.assertRaisesRegex(ValueError, "spend"):
            paired_worlds(left, right, 6)
        with self.assertRaisesRegex(ValueError, "Nonfinite"):
            paired_worlds(left, [right[0], right[1] | {SCORE: float("inf")}], 3)

    def test_unanimous_ranking_and_initial_tie(self):
        unanimous = [{"seed": 0, "difference": 1}, {"seed": 1, "difference": 2}]
        self.assertIsNone(influence(unanimous)["minimum_omissions_to_erase"])
        tied = [{"seed": 0, "difference": 1}, {"seed": 1, "difference": -1}]
        self.assertEqual(influence(tied)["minimum_omissions_to_erase"], 0)
