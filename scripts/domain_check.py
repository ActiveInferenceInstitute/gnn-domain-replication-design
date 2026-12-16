"""Compare Gaussian variance floors under matched shared and fresh designs."""

import json
import math
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.gnn_replication.cohorts import Study, load_config, noise_covariance, posterior

COUNTS = (1, 2, 4, 8, 16)
VARIANCES = ((1, 1), (2, 1), (1, 3))


def exact_variance(n, shared, private, *, reused):
    """Unit effect prior and normal likelihood based on the sufficient sample mean."""
    noise = shared + Fraction(private, n) if reused else Fraction(shared + private, n)
    return noise / (1 + noise)


def build():
    fixture = load_config(json.loads((ROOT / "fixtures/small.json").read_text()))
    claim = fixture.claims[0]
    cohorts = tuple(f"cohort-{i}" for i in range(max(COUNTS)))
    rows = []
    for shared, private in VARIANCES:
        config = replace(
            fixture, cohorts=cohorts, priors=fixture.priors | {
                "claim_variance": (1.0,) * len(fixture.claims),
                "transfer_variance": (0.0,) * len(fixture.claims),
                "lab_variance": (0.0,) * len(fixture.labs),
                "cohort_variance": (float(shared),) * len(cohorts),
            },
        )
        for n in COUNTS:
            estimates = {}
            for reused in (True, False):
                design = tuple(
                    Study(f"study-{i}", claim, config.labs[0], config.target_context,
                          cohorts[0 if reused else i], float(private))
                    for i in range(n)
                )
                noise = noise_covariance(design, config, aware=True)
                if any(noise[i][i] != shared + private for i in range(n)):
                    raise ArithmeticError("Changed the marginal precision")
                computed = posterior((), config, aware=True, planned=design)[claim][1]
                exact = exact_variance(n, shared, private, reused=reused)
                if not math.isclose(computed, float(exact), rel_tol=1e-12):
                    raise ArithmeticError("Matrix and sufficient-mean solutions differ")
                estimates["same_cohort" if reused else "distinct_cohorts"] = str(exact)
            rows.append({"reports": n, "shared_variance": shared,
                         "private_variance": private, "shared_cohort_floor": str(Fraction(shared, 1 + shared)),
                         **estimates})
    return {
        "schema": "gnn-replication/cohort-floor-v1",
        "question": "At identical report count and marginal precision, what variance can repeated cohort use remove?",
        "finding": "With unit shared and unit private variance, sixteen reports leave posterior "
                   "variance 17/33 when reusing a cohort and 1/9 across distinct cohorts.",
        "limitation": "The scalar design removes laboratory and transfer uncertainty and assigns no study "
                      "costs. The variance floor does not select a funding plan.",
        "measures": {"prior_variance": 1, "rows": rows},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
