"""Independent checks of covariance interpolation and plan valuation."""
import json
import math
import unittest
from dataclasses import asdict

from scripts.model_study import ROOT, recompute
from gnn_replication.cohorts import load_config, noise_covariance, posterior
from gnn_replication.design import PublicView, best_plan
from gnn_replication.overlap import allocation_loss, shared_error
from gnn_replication.replay import generate
from independent_scorer import forecasts


class SharedErrorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
        cls.observed = generate(cls.config, 17).historical

    def test_covariance_preserves_the_diagonal(self):
        def matrix(c):
            return noise_covariance(c.historical + tuple(a.study for a in c.actions), c, aware=True)
        full = matrix(self.config)
        for fraction in (0, 0.3, 0.5, 1):
            partial, _ = shared_error(self.config, self.observed, fraction)
            transformed = matrix(partial)
            for i, row in enumerate(full):
                for j, value in enumerate(row):
                    self.assertAlmostEqual(transformed[i][j], value if i == j else value * fraction)

    def test_independent_posterior_and_planning_limits(self):
        for fraction, aware in ((0, False), (1, True)):
            config, history = shared_error(self.config, self.observed, fraction)
            expected = forecasts(asdict(self.config), list(map(asdict, self.observed)), aware)
            for claim, pair in posterior(history, config, aware=True).items():
                for a, b in zip(pair, expected[claim], strict=True):
                    self.assertAlmostEqual(a, b)
            baseline = best_plan(self.config, PublicView(self.observed, (), 6), aware=aware)
            actual = best_plan(config, PublicView(history, (), 6), aware=True)
            self.assertEqual(actual[0], baseline[0])
            self.assertAlmostEqual(actual[1], baseline[1])

    def test_partial_sharing_keeps_public_estimates(self):
        revised, adjusted = shared_error(self.config, self.observed, 0.5)
        self.assertEqual([a.estimate for a in adjusted], [a.estimate for a in self.observed])
        self.assertEqual([a.id for a in adjusted], [a.id for a in self.observed])
        direct = forecasts(asdict(revised), list(map(asdict, adjusted)), True)
        for claim, pair in posterior(adjusted, revised, aware=True).items():
            for actual, expected in zip(pair, direct[claim], strict=True):
                self.assertAlmostEqual(actual, expected)

    def test_loss_and_feasibility(self):
        config, obs = self.config, self.observed
        plan, gain = best_plan(config, PublicView(obs, (), config.budget), aware=True)
        self.assertAlmostEqual(allocation_loss(config, obs, plan), 0)
        self.assertAlmostEqual(allocation_loss(config, obs, ()), gain)
        for bad in (("missing",), ("target-alpha", "target-beta"), ("reanalyze-beta",) * 2):
            with self.assertRaises(ValueError):
                allocation_loss(config, obs, bad)

    def test_invalid_weight(self):
        for value in (-1, 1.01, math.nan, True, "0.5"):
            with self.assertRaises(ValueError):
                shared_error(self.config, self.observed, value)

    def test_observation_invariance_and_optimum(self):
        data = json.loads(recompute())
        self.assertEqual(data, json.loads((ROOT / "evidence/model-study.json").read_bytes()))
        for row in data["conditions"]:
            self.assertEqual(len(row["worlds"]), 10)
            for run in row["worlds"]:
                self.assertGreaterEqual(run["loss"], -1e-12)
                if row["weight"] == 1:
                    self.assertEqual(run["chosen"], run["reference"])
                    self.assertAlmostEqual(run["loss"], 0)
