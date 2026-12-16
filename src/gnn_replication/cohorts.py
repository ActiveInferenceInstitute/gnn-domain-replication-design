"""Validated public evidence and Gaussian conditioning with shared cohorts."""

import math
from dataclasses import dataclass

type Matrix = list[list[float]]
ACTION_COSTS = {"reanalysis": 1, "new_sample": 3, "target_assessment": 4}


def finite(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


@dataclass(frozen=True, slots=True)
class Study:
    id: str
    claim: str
    lab: str
    context: str
    cohort: str
    residual_variance: float


@dataclass(frozen=True, slots=True)
class Observation(Study):
    estimate: float | None

    @classmethod
    def from_public(cls, value: dict) -> "Observation":
        if set(value) != set(cls.__dataclass_fields__):
            raise ValueError("Observation contains missing or forbidden fields")
        if value["estimate"] is not None and not finite(value["estimate"]):
            raise ValueError("Observation estimate must be finite or null")
        if not finite(value["residual_variance"]) or value["residual_variance"] <= 0:
            raise ValueError("Observation residual variance must be positive")
        if any(
            not isinstance(value[key], str) or not value[key]
            for key in ("id", "claim", "lab", "context", "cohort")
        ):
            raise ValueError("Observation study identifiers must be nonempty strings")
        return cls(**value)


@dataclass(frozen=True, slots=True)
class Action:
    study: Study
    kind: str
    cost: int


@dataclass(frozen=True, slots=True)
class Config:
    schema: str
    claims: tuple[str, ...]
    labs: tuple[str, ...]
    cohorts: tuple[str, ...]
    contexts: tuple[str, ...]
    target_context: str
    new_cohort: str
    budget: int
    time_unit: str
    effect_unit: str
    deployment_threshold: float
    priors: dict[str, tuple[float, ...]]
    historical: tuple[Study, ...]
    actions: tuple[Action, ...]


def load_config(record: dict) -> Config:
    if (
        set(record) != set(Config.__dataclass_fields__)
        or record["schema"] != "gnn-replication/design-v1"
    ):
        raise ValueError("Unsupported config schema or fields")
    axes = {"claims": 3, "labs": 2, "cohorts": 3, "contexts": 2}
    for axis, count in axes.items():
        labels = record[axis]
        if (
            not isinstance(labels, list)
            or len(labels) != count
            or any(not isinstance(label, str) or not label for label in labels)
            or len(set(labels)) != count
        ):
            raise ValueError(f"Invalid {axis} axis")
    target = record["target_context"]
    new_cohort = record["new_cohort"]
    if target not in record["contexts"] or new_cohort not in record["cohorts"]:
        raise ValueError("Unbound target context or new cohort")
    if type(record["budget"]) is not int or record["budget"] != 6:
        raise ValueError("The design-v1 budget is six")
    if not finite(record["deployment_threshold"]):
        raise ValueError("Invalid deployment threshold")
    if any(
        not isinstance(record[key], str) or not record[key] for key in ("time_unit", "effect_unit")
    ):
        raise ValueError("Missing unit labels")
    sizes = {
        "claim_mean": 3,
        "claim_variance": 3,
        "transfer_variance": 3,
        "lab_variance": 2,
        "cohort_variance": 3,
    }
    priors = record["priors"]
    if set(priors) != set(sizes):
        raise ValueError("Unexpected prior factors")
    for factor, size in sizes.items():
        if (
            not isinstance(priors[factor], list)
            or len(priors[factor]) != size
            or any(not finite(x) or (factor != "claim_mean" and x < 0) for x in priors[factor])
        ):
            raise ValueError(f"Invalid {factor} prior")

    if any(
        common + transfer <= 0
        for common, transfer in zip(
            priors["claim_variance"], priors["transfer_variance"], strict=True
        )
    ):
        raise ValueError("Each claim must have positive target variance")

    def study(spec: dict) -> Study:
        observation = Observation.from_public(dict(spec, estimate=None))
        for axis, key in (
            ("claims", "claim"),
            ("labs", "lab"),
            ("contexts", "context"),
            ("cohorts", "cohort"),
        ):
            if getattr(observation, key) not in record[axis]:
                raise ValueError(f"Study {observation.id} has unknown {key}")
        return Study(**spec)

    historical = tuple(study(spec) for spec in record["historical"])
    actions = []
    for spec in record["actions"]:
        kind, cost = spec["kind"], spec["cost"]
        if kind not in ACTION_COSTS or type(cost) is not int or cost != ACTION_COSTS[kind]:
            raise ValueError("Unknown design or inconsistent cost")
        candidate = study(
            {key: value for key, value in spec.items() if key not in {"kind", "cost"}}
        )
        if (candidate.cohort == new_cohort) != (kind != "reanalysis"):
            raise ValueError("Action cohort must match allocation kind")
        if (candidate.context == target) != (kind == "target_assessment"):
            raise ValueError("Action context must match allocation kind")
        if kind == "reanalysis" and not any(
            (old.claim, old.context, old.cohort)
            == (candidate.claim, candidate.context, candidate.cohort)
            for old in historical
        ):
            raise ValueError(
                "Reanalysis requires a historical claim in the reused cohort and context"
            )
        actions.append(Action(candidate, kind, cost))
    if any(item.cohort == new_cohort for item in historical):
        raise ValueError("Reserved new cohort must be historically unobserved")
    ids = [item.id for item in historical] + [action.study.id for action in actions]
    if len(ids) != len(set(ids)) or "stop" in ids:
        raise ValueError("Study identifiers must be unique and distinct from stop")
    return Config(
        **(
            record
            | {key: tuple(record[key]) for key in axes}
            | {
                "priors": {key: tuple(values) for key, values in priors.items()},
                "historical": historical,
                "actions": tuple(sorted(actions, key=lambda action: action.study.id)),
            }
        )
    )


def unique(observations: tuple[Observation, ...]) -> tuple[Observation, ...]:
    by_id: dict[str, Observation] = {}
    for observation in observations:
        if observation.id in by_id and by_id[observation.id] != observation:
            raise ValueError(f"Conflicting observation ID: {observation.id}")
        by_id[observation.id] = observation
    return tuple(by_id[key] for key in sorted(by_id))


def incidence(studies: tuple[Study, ...], cohorts: tuple[str, ...]) -> Matrix:
    return [[float(study.cohort == cohort) for cohort in cohorts] for study in studies]


def covariance(studies: tuple[Study, ...], config: Config, *, aware: bool) -> Matrix:
    z = incidence(studies, config.cohorts)
    variances = config.priors["cohort_variance"]
    return [
        [
            math.fsum(a * v * b for a, v, b in zip(z[i], variances, z[j], strict=True))
            if aware or i == j
            else 0.0
            for j in range(len(studies))
        ]
        for i in range(len(studies))
    ]


def noise_covariance(studies: tuple[Study, ...], config: Config, *, aware: bool) -> Matrix:
    matrix = covariance(studies, config, aware=aware)
    for i, study in enumerate(studies):
        matrix[i][i] += study.residual_variance
    return matrix


def loadings(study: Study, config: Config) -> list[float]:
    return (
        [float(study.claim == claim) for claim in config.claims]
        + [
            float(study.claim == claim and study.context == config.target_context)
            for claim in config.claims
        ]
        + [float(study.lab == lab) for lab in config.labs]
    )


def dot(a: list[float], b: list[float]) -> float:
    return math.fsum(x * y for x, y in zip(a, b, strict=True))


def solve(matrix: Matrix, rhs: list[float]) -> list[float]:
    """Solve one symmetric positive-definite system by Cholesky factors."""
    n = len(matrix)
    lower = [[0.0] * n for _ in matrix]
    for i in range(n):
        for j in range(i + 1):
            reduced = matrix[i][j] - dot(lower[i][:j], lower[j][:j])
            lower[i][j] = math.sqrt(reduced) if i == j else reduced / lower[j][j]
    forward = [0.0] * n
    result = [0.0] * n
    for i in range(n):
        forward[i] = (rhs[i] - dot(lower[i][:i], forward[:i])) / lower[i][i]
    for i in reversed(range(n)):
        column = [lower[j][i] for j in range(i + 1, n)]
        result[i] = (forward[i] - dot(column, result[i + 1 :])) / lower[i][i]
    return result


def prior(config: Config) -> tuple[list[float], list[float]]:
    means = list(config.priors["claim_mean"]) + [0.0] * (len(config.claims) + len(config.labs))
    variances = (
        list(config.priors["claim_variance"])
        + list(config.priors["transfer_variance"])
        + list(config.priors["lab_variance"])
    )
    return means, variances


def target_loadings(claim: str, config: Config) -> list[float]:
    hit = [float(claim == name) for name in config.claims]
    return hit + hit + [0.0] * len(config.labs)


def posterior(
    observations: tuple[Observation, ...],
    config: Config,
    *,
    aware: bool,
    planned: tuple[Study, ...] = (),
) -> dict[str, tuple[float, float]]:
    """Estimate target means and forecast each marginal variance under a design."""
    known = tuple(row for row in unique(observations) if row.estimate is not None)
    for row in known:
        if (
            row.claim not in config.claims
            or row.lab not in config.labs
            or row.cohort not in config.cohorts
            or row.context not in config.contexts
        ):
            raise ValueError(f"Unknown observation axis label: {row.id}")
    studies = known + planned
    design = [loadings(row, config) for row in studies]
    means, variances = prior(config)
    weighted = [[x * v for x, v in zip(row, variances, strict=True)] for row in design]
    marginal = noise_covariance(studies, config, aware=aware)
    for i, row in enumerate(weighted):
        for j, column in enumerate(design):
            marginal[i][j] += dot(row, column)
    n = len(known)
    residuals = [row.estimate - dot(design[i], means) for i, row in enumerate(known)]
    alpha = solve([row[:n] for row in marginal[:n]], residuals)
    result = {}
    for claim in config.claims:
        target = target_loadings(claim, config)
        weights = [x * v for x, v in zip(target, variances, strict=True)]
        cross = [dot(weights, row) for row in design]
        mean = dot(target, means) + dot(cross[:n], alpha)
        variance = dot(weights, target) - dot(cross, solve(marginal, cross))
        result[claim] = mean, max(variance, 0.0)
    return result
