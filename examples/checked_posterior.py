"""Validate public axis labels before calling the registered forecast routine."""

from itertools import chain

from gnn_replication.cohorts import Config, Observation, Study, posterior


def checked_posterior(
    observations: tuple[Observation, ...],
    config: Config,
    *,
    aware: bool,
    planned: tuple[Study, ...] = (),
) -> dict[str, tuple[float, float]]:
    """Check labels on every supplied row, including missing and planned studies."""
    for row in chain(observations, planned):
        if (
            row.claim not in config.claims
            or row.lab not in config.labs
            or row.cohort not in config.cohorts
            or row.context not in config.contexts
        ):
            raise ValueError(f"Unknown study axis label: {row.id}")
    return posterior(observations, config, aware=aware, planned=planned)
