"""Sequential procurement and disclosure for new primary-study traces."""

from copy import deepcopy

from .operators import DURATION, SPEC, best_source, forecast, posterior


def observe(world, p):
    """History is available before any purchase."""
    return {"history": world["history"]}


def _rows(obs, p):
    rows = posterior(obs["history"], p)
    if "audit_release" in obs:
        rows = [row for row in rows if row[2] == obs["audit_release"]]
    return rows


def decide(obs, p, arm):
    """Choose an audit, a report or a stop using only released information."""
    rows = _rows(obs, p)
    remaining = p["deadline"] - p["audit_delay"]
    if "audit_release" in obs:
        return best_source(rows, remaining, p)[0]
    source, value, _ = best_source(rows, p["deadline"], p)
    if arm == "priced_audit" and remaining >= min(DURATION.values()):
        total = sum(row[3] for row in rows)
        audit_value = 0.0
        for overlap in (False, True):
            group = [row for row in rows if row[2] == overlap]
            if group:
                mass = sum(row[3] for row in group) / total
                audit_value += mass * best_source(group, remaining, p)[1]
        if audit_value - p["audit_price"] > value + 1e-12:
            return "audit"
    return source


def _deployment(obs, p, source):
    """Use only the purchased report, or the current posterior on a stop."""
    report = None if source == "stop" else obs["releases"][source]
    _, probability = forecast(_rows(obs, p), source, p)[report]
    return probability, 2 * probability - 1 > p["deployment_threshold"]


def play(world, p, arm):
    """Charge for and deliver at most one audit followed by at most one report."""
    if arm not in (SPEC["baseline"], SPEC["proposal"]):
        raise ValueError("unknown arm")
    if p["audit_delay"] < 0 or p["deadline"] < 0:
        raise ValueError("invalid procurement calendar")
    obs = observe(world, p)
    source = decide(deepcopy(obs), p.copy(), arm)
    audited = source == "audit"
    elapsed = 0
    fee = 0.0
    if audited:
        if p["audit_delay"] + min(DURATION.values()) > p["deadline"]:
            raise ValueError("unavailable or late audit")
        elapsed += p["audit_delay"]
        fee += p["audit_price"]
        obs["audit_release"] = world["overlap"]
        source = decide(deepcopy(obs), p.copy(), arm)

    if source != "stop":
        if source not in DURATION or elapsed + DURATION[source] > p["deadline"]:
            raise ValueError("unavailable or late report")
        fee += p[source + "_price"]
        obs["releases"] = {source: world[source]}
    probability, deploy = _deployment(deepcopy(obs), p.copy(), source)
    return obs, dict(
        source=source, audited=audited, fee=fee, probability=probability, deploy=deploy
    )
