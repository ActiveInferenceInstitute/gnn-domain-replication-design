"""A registered multisite replication with outcome-dependent disclosure."""

from random import Random

SPEC = dict(
    name="Registry-aware multisite replication",
    question="Does modeling the disclosure pattern of registered sites improve generalization decisions?",
    unit="net deployment utility per multisite replication", direction="max",
    baseline="available_site_only", proposal="registry_likelihood",
    latent="population_effect", observation="site_disclosures", action="population_deployment",
    mechanism="Treat missing reports as observations using calibrated site-specific disclosure rates.",
    stress="Shift negative-result disclosure away from nominal rates and increase site heterogeneity.",
    recovery="Brier loss for the sign of the population effect.",
    limitation="All sites are registered and conditionally independent given the population effect.",
    parameters=dict(sites=14, signal=0.22, heterogeneity=0.28, publish_positive=0.90,
                    publish_negative=0.30, policy_publish_negative=0.30,
                    negative_report_gap=0.10, deployment_threshold=0.15),
    settings=dict(development={}, mechanism=dict(publish_negative=0.90, policy_publish_negative=0.90,
                                                  negative_report_gap=0.0),
                  stress=dict(publish_negative=0.13, heterogeneity=0.52)),
)


def negative_rate(p, track, nominal=False):
    key = "policy_publish_negative" if nominal else "publish_negative"
    return max(0.0, p[key] - track * p["negative_report_gap"])


def positive_rate(p, effect, track):
    return 0.5 + p["signal"] * effect * (1 - track * p["heterogeneity"])


def generate(seed, p):
    rng = Random(seed)
    effect = rng.choice((-1, 1))
    rows = []
    for index in range(p["sites"]):
        track = index % 2
        positive = rng.random() < positive_rate(p, effect, track)
        report_rate = p["publish_positive"] if positive else negative_rate(p, track)
        rows.append(dict(track=track, positive=positive, reported=rng.random() < report_rate))
    return dict(effect=effect, sites=rows)


def observe(world, p):
    return dict(registry=[[row["track"], row["positive"] if row["reported"] else None]
                          for row in world["sites"]])


def likelihood(report, positive, pos_rate, neg_rate):
    if report is True:
        return positive * pos_rate
    if report is False:
        return (1 - positive) * neg_rate
    return positive * (1 - pos_rate) + (1 - positive) * (1 - neg_rate)


def decide(obs, p, arm):
    masses = []
    for effect in (-1, 1):
        mass = 1.0
        for track, report in obs["registry"]:
            positive = positive_rate(p, effect, track)
            if arm == "available_site_only":
                if report is not None:
                    mass *= positive if report else 1 - positive
            else:
                mass *= likelihood(report, positive, p["publish_positive"], negative_rate(p, track, nominal=True))
        masses.append(mass)
    posterior = masses[1] / sum(masses) if sum(masses) else 0.5
    return dict(probability=posterior, deploy=2 * posterior - 1 > p["deployment_threshold"])


def score(world, decision, p):
    utility = world["effect"] - p["deployment_threshold"] if decision["deploy"] else 0.0
    return dict(score=utility, recovery=(int(world["effect"] == 1) - decision["probability"]) ** 2)
