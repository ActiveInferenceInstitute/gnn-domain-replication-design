"""Generate a hidden seeded world and reveal each result after the action."""

import math
import random
from dataclasses import asdict, dataclass

from .cohorts import Config, Observation, Study, dot, loadings, posterior, prior, target_loadings
from .design import POLICIES, PublicView, best_plan
from .score import score, terminal


@dataclass(frozen=True, slots=True)
class World:
    claim_effects: dict[str, float]
    transfer_offsets: dict[str, float]
    lab_offsets: dict[str, float]
    cohort_offsets: dict[str, float]
    target_effects: dict[str, float]
    historical: tuple[Observation, ...]
    potential_outcomes: dict[str, Observation]


def generate(config: Config, seed: int) -> World:
    rng = random.Random(seed)
    means, variances = prior(config)
    latent = [mu + math.sqrt(v) * rng.gauss(0, 1) for mu, v in zip(means, variances, strict=True)]
    nc = len(config.claims)
    cohorts = {
        cohort: math.sqrt(v) * rng.gauss(0, 1)
        for cohort, v in zip(config.cohorts, config.priors["cohort_variance"], strict=True)
    }

    def observe(study: Study) -> Observation:
        estimate = (
            dot(loadings(study, config), latent)
            + cohorts[study.cohort]
            + math.sqrt(study.residual_variance) * rng.gauss(0, 1)
        )
        return Observation(**asdict(study), estimate=estimate)

    return World(
        dict(zip(config.claims, latent[:nc], strict=True)),
        dict(zip(config.claims, latent[nc : 2 * nc], strict=True)),
        dict(zip(config.labs, latent[2 * nc :], strict=True)),
        cohorts,
        {claim: dot(target_loadings(claim, config), latent) for claim in config.claims},
        tuple(observe(study) for study in config.historical),
        {action.study.id: observe(action.study) for action in config.actions},
    )


def run(config: Config, world: World, policy: str) -> tuple[dict, dict]:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy}")
    aware = policy != "independent"
    historical = tuple(Observation.from_public(asdict(row)) for row in world.historical)
    view = PublicView(historical, (), config.budget)
    fixed_plan, fixed_value = (
        best_plan(config, view, aware=aware) if policy != "adaptive" else ((), 0.0)
    )
    actions = {action.study.id: action for action in config.actions}
    events = []
    while True:
        if policy == "adaptive":
            plan, estimated_value = best_plan(config, view, aware=aware)
        else:
            plan = fixed_plan[len(view.completed) :]
            estimated_value = fixed_value if not view.completed else None
        decision = plan[0] if plan else "stop"
        event = {
            "tick": config.budget - view.remaining,
            "pre_action": asdict(view),
            "plan": list(plan),
            "estimated_plan_gain": estimated_value,
            "decision": decision,
            "action_kind": actions[decision].kind if plan else "stop",
            "cost": actions[decision].cost if plan else 0,
        }
        events.append(event)
        if not plan:
            break
        action = actions[decision]
        # Access the result only after the plan and chosen action have been fixed.
        observation = world.potential_outcomes[decision]
        if (
            Study(**{key: getattr(observation, key) for key in Study.__dataclass_fields__})
            != action.study
        ):
            raise ValueError(f"Selected observation does not match design {decision}")
        observation = Observation.from_public(asdict(observation))
        event["reveal"] = asdict(observation)
        view = PublicView(
            view.observations + (observation,),
            view.completed + (decision,),
            view.remaining - action.cost,
        )
    forecasts = terminal(
        posterior(view.observations, config, aware=aware), config.deployment_threshold
    )
    public = {
        "schema": "gnn-replication/public-v1",
        "policy": policy,
        "budget": config.budget,
        "target_context": config.target_context,
        "time_unit": config.time_unit,
        "effect_unit": config.effect_unit,
        "events": events,
        "terminal": {"spent": config.budget - view.remaining, "forecasts": forecasts},
    }
    hidden = {
        "schema": "gnn-replication/evaluator-v1",
        "world": asdict(world),
        "score": score(forecasts, world.target_effects, config.deployment_threshold),
    }
    return public, hidden
