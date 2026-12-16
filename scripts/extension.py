"""Enumerate the value and provenance regret of fixed studies under integer budgets."""
import json
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_replication.cohorts import load_config, posterior
from gnn_replication.design import PublicView, affordable, value
from gnn_replication.overlap import shared_error
from gnn_replication.replay import generate

SEEDS = tuple(range(32, 80))
WEIGHTS = (0, 0.5, 1)


def estimates(config, history):
    """Score each feasible subset once for all budgets."""
    current = posterior(history, config, aware=True)
    return [
        (sum(a.cost for a in plan), tuple(a.study.id for a in plan),
         value(current, posterior(history, config, aware=True,
                                  planned=tuple(a.study for a in plan)),
               config.deployment_threshold))
        for plan in affordable(config, PublicView(history, (), config.budget))
    ]


def frontier(designs, ceiling):
    """Use the domain planner's score tolerance and cheap/lexical tie policy."""
    best = (0, (), 0.0)
    for candidate in designs:
        cost, ids, score = candidate
        if cost > ceiling:
            continue
        if score > best[2] + 1e-12 or (
            abs(score - best[2]) <= 1e-12 and (cost, ids) < best[:2]
        ):
            best = candidate
    return best


def world_frontiers(config, seed):
    world = generate(config, seed)
    assumptions = {w: estimates(*shared_error(config, world.historical, w)) for w in WEIGHTS}
    valuation = {ids: score for _, ids, score in assumptions[1]}
    previous = 0.0
    records = []
    for budget in range(config.budget + 1):
        optimal = frontier(assumptions[1], budget)[2]
        plans = {}
        for w in WEIGHTS:
            cost, ids, _ = frontier(assumptions[w], budget)
            loss = optimal - valuation[ids]
            if loss < -1e-12:
                raise ArithmeticError("Reference allocation is suboptimal")
            plans[w] = {"cost": cost, "actions": ids, "loss": max(0.0, loss)}
        records.append({"reference_value": optimal, "increment": optimal - previous, "plans": plans})
        previous = optimal
    return records


def summarize(values):
    return {"mean": mean(values), "se": stdev(values) / len(values) ** 0.5}


def build():
    config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
    worlds = [world_frontiers(config, seed) for seed in SEEDS]
    budgets = []
    for budget, rows in enumerate(zip(*worlds, strict=True)):
        budgets.append({
            "budget": budget,
            "reference_value": summarize([r["reference_value"] for r in rows]),
            "increment": summarize([r["increment"] for r in rows]),
            "model_losses": {w: summarize([r["plans"][w]["loss"] for r in rows]) for w in WEIGHTS},
            "paired_loss_reduction": summarize([r["plans"][0]["loss"] - r["plans"][0.5]["loss"] for r in rows]),
            "zero_sharing_changed": sum(r["plans"][0]["actions"] != r["plans"][1]["actions"] for r in rows),
            "worlds": dict(zip(SEEDS, rows, strict=True)),
        })
    return {
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "budgets": budgets,
        "plot": {
            "title": "Dependence misspecification across funding ceilings",
            "unit": "effect units summed across claims",
            "labels": [str(row["budget"]) for row in budgets],
            "values": [row["model_losses"][0]["mean"] for row in budgets],
            "caption": "Mean reference allocation regret from ignoring cohort dependence, by budget ceiling, across 48 matched histories.",
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
