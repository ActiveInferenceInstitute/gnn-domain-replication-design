"""Source-bound numerical controls for one synthetic model, Python 3.12+."""
from hashlib import sha256
import json
import math
from pathlib import Path
from sys import argv

ROOT = Path(__file__).resolve().parent
PROJECT = "gnn-replication"


def require(ok, message="Reference identity failed"):
    if not ok:
        raise ValueError(message)


def read_model(root=ROOT):
    data = json.loads((root / "models/record.json").read_text())
    original = (root / "models/reference.gnn.md").read_bytes()
    require(data["sha256"] == sha256(original).hexdigest(), "Stale source receipt")
    require(data["repository"] == PROJECT, "Wrong project")
    require(all(type(v) in (float, int) and math.isfinite(v)
                for v in data["parameters"].values()), "Non-finite input")
    return data


ACTIONS = ("repeat", "fresh", "stop")

def entropy(ps):
    return -sum(x*math.log(x) for x in ps if x>0)

def evaluate(p,rho):
    require(0<=rho<=1 and 0<p["prior_yes"]<1)
    prior=[p["prior_yes"],1-p["prior_yes"]]
    scores=[]; details={}
    for a in ACTIONS:
        cond=[]
        for state in ("yes","no"):
            if a=="stop": channel=[0.,0.,1.]
            else:
                v=p[a+"_"+state]; m=p[a+"_missing"]
                require(0<=v<=1 and 0<=m<=1)
                r=rho if a=="repeat" else 0.
                channel=[r+(1-r)*(1-m)*v,(1-r)*(1-m)*(1-v),(1-r)*m]
            require(abs(sum(channel)-1)<1e-12 and min(channel)>=0)
            cond.append(channel)
        q=[sum(prior[s]*cond[s][k] for s in range(2)) for k in range(3)]
        gain=entropy(q)-sum(prior[s]*entropy(cond[s]) for s in range(2))
        # Independent form: expected posterior KL divergence.
        post=[prior[0]*cond[0][k]/q[k] if q[k] else None for k in range(3)]
        check=sum(q[k]*sum(v*math.log(v/prior[i]) for i,v in enumerate((x,1-x)) if v>0)
                  for k,x in enumerate(post) if x is not None)
        require(abs(gain-check)<1e-12 and -1e-12<=gain<=entropy(prior)+1e-12)
        cost=0 if a=="stop" else p[a+"_cost"]
        require(cost>=0)
        scores.append(gain-cost)
        details[a]=dict(gain=gain,cost=cost,net=scores[-1],reports=q,posterior_yes=post)
    w=[math.exp(p["precision"]*(x-max(scores))) for x in scores]
    for a,weight in zip(ACTIONS,w):
        details[a]["probability"]=weight/sum(w)
    require(abs(sum(v["probability"] for v in details.values())-1)<1e-12)
    return dict(choice=ACTIONS[scores.index(max(scores))],actions=details)


def compute(p):
    require(p["precision"] > 0)
    result = evaluate(p, p["copy_probability"])["actions"]
    return {key + "_net": item["net"] for key, item in result.items()}


def run():
    data = read_model()
    values = compute(data["parameters"])
    return {"schema": "gnn-research/reference-v1", "repository": PROJECT,
            "case": data["case"], "stage": "synthetic", "source_sha256": data["sha256"],
            "metrics": {k: round(v, 12) for k, v in values.items()}}


if __name__ == "__main__":
    if argv[1:] == ["--check"]:
        expected = json.loads((ROOT / "tests/expected.json").read_text())
        require(run() == expected, "Expected values or input identity changed")
        print(PROJECT, "synthetic reference passed")
    elif not argv[1:]:
        print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
    else:
        raise SystemExit("Run python reference.py [--check]")
