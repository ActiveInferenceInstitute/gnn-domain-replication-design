"""Reconstruct conditional forecasts and scores without importing domain code."""

import argparse
import json
import math
from hashlib import sha256
from itertools import combinations
from pathlib import Path

Z90 = 1.6448536269514715
TOLERANCE = 1e-12


def require_finite(value: object) -> None:
    if isinstance(value, dict):
        for item in value.values():
            require_finite(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            require_finite(item)
    elif type(value) is float and not math.isfinite(value):
        raise ValueError("Nonfinite number in replay input")


def decode(data: bytes) -> dict:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate JSON member in replay input")
        return obj

    def reject_constant(token: str) -> None:
        raise ValueError(f"Invalid JSON number {token}")

    obj = json.loads(data, object_pairs_hook=unique, parse_constant=reject_constant)
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    require_finite(obj)
    return obj


def close(observed: object, expected: float) -> bool:
    if type(observed) not in (int, float):
        return False
    return abs(observed - expected) <= TOLERANCE


def inverse(matrix: list[list[float]]) -> list[list[float]]:
    width = len(matrix)
    augmented = [row[:] + [float(i == j) for j in range(width)] for i, row in enumerate(matrix)]
    for i in range(width):
        pivot = max(range(i, width), key=lambda j: abs(augmented[j][i]))
        augmented[i], augmented[pivot] = augmented[pivot], augmented[i]
        scale = augmented[i][i]
        augmented[i] = [value / scale for value in augmented[i]]
        for j in range(width):
            if j != i:
                scale = augmented[j][i]
                augmented[j] = [
                    a - scale * b for a, b in zip(augmented[j], augmented[i], strict=True)
                ]
    return [row[width:] for row in augmented]


def forecasts(config: dict, records: list[dict], aware: bool) -> dict[str, tuple[float, float]]:
    # Direct pairwise covariance auditable from evidence IDs, with no incidence or loading matrix.
    by_id = {}
    for record in records:
        if record["id"] in by_id and by_id[record["id"]] != record:
            raise ValueError("Observations conflict on ID")
        by_id[record["id"]] = record
    observed = [record for record in by_id.values() if record["estimate"] is not None]
    priors = config["priors"]
    claims = config["claims"]
    mean = dict(zip(claims, priors["claim_mean"], strict=True))
    common = dict(zip(claims, priors["claim_variance"], strict=True))
    transfer = dict(zip(claims, priors["transfer_variance"], strict=True))
    cohort = dict(zip(config["cohorts"], priors["cohort_variance"], strict=True))
    lab = dict(zip(config["labs"], priors["lab_variance"], strict=True))
    target = config["target_context"]
    covariance = []
    for first in observed:
        row = []
        for second in observed:
            same = first["id"] == second["id"]
            value = first["residual_variance"] if same else 0.0
            if first["cohort"] == second["cohort"] and (same or aware):
                value += cohort[first["cohort"]]
            if first["lab"] == second["lab"]:
                value += lab[first["lab"]]
            if first["claim"] == second["claim"]:
                value += common[first["claim"]]
                if first["context"] == target == second["context"]:
                    value += transfer[first["claim"]]
            row.append(value)
        covariance.append(row)
    weights = inverse(covariance)
    predictions = {}
    for claim in claims:
        cross = [
            (
                (common[claim] + (transfer[claim] if row["context"] == target else 0))
                if row["claim"] == claim
                else 0.0
            )
            for row in observed
        ]
        gains = [sum(entry * cov for entry, cov in zip(row, cross, strict=True)) for row in weights]
        predictions[claim] = (
            mean[claim]
            + sum(
                gain * (row["estimate"] - mean[row["claim"]])
                for gain, row in zip(gains, observed, strict=True)
            ),
            common[claim]
            + transfer[claim]
            - sum(gain * cov for gain, cov in zip(gains, cross, strict=True)),
        )
    return predictions


def best_plan(
    config: dict, records: list[dict], history: list[str], remaining: int, aware: bool
) -> tuple[list[str], float]:
    actions = {row["id"]: row for row in config["actions"]}
    available = sorted(actions.keys() - set(history))
    fresh_cohort = config["new_cohort"]
    fresh_used = any(actions[choice]["cohort"] == fresh_cohort for choice in history)
    current = forecasts(config, records, aware)
    threshold = config["deployment_threshold"]
    best_ids, best_cost, best_gain = (), 0, 0.0
    for count in range(1, min(len(available), remaining) + 1):
        for ids in combinations(available, count):
            studies = [actions[choice] for choice in ids]
            cost = sum(row["cost"] for row in studies)
            if (
                cost > remaining
                or fresh_used + sum(row["cohort"] == fresh_cohort for row in studies) > 1
            ):
                continue
            # Prospective observations alter covariance irrespective of their numerical outcomes.
            future = forecasts(
                config, records + [row | {"estimate": 0.0} for row in studies], aware
            )
            gains = []
            for claim, (mean, variance) in current.items():
                delta = mean - threshold
                reduction = variance - future[claim][1]
                if reduction > 0:
                    sd = math.sqrt(reduction)
                    z = delta / sd
                    expected = (
                        sd * math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
                        + delta * math.erfc(-z / math.sqrt(2)) / 2
                    )
                    gains.append(expected - max(delta, 0.0))
            gain = math.fsum(gains)
            if gain > best_gain + TOLERANCE or (
                close(gain, best_gain) and (cost, ids) < (best_cost, best_ids)
            ):
                best_ids, best_cost, best_gain = ids, cost, gain
    return list(best_ids), best_gain


def replay_score(config: dict, public: dict, evaluator: dict) -> dict:
    require_finite((config, public, evaluator))
    policy = public["policy"]
    if policy not in ("independent", "fixed", "adaptive"):
        raise ValueError("Unknown recorded policy")
    aware = policy != "independent"
    records = list(evaluator["world"]["historical"])
    by_id = {action["id"]: action for action in config["actions"]}
    history = []
    remaining = config["budget"]
    new_used = False
    events = public["events"]
    if not events or events[-1]["decision"] != "stop":
        raise ValueError("Missing terminal stop")
    fixed_plan = None
    for index, event in enumerate(events):
        expected_view = {"observations": records, "completed": history, "remaining": remaining}
        if event["pre_action"] != expected_view or event["tick"] != config["budget"] - remaining:
            raise ValueError("Public event ordering or history differs")
        if policy == "adaptive" or fixed_plan is None:
            expected_plan, gain = best_plan(config, records, history, remaining, aware)
            fixed_plan = expected_plan
        else:
            expected_plan, gain = fixed_plan[len(history) :], None
        choice = expected_plan[0] if expected_plan else "stop"
        kind = by_id[choice]["kind"] if expected_plan else "stop"
        claimed_gain = event["estimated_plan_gain"]
        if (
            event["plan"] != expected_plan
            or event["decision"] != choice
            or event["action_kind"] != kind
            or (claimed_gain is not None if gain is None else not close(claimed_gain, gain))
        ):
            raise ValueError(f"Recorded plan, gain or decision differs at event {index}")
        if choice == "stop":
            if index != len(events) - 1 or event["cost"] != 0 or "reveal" in event:
                raise ValueError("Stop must be the final zero-cost event")
            break
        action = by_id[choice]
        new = action["cohort"] == config["new_cohort"]
        if (
            choice in history
            or action["cost"] > remaining
            or event["cost"] != action["cost"]
            or (new and new_used)
        ):
            raise ValueError("Infeasible budget or cohort allocation")
        if event["reveal"] != evaluator["world"]["potential_outcomes"][choice]:
            raise ValueError("Selected reveal differs from matched evaluator world")
        records.append(event["reveal"])
        history.append(choice)
        remaining -= action["cost"]
        new_used = new_used or new
    if public["terminal"]["spent"] != config["budget"] - remaining:
        raise ValueError("Terminal spend mismatch")
    predicted = forecasts(config, records, aware)
    claimed = public["terminal"]["forecasts"]
    if claimed.keys() != predicted.keys():
        raise ValueError("Terminal forecast claims differ from the configuration")
    total_loss = total_cover = total_regret = 0.0
    for claim, (mean, variance) in predicted.items():
        actual = evaluator["world"]["target_effects"][claim]
        if not close(claimed[claim]["mean"], mean) or not close(
            claimed[claim]["variance"], variance
        ):
            raise ValueError(f"Forecast mismatch: {claim}")
        width = Z90 * math.sqrt(variance)
        threshold = config["deployment_threshold"]
        deployment = mean > threshold
        interval = claimed[claim]["interval90"]
        if (
            claimed[claim]["deploy"] is not deployment
            or not isinstance(interval, list)
            or len(interval) != 2
            or not close(interval[0], mean - width)
            or not close(interval[1], mean + width)
        ):
            raise ValueError(f"Terminal forecast metadata mismatch: {claim}")
        loss = (
            math.log(math.sqrt(2 * math.pi * variance))
            + ((actual - mean) / math.sqrt(variance)) ** 2 / 2
        )
        cover = abs(actual - mean) <= width
        regret = abs(actual - threshold) if deployment != (actual > threshold) else 0
        reported = evaluator["score"]["claims"][claim]
        if (
            not close(reported["negative_log_density"], loss)
            or reported["covered"] is not cover
            or not close(reported["deployment_regret"], regret)
        ):
            raise ValueError(f"Evaluator claim score differs: {claim}")
        total_loss += loss
        total_cover += cover
        total_regret += regret
    n = len(predicted)
    result = {
        "mean_negative_log_density": total_loss / n,
        "coverage90": total_cover / n,
        "mean_deployment_regret": total_regret / n,
    }
    claimed_scores = evaluator["score"]
    if (
        claimed_scores.keys() != result.keys() | {"claims"}
        or claimed_scores["claims"].keys() != predicted.keys()
        or any(not close(claimed_scores[key], value) for key, value in result.items())
    ):
        raise ValueError("Evaluator scores differ from independent results")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("config", "public", "evaluator"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    raw = args.public.read_bytes()
    public, evaluator = decode(raw), decode(args.evaluator.read_bytes())
    if sha256(raw).hexdigest() != evaluator["public_sha256"]:
        raise ValueError("Evaluator trace is not paired with these public bytes")
    configuration = args.config.read_bytes()
    if sha256(configuration).hexdigest() != public["config_sha256"]:
        raise ValueError("Unmatched configuration digest")
    result = replay_score(decode(configuration), public, evaluator)
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
