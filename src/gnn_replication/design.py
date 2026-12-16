"""Finite budget design using conditional Gaussian deployment value."""

import math
from dataclasses import dataclass
from itertools import combinations

from .cohorts import Action, Config, Observation, posterior

POLICIES = ("independent", "fixed", "adaptive")
type Forecast = dict[str, tuple[float, float]]


@dataclass(frozen=True, slots=True)
class PublicView:
    observations: tuple[Observation, ...]
    completed: tuple[str, ...]
    remaining: int


def affordable(config: Config, view: PublicView) -> list[tuple[Action, ...]]:
    selected = [action for action in config.actions if action.study.id in view.completed]
    available = [action for action in config.actions if action not in selected]
    new_used = any(action.study.cohort == config.new_cohort for action in selected)
    plans = []
    for count in range(min(len(available), view.remaining) + 1):
        for plan in combinations(available, count):
            if (
                sum(action.cost for action in plan) <= view.remaining
                and int(new_used) + sum(action.study.cohort == config.new_cohort for action in plan)
                <= 1
            ):
                plans.append(plan)
    return plans


def positive_part(mean: float, variance: float) -> float:
    """E[max(X, 0)] for a Gaussian X."""
    if variance <= 0:
        return max(mean, 0.0)
    sd = math.sqrt(variance)
    standardized = mean / sd
    pdf = math.exp(-0.5 * standardized**2) / math.sqrt(2 * math.pi)
    cdf = 0.5 * math.erfc(-standardized / math.sqrt(2))
    return sd * pdf + mean * cdf


def value(current: Forecast, future: Forecast, threshold: float) -> float:
    return math.fsum(
        positive_part(mean - threshold, max(variance - future[claim][1], 0.0))
        - positive_part(mean - threshold, 0.0)
        for claim, (mean, variance) in current.items()
    )


def best_plan(config: Config, view: PublicView, *, aware: bool) -> tuple[tuple[str, ...], float]:
    current = posterior(view.observations, config, aware=aware)
    best_score = 0.0
    best_cost = 0
    best_ids: tuple[str, ...] = ()
    for plan in affordable(config, view):
        if not plan:
            continue
        future = posterior(
            view.observations, config, aware=aware, planned=tuple(action.study for action in plan)
        )
        score = value(current, future, config.deployment_threshold)
        cost = sum(action.cost for action in plan)
        ids = tuple(action.study.id for action in plan)
        if score > best_score + 1e-12 or (
            abs(score - best_score) <= 1e-12 and (cost, ids) < (best_cost, best_ids)
        ):
            best_ids, best_score, best_cost = ids, score, cost
    return best_ids, best_score
