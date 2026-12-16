"""Disclosure risk by track-specific positive, negative and missing counts."""
from itertools import product
from math import comb, fsum
from random import Random


def _law(p, sign, track):
    yes = .5 + sign*p["signal"]*(1-track*p["heterogeneity"])
    pos = p["publish_positive"]
    neg = max(0, p["publish_negative"]-track*p["negative_report_gap"])
    return yes*pos, (1-yes)*neg, yes*(1-pos), (1-yes)*(1-neg)


def generate(seed, p):
    rng = Random(seed)
    effect = 2*rng.getrandbits(1)-1
    sites = [None]*p["sites"]
    flags = [(True, True), (False, True), (True, False), (False, False)]
    for track in (0, 1):
        pairs = rng.choices(flags, _law(p, effect, track), k=len(sites[track::2]))
        sites[track::2] = [dict(track=track, positive=v, reported=r) for v, r in pairs]
    return dict(sites=sites, effect=effect)


def score(world, decision, p):
    utility = {False: 0., True: world["effect"]-p["deployment_threshold"]}[decision["deploy"]]
    err = decision["probability"] if world["effect"] < 0 else 1-decision["probability"]
    return dict(score=utility, recovery=err*err, missing=sum(not v["reported"] for v in world["sites"]))


def _counts(p, sign, track):
    n = (p["sites"]+1-track)//2
    a, b, c, d = _law(p, sign, track)
    for i in range(n+1):
        for j in range(n-i+1):
            rest = n-i-j
            outcomes = [True]*i + [False]*j + [None]*rest
            mass = comb(n, i)*comb(n-i, j)*a**i*b**j*(c+d)**rest
            yield [[track, x] for x in outcomes], mass


def _risk(op, p):
    rows = []
    for sign in (-1, 1):
        for (a, ma), (b, mb) in product(_counts(p, sign, 0), _counts(p, sign, 1)):
            prob = .5*ma*mb
            obs = dict(registry=a+b)
            u, v = [op.decide(obs, p, op.SPEC[key]) for key in ("baseline", "proposal")]
            gain = (v["deploy"]-u["deploy"])*(sign-p["deployment_threshold"])
            improvement = ((u["probability"]-(sign > 0))**2-(v["probability"]-(sign > 0))**2)
            rows.append((prob, prob*gain, prob*improvement, prob*(u["deploy"] != v["deploy"])))
    mass, gain, brier, distinct = map(fsum, zip(*rows))
    if abs(mass-1) > 1e-10:
        raise ArithmeticError("population mass")
    return dict(gain=gain, brier_improvement=brier, distinct=distinct)


def diagnostics(op):
    p = op.SPEC["parameters"]
    out = {}
    for phase, updates in op.SPEC["settings"].items():
        for key, v in _risk(op, p | updates).items():
            out[phase+"_"+key] = v
    for actual, nominal in product((.13, .30), repeat=2):
        adjusted = p | dict(publish_negative=actual, policy_publish_negative=nominal)
        for key, v in _risk(op, adjusted).items():
            out[f"actual{actual}_assumed{nominal}_{key}"] = v
    return out
