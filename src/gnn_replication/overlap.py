"""Change the shared fraction of cohort error without changing marginal variances."""
import math
from dataclasses import replace

from .cohorts import Config, Observation, Study, posterior
from .design import PublicView, affordable, best_plan, value


def shared_error(
    config: Config, history: tuple[Observation, ...], weight: float
) -> tuple[Config, tuple[Observation, ...]]:
    """Reallocate unshared cohort variance to independent study residuals."""
    if type(weight) not in (int, float) or not 0 <= weight <= 1:
        raise ValueError("Shared fraction must be a probability")
    prior = config.priors["cohort_variance"]
    private = dict(zip(config.cohorts, ((1 - weight) * v for v in prior), strict=True))

    def transform[T: Study](study: T) -> T:
        return replace(study, residual_variance=study.residual_variance + private[study.cohort])

    revised = replace(
        config,
        priors=config.priors | {"cohort_variance": tuple(weight * v for v in prior)},
        historical=tuple(map(transform, config.historical)),
        actions=tuple(replace(a, study=transform(a.study)) for a in config.actions),
    )
    return revised, tuple(map(transform, history))


def allocation_loss(
    config: Config, observations: tuple[Observation, ...], selected: tuple[str, ...]
) -> float:
    """Price a fixed initial purchase using only the reference model and public history."""
    view = PublicView(observations, (), config.budget)
    allowed = {tuple(sorted(a.study.id for a in plan)): plan for plan in affordable(config, view)}
    key = tuple(sorted(selected))
    if key not in allowed:
        raise ValueError("Unknown, repeated or infeasible action")
    studies = tuple(a.study for a in allowed[key])
    current = posterior(observations, config, aware=True)
    future = posterior(observations, config, aware=True, planned=studies)
    proposed = value(current, future, config.deployment_threshold)
    _, maximum = best_plan(config, view, aware=True)
    if proposed > maximum + 1e-12 or not math.isfinite(proposed):
        raise ArithmeticError("Reference valuation inconsistent")
    return maximum - proposed
