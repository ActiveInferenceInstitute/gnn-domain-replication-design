"""Weighted finite populations for the overlap procurement model."""
from fractions import Fraction
from functools import lru_cache
from itertools import product
from random import Random


@lru_cache(maxsize=16)
def _population(settings):
    p = {k: Fraction(str(v)) for k, v in settings}
    half = Fraction(1, 2)
    rows, weights = [], []
    for e, s in product((-1, 1), repeat=2):
        for o, h, reuse, fresh in product((False, True), repeat=4):
            prob = Fraction(1, 4)
            factors = ((o, p["overlap_prevalence"]),
                       (h, half + e*p["historical_signal"] + s*p["shock"]),
                       (reuse, half + e*p["reuse_signal"] + o*s*p["shock"]),
                       (fresh, half + e*p["fresh_signal"]))
            for v, q in factors:
                if q < 0 or q > 1:
                    raise ValueError("invalid release law")
                prob *= q if v else 1-q
            rows.append(dict(effect=e, shock=s, overlap=o, history=h, reuse=reuse, fresh=fresh))
            weights.append(prob)
    if sum(weights) != 1:
        raise ArithmeticError("invalid path mass")
    return rows, weights


def generate(seed, p):
    rows, weights = _population(tuple(sorted(p.items())))
    return Random(seed).choices(rows, [float(x) for x in weights])[0].copy()


def _cost(d, p):
    duration = dict(stop=0, reuse=1, fresh=2)[d["source"]] + d["audited"]*p["audit_delay"]
    if duration > p["deadline"]:
        raise ValueError("late report")
    return d["audited"]*p["audit_price"] + p.get(d["source"]+"_price", 0)


def _resolve(world, decision):
    audited = decision["audited"]
    key = str(bool(world["overlap"])) if audited else "unconditional"
    branch = decision["choices"][key]
    source = branch["source"]
    report = "None" if source == "stop" else str(bool(world[source]))
    outcome = branch["outcomes"][report]
    return dict(source=source, audited=audited, fee=branch["fee"],
                probability=outcome["probability"], deploy=outcome["deploy"])


def score(world, decision, p):
    d = _resolve(world, decision)
    cost = _cost(d, p)
    if abs(cost-d["fee"]) > 1e-12:
        raise ArithmeticError("fee mismatch")
    prob = d["probability"]
    if world["effect"] > 0:
        prob = 1-prob
    return dict(score=d["deploy"]*(world["effect"]-p["deployment_threshold"])-cost,
                recovery=prob*prob, audited=int(d["audited"]), fees=cost)


def _risk(op, p):
    rows, probs = _population(tuple(sorted(p.items())))
    rational = {k: Fraction(str(v)) for k,v in p.items()}
    risks = {}
    for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
        total = Fraction(0)
        for w, mass in zip(rows, probs):
            if mass:
                d = _resolve(w, op.decide(op.observe(w, p), p, arm))
                reward = d["deploy"] * (w["effect"] - rational["deployment_threshold"])
                total += mass * (reward - _cost(d, rational))
        risks[arm] = float(total)
    return risks


def diagnostics(op):
    p = op.SPEC["parameters"]
    data = dict(paths=64)
    for phase, update in op.SPEC["settings"].items():
        for key, val in _risk(op, p | update).items():
            data[f"{phase}_{key}"] = val
    for price, delay in product((0, .005, .02), (1, 2, 3)):
        a, b = _risk(op, p | dict(audit_price=price, audit_delay=delay)).values()
        data[f"price{price}_delay{delay}_gain"] = b-a
    return data
