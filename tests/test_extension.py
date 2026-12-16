"""Check budget enumeration against the main planner."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.extension import SEEDS, WEIGHTS, estimates, frontier, recompute
from gnn_replication.cohorts import load_config
from gnn_replication.design import PublicView, best_plan
from gnn_replication.overlap import shared_error
from gnn_replication.replay import generate


class BudgetExtensionTests(unittest.TestCase):
    def test_reproduction(self):
        self.assertEqual(recompute(), (ROOT / "evidence/extension.json").read_bytes())

    def test_frontier_matches_domain_planner(self):
        config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
        history = generate(config, SEEDS[0]).historical
        for weight in WEIGHTS:
            revised, observed = shared_error(config, history, weight)
            designs = estimates(revised, observed)
            previous = 0.0
            for budget in range(config.budget + 1):
                cost, ids, value = frontier(designs, budget)
                expected_ids, expected_value = best_plan(revised, PublicView(observed, (), budget), aware=True)
                self.assertEqual(ids, expected_ids)
                self.assertAlmostEqual(value, expected_value, places=12)
                self.assertLessEqual(cost, budget)
                self.assertGreaterEqual(value + 1e-12, previous)
                previous = value
