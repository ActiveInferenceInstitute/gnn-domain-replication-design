"""Evaluator-only proper scores and terminal decisions."""

import math
from statistics import NormalDist

from .design import Forecast

INTERVAL_Z = NormalDist().inv_cdf(0.95)


def terminal(forecasts: Forecast, threshold: float) -> dict:
    return {
        claim: {
            "mean": mean,
            "variance": variance,
            "interval90": [
                mean - INTERVAL_Z * math.sqrt(variance),
                mean + INTERVAL_Z * math.sqrt(variance),
            ],
            "deploy": mean > threshold,
        }
        for claim, (mean, variance) in forecasts.items()
    }


def score(forecasts: dict, truth: dict[str, float], threshold: float) -> dict:
    claims = {}
    for claim, outcome in forecasts.items():
        actual = truth[claim]
        mean, variance = outcome["mean"], outcome["variance"]
        low, high = outcome["interval90"]
        claims[claim] = {
            "negative_log_density": 0.5
            * (math.log(2 * math.pi * variance) + (actual - mean) ** 2 / variance),
            "covered": low <= actual <= high,
            "deployment_regret": max(actual - threshold, 0)
            - (actual - threshold) * outcome["deploy"],
        }
    n = len(claims)
    return {
        "claims": claims,
        "mean_negative_log_density": math.fsum(
            row["negative_log_density"] for row in claims.values()
        )
        / n,
        "coverage90": sum(row["covered"] for row in claims.values()) / n,
        "mean_deployment_regret": math.fsum(row["deployment_regret"] for row in claims.values())
        / n,
    }
