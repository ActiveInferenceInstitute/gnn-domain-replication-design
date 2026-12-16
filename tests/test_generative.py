from itertools import product
from unittest import TestCase

from scripts.generative import (BY_NAME, MISSING, P, PLANNERS, SPEC, STATES,
                                likelihood, microcase, run, updated, world)


class TestGenerativeReplication(TestCase):
    def test_hand_computed_overlap_and_missing(self):
        result = microcase()
        self.assertAlmostEqual(result["half_overlap_marginal"], 0.68)
        self.assertAlmostEqual(result["half_overlap_covariance"], 0.02)
        self.assertAlmostEqual(result["missing_total_variation"], 0.0)

    def test_overlap_varies_joint_law_at_fixed_marginal(self):
        historical, reuse = (BY_NAME[name] for name in ("history-0", "reuse-A"))
        for regime, expected in enumerate((0.0, 0.02, 0.04)):
            states = [(1, 1, shock, -1, regime) for shock in (-1, 1)]
            h = [likelihood(historical, state, False)[1] for state in states]
            r = [likelihood(reuse, state, False)[1] for state in states]
            self.assertAlmostEqual(sum(r) / 2, 0.68)
            self.assertAlmostEqual(sum(a*b for a, b in zip(h, r, strict=True))/2-0.68**2, expected)
        for action in BY_NAME.values():
            for state in STATES:
                probabilities = tuple(likelihood(action, state, True).values())
                self.assertAlmostEqual(sum(probabilities), 1)
                self.assertGreaterEqual(min(probabilities), 0)

    def test_oracle_matches_or_improves_fixed_for_each_history(self):
        for planner in PLANNERS.values():
            for a, b in product((0, 1), repeat=2):
                history = (("history-0", a), ("history-1", b))
                fixed = planner.fixed(history, 4, 4)
                self.assertGreaterEqual(planner.adaptive(history, 4, 4)[1] + 1e-12,
                                        planner.fixed_value(history, fixed, False))
        planner = PLANNERS[False]
        history = (("history-0", 0), ("history-1", 0))
        self.assertEqual(planner.fixed(history, 4, 4), ("target-A",))
        self.assertEqual(planner.adaptive(history, 4, 4)[0], "reuse-A")
        self.assertNotEqual(planner.adaptive(updated(history, "reuse-A", 0), 3, 3)[0],
                            planner.adaptive(updated(history, "reuse-A", 1), 3, 3)[0])

    def test_deadline_and_budget_are_replayable(self):
        for seed in (1001, 50000, 50017):
            sample = world(seed, SPEC["heldout"])
            for trace in sample["public"]["policies"].values():
                spend = 0
                available = 0
                bought = set()
                for event in trace:
                    self.assertGreaterEqual(event["time"], available)
                    if event["action"] == "stop":
                        continue
                    self.assertNotIn(event["action"], bought)
                    bought.add(event["action"])
                    available = event["available_at"]
                    self.assertLessEqual(available, P["deadline"])
                    spend += BY_NAME[event["action"]].cost
                    self.assertEqual(event["remaining"], P["credits"] - spend)
                    self.assertGreaterEqual(event["remaining"], 0)

    def test_unchosen_reports_or_truth_cannot_change_public_actions(self):
        planner = PLANNERS[False]
        history = (("history-0", 0), ("history-1", 0))
        original = {name: 0 for name in BY_NAME}
        revised = original | {"reuse-A": 1}
        self.assertEqual(run(planner, history, original, "fixed", (1, 1))[2],
                         run(planner, history, revised, "fixed", (-1, -1))[2])

    def test_missing_is_an_explicit_outcome_without_effect_signal(self):
        planner = PLANNERS[True]
        history = (("history-0", 1),)
        base = planner.belief(history)
        after = planner.belief(updated(history, "target-A", MISSING))
        for prior, posterior in zip(base, after, strict=True):
            self.assertAlmostEqual(prior, posterior)
