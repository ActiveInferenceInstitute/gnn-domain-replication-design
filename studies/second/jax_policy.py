"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def replication(rows, p, proposed):
    packed = as_float(
        [
            [[track, -1 if report is None else int(report)] for track, report in o["registry"]]
            for o in rows
        ]
    )

    def policy(data):
        track, report = data.T
        pr = 0.5 + p["signal"] * as_float([-1, 1])[:, None] * (1 - track * p["heterogeneity"])
        if proposed:
            # The disclosed policy law can differ from the generating law.
            pos = p["publish_positive"]
            neg = jnp.maximum(0, p["policy_publish_negative"] - track * p["negative_report_gap"])
            missing = pr * (1 - pos) + (1 - pr) * (1 - neg)
            mass = jnp.where(report < 0, missing, jnp.where(report == 1, pr * pos, (1 - pr) * neg))
        else:
            mass = jnp.where(report < 0, 1.0, jnp.where(report == 1, pr, 1 - pr))
        likelihood = jnp.prod(mass, axis=1)
        total = jnp.sum(likelihood)
        posterior = jnp.where(total == 0, 0.5, likelihood[1] / jnp.where(total == 0, 1.0, total))
        return jnp.stack([posterior, 2 * posterior - 1 > p["deployment_threshold"]])

    return [{"probability": v, "deploy": bool(d)} for v, d in batched(policy, packed)]

KERNELS = {"replication-design": replication}
