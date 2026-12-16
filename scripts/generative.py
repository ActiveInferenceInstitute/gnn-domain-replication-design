"""Finite funding decisions with uncertain cohort overlap and explicit delivery."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from itertools import product
from math import fsum

from gnn_research.probability import normalize, posterior
from gnn_research.runtime import rng

SPEC = {
    "question": "What is the deployment value of adapting purchases when historical cohort overlap is uncertain?",
    "finding": "Matched finite worlds compare a contingent funding policy with the best fixed covariance-aware schedule.",
    "limitation": "Binary endpoints, finite overlap regimes and hypothetical cost and delay schedules provide a design control. This is a synthetic deployment utility.",
    "unit": "net deployment utility per world",
    "baseline": "fixed",
    "proposal": "adaptive",
    "direction": "max",
    "development": "standard-delivery",
    "heldout": "disrupted-delivery",
    "roles": {"effects": "HiddenState", "report": "Observation", "action": "Action",
              "calendar": "Time", "deploy": "Action"},
    "parameters": {"credits": 4, "deadline": 4, "threshold": 0.2,
                   "utility_charge": 0.025, "shared_loading": 0.20,
                   "historical_loading": 0.18},
}
P = SPEC["parameters"]
OVERLAPS = (0.0, 0.5, 1.0)
STATES = tuple(product((-1, 1), (-1, 1), (-1, 1), (-1, 1), range(3)))
PRIOR = normalize([1] * len(STATES))
POLICIES = ("independent", "fixed", "replan", "adaptive")
MISSING = -1
STOP = "stop"


@dataclass(frozen=True)
class Study:
    name: str
    kind: str
    claim: int
    cost: int
    duration: int


STUDIES = (
    Study("audit", "audit", -1, 1, 1),
    Study("reuse-A", "reuse", 0, 1, 1),
    Study("reuse-B", "reuse", 1, 1, 1),
    Study("fresh-A", "fresh", 0, 2, 2),
    Study("fresh-B", "fresh", 1, 2, 2),
    Study("target-A", "target", 0, 3, 2),
    Study("target-B", "target", 1, 3, 2),
)
HISTORICAL = tuple(Study(f"history-{i}", "history", i, 0, 0) for i in range(2))
BY_NAME = {row.name: row for row in STUDIES + HISTORICAL}


def likelihood(study: Study, state: tuple, disrupted: bool, independent: bool = False) -> dict:
    """P(public outcome | fixed latent world, purchase); missing is observable."""
    claim = study.claim
    if study.kind == "audit":
        return {out: 0.8 if out == state[4] else 0.1 for out in range(3)}
    if study.kind == "history":
        strength, weight, missing = P["historical_loading"], 1.0, 0.0
    elif study.kind == "reuse":
        strength, weight, missing = P["historical_loading"], OVERLAPS[state[4]], 0.1 if disrupted else 0.0
    elif study.kind == "fresh":
        strength, weight, missing = 0.28, 0.0, 0.25 if disrupted else 0.05
    else:
        strength, weight, missing = 0.44, 0.0, 0.38 if disrupted else 0.08
    adjusted_weight = 0.0 if independent else weight
    positive = 0.5 + strength * state[claim] + P["shared_loading"] * adjusted_weight * state[claim + 2]
    return {0: (1 - missing) * (1 - positive), 1: (1 - missing) * positive, MISSING: missing}


def elapsed(study: Study, disrupted: bool) -> int:
    return study.duration + int(disrupted and study.kind == "target")


def updated(history: tuple, name: str, outcome: int) -> tuple:
    return tuple(sorted((*history, (name, outcome))))


class Planner:
    def __init__(self, disrupted: bool):
        self.disrupted = disrupted

    @cache
    def vector(self, name: str, outcome: int, independent: bool) -> tuple:
        return tuple(likelihood(BY_NAME[name], state, self.disrupted, independent).get(outcome, 0)
                     for state in STATES)

    @cache
    def belief(self, history: tuple, independent: bool = False) -> tuple:
        weights = PRIOR
        for name, outcome in history:
            weights = posterior(weights, self.vector(name, outcome, independent))
        return weights

    @cache
    def distribution(self, name: str, history: tuple, independent: bool) -> tuple:
        weights = self.belief(history, independent)
        possible = likelihood(BY_NAME[name], STATES[0], self.disrupted)
        return tuple((outcome, mass) for outcome in possible
                     if (mass := fsum(w * x for w, x in zip(
                         weights, self.vector(name, outcome, independent), strict=True))) > 0)

    @cache
    def deployment(self, history: tuple, independent: bool) -> tuple:
        weights = self.belief(history, independent)
        means = tuple(fsum(w * state[claim] for w, state in zip(weights, STATES, strict=True))
                      for claim in range(2))
        deploy = tuple(value > P["threshold"] for value in means)
        value = fsum(value - P["threshold"] for value, take in zip(means, deploy, strict=True) if take)
        return deploy, value, means

    def feasible(self, history: tuple, credits: int, time: int) -> tuple:
        taken = {name for name, _ in history}
        return tuple(study for study in STUDIES if study.name not in taken and study.cost <= credits
                     and elapsed(study, self.disrupted) <= time)

    @cache
    def fixed_value(self, history: tuple, schedule: tuple, independent: bool) -> float:
        if not schedule:
            return self.deployment(history, independent)[1]
        first, *rest = schedule
        return fsum(mass * self.fixed_value(updated(history, first, outcome), tuple(rest), independent)
                    for outcome, mass in self.distribution(first, history, independent)
                    ) - BY_NAME[first].cost * P["utility_charge"]

    @cache
    def fixed(self, history: tuple, credits: int, time: int, independent: bool = False) -> tuple:
        choices = self.feasible(history, credits, time)
        schedules = [()]
        for study in choices:
            for prefix in tuple(schedules):
                option = (*prefix, study.name)
                rows = [BY_NAME[name] for name in option]
                if (sum(row.cost for row in rows) <= credits
                        and sum(elapsed(row, self.disrupted) for row in rows) <= time):
                    schedules.append(option)
        return max(schedules, key=lambda plan: (self.fixed_value(history, plan, independent),
                                                -sum(BY_NAME[name].cost for name in plan)))

    @cache
    def adaptive(self, history: tuple, credits: int, time: int) -> tuple[str, float]:
        decision, value = STOP, self.deployment(history, False)[1]
        for row in self.feasible(history, credits, time):
            expected = fsum(
                mass * self.adaptive(updated(history, row.name, outcome), credits - row.cost,
                                     time - elapsed(row, self.disrupted))[1]
                for outcome, mass in self.distribution(row.name, history, False)
            ) - row.cost * P["utility_charge"]
            if expected > value + 1e-12:
                decision, value = row.name, expected
        return decision, value


PLANNERS = {False: Planner(False), True: Planner(True)}


def draw_outcome(seed: int, study: Study, state: tuple, disrupted: bool) -> int:
    masses = likelihood(study, state, disrupted)
    return rng(seed, "outcome", study.name).choices(tuple(masses), weights=tuple(masses.values()))[0]


def run(planner: Planner, history: tuple, outcomes: dict, policy: str, effects: tuple) -> tuple:
    independent = policy == "independent"
    credits, time = P["credits"], P["deadline"]
    schedule = planner.fixed(history, credits, time, independent) if policy in ("fixed", "independent") else ()
    trace = []
    while True:
        if policy == "adaptive":
            decision, _ = planner.adaptive(history, credits, time)
        else:
            if policy == "replan":
                schedule = planner.fixed(history, credits, time)
            decision, schedule = (schedule[0], schedule[1:]) if schedule else (STOP, ())
        if decision == STOP:
            break
        row = BY_NAME[decision]
        purchase = P["deadline"] - time
        credits -= row.cost
        time -= elapsed(row, planner.disrupted)
        available = P["deadline"] - time
        observed = outcomes[decision]
        history = updated(history, decision, observed)
        trace.append({"action": decision, "time": purchase, "available_at": available,
                      "report": observed, "remaining": credits})
    deploy, _, means = planner.deployment(history, independent)
    value = fsum(effect - P["threshold"] for take, effect in zip(deploy, effects, strict=True) if take)
    score = value - (P["credits"] - credits) * P["utility_charge"]
    recovery = fsum(((1 + forecast) / 2 - (effect == 1))**2
                    for forecast, effect in zip(means, effects, strict=True)) / len(effects)
    trace.append({"action": STOP, "time": P["deadline"] - time, "deploy": list(deploy),
                  "positive_probabilities": [(1 + effect) / 2 for effect in means]})
    return score, recovery, trace


def world(seed: int, scenario: str) -> dict:
    if scenario not in (SPEC["development"], SPEC["heldout"]):
        raise ValueError(f"Unknown scenario: {scenario}")
    disrupted = scenario == SPEC["heldout"]
    planner = PLANNERS[disrupted]
    state = rng(seed, "latent").choice(STATES)
    history = tuple((study.name, draw_outcome(seed, study, state, disrupted)) for study in HISTORICAL)
    outcomes = {study.name: draw_outcome(seed, study, state, disrupted) for study in STUDIES}
    rows = {policy: run(planner, history, outcomes, policy, state[:2]) for policy in POLICIES}
    return {"scores": {key: row[0] for key, row in rows.items()},
            "recovery": {key: row[1] for key, row in rows.items()},
            "public": {"historical": dict(history), "policies": {key: row[2] for key, row in rows.items()}},
            "truth": {"target_effects": list(state[:2]), "overlap": OVERLAPS[state[4]],
                      "potential_outcomes": outcomes}}


def microcase() -> dict[str, float]:
    historical = BY_NAME["history-0"]
    reuse = BY_NAME["reuse-A"]
    states = ((1, 1, -1, 1, 1), (1, 1, 1, 1, 1))
    h = tuple(likelihood(historical, state, False)[1] for state in states)
    r = tuple(likelihood(reuse, state, False)[1] for state in states)
    means = (fsum(h) / 2, fsum(r) / 2)
    covariance = fsum(x * y for x, y in zip(h, r, strict=True)) / 2 - means[0] * means[1]
    planner = PLANNERS[True]
    history = (("history-0", 1),)
    prior = planner.belief(history)
    given_missing = planner.belief(updated(history, "fresh-A", MISSING))
    return {"half_overlap_marginal": means[1], "half_overlap_covariance": covariance,
            "missing_total_variation": fsum(abs(a - b) for a, b in zip(prior, given_missing, strict=True)) / 2}
