"""Replication funding with an overlap audit and a sequential deadline."""

from itertools import product
from random import Random

SPEC = dict(
    name="Priced and delayed overlap audits",
    question="When is an overlap audit worth buying before selecting a replication source?",
    unit="net deployment utility per funding decision", direction="max",
    baseline="fixed_source", proposal="priced_audit",
    latent="cohort_overlap", observation="funding_reports", action="deployment_choice",
    mechanism="Evaluate the net expected value of access to an audit-conditioned replication source.",
    stress="Increase high-overlap prevalence, charge more for an audit, and delay its release.",
    recovery="Brier loss on the sign of the true deployment effect.",
    limitation="Binary evidence and an exact overlap audit simplify actual procurement and reporting.",
    parameters=dict(overlap_prevalence=0.5, audit_price=0.005, audit_delay=1, deadline=3,
                    shock=0.32, historical_signal=0.18, reuse_signal=0.12, fresh_signal=0.20,
                    reuse_price=0.02, fresh_price=0.13, deployment_threshold=0.40),
    settings=dict(development={}, mechanism=dict(overlap_prevalence=0.66, audit_price=0.0),
                  stress=dict(overlap_prevalence=0.85, audit_price=0.07, audit_delay=3)),
)

DURATION = {"reuse": 1, "fresh": 2}


def generate(seed, p):
    rng = Random(seed)
    effect, shock = (rng.choice((-1, 1)) for _ in range(2))
    overlap = rng.random() < p["overlap_prevalence"]
    history = rng.random() < 0.5 + p["historical_signal"] * effect + p["shock"] * shock
    reuse = rng.random() < 0.5 + p["reuse_signal"] * effect + p["shock"] * shock * overlap
    fresh = rng.random() < 0.5 + p["fresh_signal"] * effect
    return dict(effect=effect, overlap=overlap, shock=shock, history=history, reuse=reuse, fresh=fresh)


def observe(world, p):
    # Only the historical report is available before the policy chooses whether
    # to buy the audit and which source to buy. Audit and source outcomes are
    # released through the contingent plan returned by decide.
    return dict(history=world["history"])


def posterior(history, p):
    rows = []
    for effect, shock, overlap in product((-1, 1), (-1, 1), (False, True)):
        chance = 0.5 + p["historical_signal"] * effect + p["shock"] * shock
        prior = p["overlap_prevalence"] if overlap else 1 - p["overlap_prevalence"]
        weight = prior * (chance if history else 1 - chance)
        if weight:
            rows.append((effect, shock, overlap, weight))
    return rows


def forecast(rows, source, p):
    total = sum(row[3] for row in rows)
    if source == "stop":
        probability = sum(w for e, _, _, w in rows if e == 1) / total
        return {None: (1.0, probability)}
    masses = {False: [0.0, 0.0], True: [0.0, 0.0]}
    for effect, shock, overlap, weight in rows:
        positive = 0.5 + p[source + "_signal"] * effect
        if source == "reuse":
            positive += p["shock"] * shock * overlap
        masses[True][effect == 1] += weight * positive
        masses[False][effect == 1] += weight * (1 - positive)
    return {report: (sum(mass) / total, mass[1] / sum(mass))
            for report, mass in masses.items() if sum(mass)}


def best_source(rows, remaining, p):
    options = {}
    for source in ("stop", *DURATION):
        if source != "stop" and DURATION[source] > remaining:
            continue
        fee = p[source + "_price"] if source != "stop" else 0.0
        expected = sum(m * max(0.0, 2 * prob - 1 - p["deployment_threshold"])
                       for m, prob in forecast(rows, source, p).values())
        options[source] = (expected - fee, fee)
    source = max(options, key=lambda option: (options[option][0], -options[option][1]))
    value, fee = options[source]
    return source, value, fee


def _branch(rows, remaining, p, extra_fee=0.0):
    source, _, fee = best_source(rows, remaining, p)
    outcomes = {
        str(report): dict(probability=probability,
                          deploy=2 * probability - 1 > p["deployment_threshold"])
        for report, (_, probability) in forecast(rows, source, p).items()
    }
    return dict(source=source, fee=fee + extra_fee, outcomes=outcomes)


def decide(obs, p, arm):
    rows = posterior(obs["history"], p)
    _, value, _ = best_source(rows, p["deadline"], p)
    remaining = p["deadline"] - p["audit_delay"]
    groups = {overlap: [row for row in rows if row[2] == overlap] for overlap in (False, True)}
    branches = {"unconditional": _branch(rows, p["deadline"], p)}
    for overlap, group in groups.items():
        if group:
            branches[str(overlap)] = _branch(group, remaining, p, p["audit_price"])
    audited = False
    if arm == "priced_audit" and remaining >= min(DURATION.values()):
        plans = {overlap: best_source(group, remaining, p)
                 for overlap, group in groups.items() if group}
        total = sum(row[3] for row in rows)
        audit_value = sum(sum(row[3] for row in groups[overlap]) / total * plan[1]
                          for overlap, plan in plans.items()) - p["audit_price"]
        audited = audit_value > value + 1e-12
    return dict(audited=audited, choices=branches)


def resolve(world, decision, p):
    audited = decision["audited"]
    key = str(bool(world["overlap"])) if audited else "unconditional"
    branch = decision["choices"][key]
    source = branch["source"]
    report = "None" if source == "stop" else str(bool(world[source]))
    outcome = branch["outcomes"][report]
    return dict(source=source, audited=audited, fee=branch["fee"],
                probability=outcome["probability"], deploy=outcome["deploy"])


def score(world, decision, p):
    resolved = resolve(world, decision, p)
    utility = (world["effect"] - p["deployment_threshold"]) if resolved["deploy"] else 0.0
    return dict(score=utility - resolved["fee"],
                recovery=(int(world["effect"] == 1) - resolved["probability"]) ** 2)
