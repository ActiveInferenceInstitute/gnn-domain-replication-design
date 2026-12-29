# Replication design API

The local `gnn_replication` modules support this checkout’s synthetic allocation replay. The [small fixture](../../fixtures/small.json) specifies the design. Supply estimates separately. These examples assume a source checkout.

## Load a design and pass public evidence

- [`load_config(record)`](../../src/gnn_replication/cohorts.py#L69) takes a decoded `gnn-replication/design-v1` JSON object and returns a `Config`. `Config.historical` preserves the fixture order of its `Study` rows. `Config.actions` sorts its `Action` objects by study ID. The loader checks the fixed axes (three claims, two labs, three cohorts, two contexts), six-unit budget, prior dimensions and variances, unique IDs, and consistency of action costs, cohorts and contexts. Each `Action` holds `study`, `kind` and `cost`.
- A [`Study`](../../src/gnn_replication/cohorts.py#L15) describes a measurement with `id`, `claim`, `lab`, `context`, `cohort` and positive `residual_variance`. Pass historical or purchased results through [`Observation.from_public(value)`](../../src/gnn_replication/cohorts.py#L29). It requires those exact fields plus `estimate`, rejects extra fields and empty identifiers, and requires finite numeric values (or `None` for `estimate`). Use `None` for a missing result. A numeric zero counts as evidence. Pass an unpurchased action’s `Study` in `planned`.

## Forecast and choose a plan

[`posterior(observations, config, *, aware, planned=())`](../../src/gnn_replication/cohorts.py#L257) takes a tuple of `Observation` rows and an optional tuple of planned `Study` rows. It returns `{claim: (target_mean, target_variance)}` in standardized effect and squared effect units. Exact duplicate observations count once. Conflicting observations with the same ID raise `ValueError`. Null rows contribute no likelihood. Planned studies affect forecast variances only. `aware=False` removes cross-report cohort covariance but retains each study's cohort variance and the shared claim and lab effects.

The [registered implementation](../../src/gnn_replication/cohorts.py#L265) checks the axes of observations with estimates. It skips null observations before that check and trusts planned studies. For manually assembled inputs, call [`checked_posterior`](../../examples/checked_posterior.py#L8) with the same arguments. This example checks claim, lab, context and cohort labels on every row, including missing results and plans with no observations. Only callers of this helper get the additional checks. The existing `best_plan`, `run` and independent scorer do not call it. Use `Observation.from_public` for public fields and `load_config` for planned studies. See the [contribution guide](../HANDOFF.md) before changing a registered input.

[`PublicView(observations, completed, remaining)`](../../src/gnn_replication/design.py#L14) holds public rows, completed action IDs and remaining budget. [`affordable(config, view)`](../../src/gnn_replication/design.py#L20) returns a list of feasible action tuples, including the empty tuple. It excludes completed actions and permits at most one use of the reserved fresh cohort across completed and proposed purchases. Reanalysis costs 1, a fresh source sample 3, and target assessment 4. Use a plan from `affordable` and keep planned IDs distinct from observed IDs. Repeating a planned study can count its precision twice.

[`best_plan(config, view, *, aware)`](../../src/gnn_replication/design.py#L55) returns `(action_ids, expected_gain)`. It maximizes expected improvement in deployment utility at `config.deployment_threshold` subject to the budget constraint. Ties prefer lower cost and then lexicographic IDs. An empty tuple with gain `0.0` means stop.

## One report and one possible purchase

From the repository root, start `PYTHONPATH=src python3.15 -B` (or use `python3.14`) and run this standard-library-only example. It reads the fixture without modifying it. The example supplies its own estimate. Forecasting `target-alpha` reduces alpha's variance from `0.386` to `0.172` (rounded), without changing its mean or spending the action's four units.

```python
import json
from dataclasses import asdict
from math import isclose
from pathlib import Path

from examples.checked_posterior import checked_posterior
from gnn_replication.cohorts import Observation, load_config

config = load_config(json.loads(Path("fixtures/small.json").read_text(encoding="utf-8")))
historical = next(study for study in config.historical if study.id == "alpha-paper-a")
report = Observation.from_public({**asdict(historical), "estimate": 0.50})
action = next(action for action in config.actions if action.study.id == "target-alpha")

mean, variance = checked_posterior((report,), config, aware=True)["alpha"]
planned_mean, planned_variance = checked_posterior(
    (report,), config, aware=True, planned=(action.study,)
)["alpha"]
assert mean > config.priors["claim_mean"][config.claims.index("alpha")]
assert isclose(mean, planned_mean) and 0 < planned_variance < variance
print(f"{action.study.id} (cost {action.cost}): variance {variance:.3f} -> {planned_variance:.3f}")
```

## Replay and evaluator boundary

[`run(config, world, policy)`](../../src/gnn_replication/replay.py#L52) drives the simulation. `fixed` and `independent` commit to the initial plan. `adaptive` replans after each reveal. The replay takes the first ID in each current plan, records the public pre-action view, decision, cost and tick, then reveals only that result. A purchase advances the clock by its cost, even if the result is null. `stop` costs zero and reveals nothing. There is no separate scheduling or delay parameter in this replay.

`run` returns `(public, hidden)` dictionaries. `public` contains the event trace and `terminal` spend and per-claim forecasts. [`terminal(forecasts, threshold)`](../../src/gnn_replication/score.py#L11) adds a 90% interval and deploys only when the posterior mean is strictly above the threshold. Keep `hidden` out of planning. It contains synthetic truth, all potential outcomes and the final [`score(forecasts, truth, threshold)`](../../src/gnn_replication/score.py#L26), which reports per-claim and aggregate log loss, coverage and deployment regret. See the [methods note](../methods.md) for the replay assumptions.
