"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def replication(rows, p, proposed):
    # Integrate every sign, cohort shock and overlap indicator. The tables
    # contain counterfactual posteriors for each possible disclosure.
    states = jnp.asarray(list(product((-1, 1), (-1, 1), (0, 1))))
    effects, shocks, overlaps = states.T
    marginal = p["overlap_prevalence"]
    marginal_weights = jnp.where(overlaps, marginal, 1 - marginal)
    history_chance = 0.5 + p["historical_signal"] * effects + p["shock"] * shocks
    chance = jnp.stack(
        (
            jnp.ones_like(history_chance),
            0.5 + p["reuse_signal"] * effects + p["shock"] * shocks * overlaps,
            0.5 + p["fresh_signal"] * effects,
        )
    )
    likelihood = jnp.stack([1 - chance, chance], 1)
    durations = jnp.array([0, 1, 2])
    fees = jnp.array([0.0, p["reuse_price"], p["fresh_price"]])
    delay = p["deadline"] - p["audit_delay"]
    threshold = p["deployment_threshold"]

    def choose(x):
        history, audit, reuse, fresh = x
        base = marginal_weights * jnp.where(history, history_chance, 1 - history_chance)

        def source(mask, remaining):
            weights = base * mask
            total = weights.sum()
            joint = likelihood * weights
            masses = joint.sum(axis=2)
            positive = (joint * (effects == 1)).sum(axis=2)
            probabilities = positive / jnp.where(masses > 0, masses, 1.0)
            utility = jnp.maximum(0.0, 2 * probabilities - 1 - threshold)
            expected = (utility * masses).sum(axis=1) / jnp.where(total > 0, total, 1)
            values = jnp.where(durations <= remaining, expected - fees, -jnp.inf)
            best = jnp.argmin(jnp.where(values == values.max(), fees, jnp.inf))
            return best, values[best], probabilities[best], total

        groups = jnp.stack([jnp.ones_like(overlaps, dtype=bool), overlaps == 0, overlaps == 1])
        indices, values, tables, mass = jax.vmap(source)(
            groups, jnp.array([p["deadline"], delay, delay])
        )
        expected = (
            jnp.where(mass[1:] > 0, mass[1:] / mass[0] * values[1:], 0.0).sum() - p["audit_price"]
        )
        purchase = (proposed and delay >= 1) & (expected > values[0] + 1e-12)
        group = jnp.where(purchase, audit.astype(jnp.int64) + 1, 0)
        index = indices[group]
        answer = jnp.stack([True, reuse, fresh])[index]
        posterior = tables[group, answer.astype(jnp.int64)]
        cost = fees[index] + purchase * p["audit_price"]
        return index, purchase, cost, posterior, 2 * posterior - 1 > threshold

    inputs = [
        [r["history"], r["audit_release"], r["releases"]["reuse"], r["releases"]["fresh"]]
        for r in rows
    ]
    result = _batch(choose, inputs)
    names = ("stop", "reuse", "fresh")
    return [
        dict(source=names[i], audited=paid, fee=price, probability=prob, deploy=deploy)
        for i, paid, price, prob, deploy in zip(*result, strict=True)
    ]

KERNELS = {"replication-design": replication}
