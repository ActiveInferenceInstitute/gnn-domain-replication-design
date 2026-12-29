"""Hand calculations, policy information boundaries and full replay regressions."""

# ruff: noqa: E402

import json
import subprocess
import sys
import unittest
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from independent_scorer import decode, replay_score

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from examples.checked_posterior import checked_posterior
from experiment import encode, verify_binding
from gnn_replication.cohorts import Observation, incidence, load_config, noise_covariance, posterior
from gnn_replication.design import POLICIES, PublicView, affordable, best_plan
from gnn_replication.replay import generate, run


class DomainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.record = json.loads((ROOT / "fixtures/small.json").read_bytes())
        self.config = load_config(self.record)
        self.world = generate(self.config, 17)

    def microcase(self, cohort_variance: float = 1.0) -> tuple:
        priors = self.config.priors | {
            "claim_mean": (0.0, 0.0, 0.0),
            "claim_variance": (1.0, 1.0, 1.0),
            "transfer_variance": (0.0, 0.0, 0.0),
            "lab_variance": (0.0, 0.0),
            "cohort_variance": (cohort_variance, 0.0, 0.0),
        }
        first = Observation("paper-a", "alpha", "lab-a", "source", "original", 1.0, 1.0)
        second = replace(first, id="paper-b", lab="lab-b")
        return replace(self.config, priors=priors), first, second

    def test_hand_computed_overlap_counterexample(self) -> None:
        config, first, second = self.microcase()
        samples = first, second
        self.assertEqual(incidence(samples, config.cohorts), [[1, 0, 0], [1, 0, 0]])
        self.assertEqual(noise_covariance(samples, config, aware=True), [[2, 1], [1, 2]])
        # The common-moment eigenvalue is 5 under overlap, and 4 under independence.
        aware_mean, aware_variance = posterior(samples, config, aware=True)["alpha"]
        independent_mean, independent_variance = posterior(samples, config, aware=False)["alpha"]
        self.assertAlmostEqual(aware_mean, 2 / 5)
        self.assertAlmostEqual(aware_variance, 3 / 5)
        self.assertAlmostEqual(independent_mean, 1 / 2)
        self.assertAlmostEqual(independent_variance, 1 / 2)
        self.assertLess(independent_variance, aware_variance)

    def test_duplicate_order_and_missing_invariance(self) -> None:
        config, first, second = self.microcase()
        expected = posterior((first, second), config, aware=True)
        missing = replace(first, id="missing", estimate=None)
        self.assertEqual(posterior((second, first, first, missing), config, aware=True), expected)
        with self.assertRaisesRegex(ValueError, "Conflicting observation ID"):
            posterior((first, replace(first, estimate=2.0)), config, aware=True)

    def test_checked_posterior_rejects_unknown_labels(self) -> None:
        config, first, second = self.microcase()
        for axis in ("claim", "lab", "cohort", "context"):
            for aware in (True, False):
                with self.subTest(axis=axis, aware=aware):
                    unknown = {axis: "undeclared"}
                    missing = replace(second, estimate=None, **unknown)
                    planned = replace(config.actions[0].study, **unknown)
                    with self.assertRaisesRegex(ValueError, "Unknown study axis label: paper-b"):
                        checked_posterior((first, missing), config, aware=aware)
                    with self.assertRaisesRegex(ValueError, "Unknown study axis label"):
                        checked_posterior((), config, aware=aware, planned=(planned,))

    def test_checked_posterior_preserves_valid_plans_and_missing_results(self) -> None:
        config, first, second = self.microcase()
        missing = replace(second, estimate=None)
        planned = (config.actions[0].study,)
        for aware in (True, False):
            with self.subTest(aware=aware):
                expected = posterior((first,), config, aware=aware, planned=planned)
                actual = checked_posterior((missing, first), config, aware=aware, planned=planned)
                self.assertEqual(actual, expected)
                current = posterior((first,), config, aware=aware)["alpha"]
                self.assertEqual(actual["alpha"][0], current[0])
                self.assertLess(actual["alpha"][1], current[1])

    def test_zero_shared_variance_recovers_diagonal(self) -> None:
        config, first, second = self.microcase(cohort_variance=0.0)
        aware = posterior((first, second), config, aware=True)
        self.assertEqual(aware, posterior((first, second), config, aware=False))
        self.assertAlmostEqual(aware["alpha"][0], 2 / 3)
        self.assertAlmostEqual(aware["alpha"][1], 1 / 3)

    def test_hidden_field_rejected_before_decision(self) -> None:
        @dataclass(frozen=True, slots=True)
        class Forbidden(Observation):
            true_effect: float

        first, *rest = self.world.historical
        self.assertRaisesRegex(
            ValueError, "forbidden", Observation.from_public, asdict(first) | {"true_effect": 100.0}
        )
        tainted = replace(
            self.world, historical=(Forbidden(**asdict(first), true_effect=100), *rest)
        )
        with self.assertRaisesRegex(ValueError, "forbidden"):
            run(self.config, tainted, "adaptive")

    def test_unchosen_outcomes_do_not_change_trajectory(self) -> None:
        for policy in POLICIES:
            with self.subTest(policy=policy):
                public, _ = run(self.config, self.world, policy)
                chosen = {event["decision"] for event in public["events"]}
                changed = {
                    key: value if key in chosen else replace(value, estimate=1e8)
                    for key, value in self.world.potential_outcomes.items()
                }
                alternate, _ = run(
                    self.config, replace(self.world, potential_outcomes=changed), policy
                )
                self.assertEqual(public, alternate)

    def test_allowed_estimate_updates_target(self) -> None:
        config, first, second = self.microcase()
        previous = posterior((first, second), config, aware=True)["alpha"]
        updated = posterior((replace(first, estimate=2.0), second), config, aware=True)["alpha"]
        self.assertAlmostEqual(updated[0] - previous[0], 1 / 5)
        self.assertEqual(updated[1], previous[1])

    def test_degenerate_target_prior_is_rejected(self) -> None:
        priors = self.record["priors"]
        priors["claim_variance"][0] = priors["transfer_variance"][0] = 0.0
        with self.assertRaisesRegex(ValueError, "target variance"):
            load_config(self.record)

    def test_affordable_designs_and_no_gain_stop(self) -> None:
        view = PublicView(self.world.historical, (), self.config.budget)
        designs = affordable(self.config, view)
        self.assertEqual(len(designs), 53)
        self.assertTrue(all(sum(action.cost for action in plan) <= 6 for plan in designs))
        self.assertTrue(
            all(sum(action.study.cohort == "new" for action in plan) <= 1 for plan in designs)
        )
        certain = self.config.priors | {"claim_mean": (100.0,) * 3}
        self.assertEqual(
            best_plan(replace(self.config, priors=certain), view, aware=True), ((), 0.0)
        )

    def test_binding_rejects_axis_and_clock_drift(self) -> None:
        model = ROOT / "models/replication-design.gnn.md"
        binding = json.loads((ROOT / "models/replication-design.binding.json").read_bytes())
        self.assertEqual(
            verify_binding(self.config, binding, model), sha256(model.read_bytes()).hexdigest()
        )
        with self.assertRaisesRegex(ValueError, "axes"):
            verify_binding(self.config, binding | {"axes": binding["axes"] | {"claims": 4}}, model)
        with self.assertRaisesRegex(ValueError, "clock"):
            verify_binding(
                self.config, binding | {"clock": binding["clock"] | {"horizon": 7}}, model
            )

    def test_binding_rejects_nonempty_bogus_factor_paths(self) -> None:
        model = ROOT / "models/replication-design.gnn.md"
        binding = json.loads((ROOT / "models/replication-design.binding.json").read_bytes())
        factors = binding["factors"] | {"action": "design.invented_plan"}
        with self.assertRaisesRegex(ValueError, "factors"):
            verify_binding(self.config, binding | {"factors": factors}, model)

    def test_independent_scorer_rejects_nonfinite_and_invented_fields(self) -> None:
        normal, hidden = run(self.config, self.world, "adaptive")
        evaluator = json.loads(encode(hidden))
        for field in ("mean", "variance", "interval90", "plan", "estimated_plan_gain", "score"):
            with self.subTest(field=field):
                public = json.loads(encode(normal))
                checked = json.loads(encode(evaluator))
                if field == "plan":
                    public["events"][0]["plan"] = ["invented-study"]
                elif field == "estimated_plan_gain":
                    public["events"][0][field] += 1
                elif field == "score":
                    checked["score"]["coverage90"] = float("nan")
                else:
                    forecasts = public["terminal"]["forecasts"]["alpha"]
                    forecasts[field] = (
                        [float("nan"), forecasts[field][1]]
                        if field == "interval90"
                        else float("nan")
                    )
                with self.assertRaises(ValueError):
                    replay_score(self.record, public, checked)

    def test_independent_scorer_checks_all_policies_and_strict_json(self) -> None:
        for policy in POLICIES:
            with self.subTest(policy=policy):
                public, hidden = run(self.config, self.world, policy)
                replay_score(self.record, decode(encode(public)), decode(encode(hidden)))
        for invalid in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":[1e999]}', b'{"x":Infinity}'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                decode(invalid)

    def test_deterministic_cli_and_independent_score(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            traces = []
            for trial in range(2):
                output = root / f"run-{trial}.json"
                subprocess.run(
                    [
                        sys.executable,
                        "experiment.py",
                        "--config",
                        "fixtures/small.json",
                        "--seed",
                        "17",
                        "--output",
                        str(output),
                    ],
                    cwd=ROOT,
                    check=True,
                    capture_output=True,
                )
                public_bytes = output.read_bytes()
                public = json.loads(public_bytes)
                evaluator = json.loads(output.with_suffix(".evaluator.json").read_bytes())
                self.assertEqual(evaluator["public_sha256"], sha256(public_bytes).hexdigest())
                independent = replay_score(self.record, public, evaluator)
                for key, value in independent.items():
                    self.assertAlmostEqual(value, evaluator["score"][key], places=12)
                self.assertFalse(
                    {"world", "score", "target_effects", "potential_outcomes"} & public.keys()
                )
                self.assertEqual(
                    [event["decision"] for event in public["events"]],
                    ["reanalyze-beta", "reanalyze-alpha", "target-alpha", "stop"],
                )
                self.assertEqual(public["terminal"]["spent"], 6)
                self.assertAlmostEqual(independent["mean_negative_log_density"], 0.6655022196959028)
                del public["execution"]
                traces.append((encode(public), encode(evaluator["score"])))
            self.assertEqual(*traces)
