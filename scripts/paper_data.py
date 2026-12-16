"""Regenerate the deterministic synthetic pilot and independently check its replay scores."""

# ruff: noqa: E402

import sys
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from independent_scorer import forecasts as independent_forecasts
from independent_scorer import replay_score

from experiment import encode, read_json, verify_binding
from gnn_replication.cohorts import load_config, posterior
from gnn_replication.design import POLICIES, PublicView, affordable
from gnn_replication.replay import generate, run
from gnn_replication.score import score, terminal

SEEDS = tuple(range(10))
REPLAY_SEED = 17
METRICS = ("mean_negative_log_density", "coverage90", "mean_deployment_regret")
SAME_SPEND = {
    "Three reanalyses": ("reanalyze-alpha", "reanalyze-beta", "reanalyze-gamma"),
    "One fresh sample": ("replicate-alpha",),
}
POLICY_LABELS = {"independent": "Independent", "fixed": "Aware fixed", "adaptive": "Aware adaptive"}


def panel(title: str, unit: str, values: dict[str, float], caption: str) -> dict:
    return {
        "title": title,
        "unit": unit,
        "labels": list(values),
        "values": list(values.values()),
        "caption": caption,
    }


def assert_equal_metrics(expected: dict, observed: dict) -> None:
    for metric in METRICS:
        if abs(expected[metric] - observed[metric]) > 1e-12:
            raise ValueError(f"Independent score differs for {metric}")


def summarize(rows: list[dict]) -> dict[str, float]:
    return {key: mean(row[key] for row in rows) for key in (*METRICS, "spent")}


def contrast(left: list[dict], right: list[dict]) -> dict[str, dict[str, float]]:
    result = {}
    for key in (*METRICS, "spent"):
        differences = [a[key] - b[key] for a, b in zip(left, right, strict=True)]
        result[key] = {
            "mean": mean(differences),
            "world_sd": stdev(differences),
            "world_se": stdev(differences) / len(differences) ** 0.5,
        }
    return result


def main() -> None:
    raw = (ROOT / "fixtures/small.json").read_bytes()
    record = read_json(raw)
    config = load_config(record)
    binding = read_json((ROOT / "models/replication-design.binding.json").read_bytes())
    model_hash = verify_binding(config, binding, ROOT / "models/replication-design.gnn.md")
    actions = {action.study.id: action for action in config.actions}
    pilot = {policy: [] for policy in POLICIES}
    matched = {design: [] for design in SAME_SPEND}
    replay = {}
    for seed in (*SEEDS, REPLAY_SEED):
        world = generate(config, seed)
        for policy in POLICIES:
            public, evaluator = run(config, world, policy)
            scores = evaluator["score"]
            assert_equal_metrics(scores, replay_score(record, read_json(encode(public)), evaluator))
            sequence = [event["decision"] for event in public["events"]]
            row = {
                "seed": seed,
                "spent": public["terminal"]["spent"],
                "decisions": sequence,
                "initial_plan_gain": public["events"][0]["estimated_plan_gain"],
                **{key: scores[key] for key in METRICS},
            }
            if seed == REPLAY_SEED:
                replay[policy] = row | {
                    "forecasts": public["terminal"]["forecasts"],
                    "scores": scores,
                }
            else:
                pilot[policy].append(row)
        if seed == REPLAY_SEED:
            continue
        for design, chosen in SAME_SPEND.items():
            observed = world.historical + tuple(
                world.potential_outcomes[choice] for choice in chosen
            )
            model = posterior(observed, config, aware=True)
            alternate = independent_forecasts(record, [asdict(row) for row in observed], True)
            scores = score(
                terminal(model, config.deployment_threshold),
                world.target_effects,
                config.deployment_threshold,
            )
            assert_equal_metrics(
                scores,
                score(
                    terminal(alternate, config.deployment_threshold),
                    world.target_effects,
                    config.deployment_threshold,
                ),
            )
            matched[design].append(
                {
                    "seed": seed,
                    "spent": sum(actions[key].cost for key in chosen),
                    **{key: scores[key] for key in METRICS},
                }
            )

    fixture_world = generate(config, REPLAY_SEED)
    initial = PublicView(fixture_world.historical, (), config.budget)
    subsets = affordable(config, initial)
    variance = {}
    for name, plan in (
        ("History only", ()),
        ("Reanalysis", ("reanalyze-alpha",)),
        ("Fresh sample", ("replicate-alpha",)),
        ("Target assessment", ("target-alpha",)),
    ):
        variance[name] = posterior(
            initial.observations,
            config,
            aware=True,
            planned=tuple(actions[key].study for key in plan),
        )["alpha"][1]
    policy_means = {policy: summarize(rows) for policy, rows in pilot.items()}
    matched_means = {design: summarize(rows) for design, rows in matched.items()}

    def policies(metric: str) -> dict[str, float]:
        return {label: policy_means[key][metric] for key, label in POLICY_LABELS.items()}

    evidence = {
        "title": "Allocating Replications Under Shared Cohorts and Finite Budgets",
        "short": "Replication under overlap",
        "question": "When should a funder buy a new sample or assess the target context instead of reanalyzing a shared cohort?",
        "findings": "For the synthetic alpha claim, each new-cohort option reduced posterior variance more than reanalysis, while the fixed-spend pilot showed tradeoffs across the three claims.",
        "limits": "The pilot uses ten matched synthetic worlds, known variance components, one new cohort, and complete follow-up.",
        "panels": [
            panel(
                "Alpha forecast variance",
                "effect squared",
                variance,
                "With known overlap, each new-cohort option reduces alpha's target-effect variance more than reanalysis.",
            ),
            panel(
                "Predictive log loss",
                "nats per claim",
                policies("mean_negative_log_density"),
                "The policies yield different average predictive losses on the same ten simulated worlds.",
            ),
            panel(
                "Coverage of 90% intervals",
                "fraction of claims",
                policies("coverage90"),
                "Marginal interval coverage averages over three claims within each of ten simulated worlds.",
            ),
            panel(
                "Predictive loss at equal spend",
                "nats per claim",
                {
                    design: scores["mean_negative_log_density"]
                    for design, scores in matched_means.items()
                },
                "Three reanalyses and one fresh alpha sample each cost three budget units, and both use covariance-aware inference.",
            ),
        ],
        "config_sha256": sha256(raw).hexdigest(),
        "model_sha256": model_hash,
        "design": {
            "claims": config.claims,
            "labs": config.labs,
            "cohorts": config.cohorts,
            "contexts": config.contexts,
            "target_context": config.target_context,
            "budget": config.budget,
            "threshold": config.deployment_threshold,
            "costs": {action.kind: action.cost for action in actions.values()} | {"stop": 0},
            "historical_studies": len(initial.observations),
            "initial_affordable_subsets": len(subsets),
            "tolerance": 1e-12,
        },
        "alpha_variance": variance,
        "pilot": {
            "seeds": SEEDS,
            "means": policy_means,
            "worlds": pilot,
            "adaptive_minus_fixed": contrast(pilot["adaptive"], pilot["fixed"]),
            "fixed_minus_independent": contrast(pilot["fixed"], pilot["independent"]),
        },
        "equal_spend": {
            "designs": SAME_SPEND,
            "means": matched_means,
            "worlds": matched,
            "fresh_minus_reanalysis": contrast(
                matched["One fresh sample"], matched["Three reanalyses"]
            ),
        },
        "replay": {"seed": REPLAY_SEED, "policies": replay},
    }
    (ROOT / "evidence/pilot.json").write_bytes(encode(evidence))
    print(
        f"{len(SEEDS)} matched worlds, {len(subsets)} feasible designs, replay seed {REPLAY_SEED}"
    )


if __name__ == "__main__":
    main()
