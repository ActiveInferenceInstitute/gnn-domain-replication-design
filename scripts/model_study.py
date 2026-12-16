"""Interpolate the investment model conditional on fixed published estimates."""
import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_replication.cohorts import load_config, posterior
from gnn_replication.design import PublicView, best_plan
from gnn_replication.overlap import allocation_loss, shared_error
from gnn_replication.replay import generate


def recompute() -> bytes:
    config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
    history = [generate(config, seed).historical for seed in range(10)]
    reference = [best_plan(config, PublicView(h, (), config.budget), aware=True)[0] for h in history]
    conditions = []
    for weight in (0, 0.25, 0.5, 0.75, 1):
        rows = []
        representative, fixed = shared_error(config, history[0], weight)
        variance = posterior(fixed, representative, aware=True)["alpha"][1]
        for seed, h in enumerate(history):
            partial, observations = shared_error(config, h, weight)
            plan, expected_gain = best_plan(
                partial, PublicView(observations, (), partial.budget), aware=True
            )
            rows.append({
                "seed": seed, "chosen": plan, "reference": reference[seed],
                "planner_gain": expected_gain, "loss": allocation_loss(config, h, plan),
            })
        conditions.append({
            "weight": weight, "worlds": rows,
            "changed": sum(r["chosen"] != r["reference"] for r in rows),
            "mean_loss": mean(r["loss"] for r in rows),
            "max_loss": max(r["loss"] for r in rows),
            "alpha_variance": variance,
        })
    baseline, near_full = conditions[0], conditions[-2]
    output = {
        "question": "Does an intermediate shared-error model recover the full-covariance funding plan?",
        "finding": (f"Ignoring shared cohort error changed {baseline['changed']} of 10 fixed plans. "
                    f"Retaining three quarters of the shared variance changed {near_full['changed']}. "
                    f"The mean reference loss at zero sharing was {baseline['mean_loss']:.6f} effect units."),
        "limitation": "The comparison prices purchases under the original covariance using the same ten simulated histories.",
        "conditions": conditions,
    }
    return (json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
