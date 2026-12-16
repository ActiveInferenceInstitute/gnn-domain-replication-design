"""Replay a synthetic world with a public trace and a separate evaluator file."""

import argparse
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "src"))

from gnn_replication.cohorts import (  # noqa: E402
    ACTION_COSTS,
    Config,
    Study,
    incidence,
    load_config,
    target_loadings,
)
from gnn_replication.design import POLICIES, PublicView, best_plan  # noqa: E402
from gnn_replication.replay import generate, run  # noqa: E402
from gnn_replication.score import terminal  # noqa: E402


def encode(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def read_json(data: bytes) -> dict:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate key {key}")
            result[key] = value
        return result

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def symbol_path(symbol: object) -> str:
    return f"{symbol.__module__.rsplit('.', 1)[-1]}.{symbol.__qualname__}"


def verify_binding(config: Config, binding: dict, source: Path) -> str:
    source_bytes = source.read_bytes()
    source_hash = sha256(source_bytes).hexdigest()
    if source_hash != binding["source_sha256"]:
        raise ValueError("Domain model binding digest mismatch")
    if (
        binding["schema"] != "gnn-replication/model-binding-v1"
        or binding["config_schema"] != config.schema
    ):
        raise ValueError("Domain model binding schema mismatch")
    axes = {key: len(getattr(config, key)) for key in ("claims", "labs", "cohorts", "contexts")}
    if binding["axes"] != axes:
        raise ValueError("Domain model axes mismatch")
    if binding["clock"] != {
        "horizon": config.budget,
        "unit": config.time_unit,
        "rule": symbol_path(run),
    }:
        raise ValueError("Domain model clock mismatch")
    if binding["decisions"] != ACTION_COSTS | {"stop": 0}:
        raise ValueError("Domain model decision costs mismatch")
    state = source_bytes.decode("utf-8").partition("## StateSpaceBlock\n")[2]
    state = state.partition("## Connections\n")[0]
    factors = {line.partition("[")[0] for line in state.splitlines() if "[" in line}
    prior_names = {
        "cohort": ("cohort_variance",),
        "delta": ("transfer_variance",),
        "lab": ("lab_variance",),
        "theta": ("claim_mean", "claim_variance"),
    }
    if any(name not in config.priors for names in prior_names.values() for name in names):
        raise ValueError("Domain model prior factors mismatch")
    executable_factors = {
        **{
            factor: ", ".join(f"priors.{name}" for name in names)
            for factor, names in prior_names.items()
        },
        "Z": symbol_path(incidence),
        "action": symbol_path(best_plan),
        "deploy": symbol_path(terminal),
        "estimate": symbol_path(generate),
        "remaining": f"{symbol_path(PublicView)}.{PublicView.remaining.__name__}",
        "residual": f"{Study.__name__}.{Study.residual_variance.__name__}",
        "target": symbol_path(target_loadings),
    }
    if factors != executable_factors.keys() or binding["factors"] != executable_factors:
        raise ValueError("Domain model factors mismatch")
    return source_hash


def revision() -> dict:
    try:
        head = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=BASE, stderr=subprocess.DEVNULL
        )
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=BASE, stderr=subprocess.DEVNULL
        )
    except (OSError, subprocess.CalledProcessError):
        return {"git_revision": None, "git_dirty": None}
    return {"git_revision": head.decode("ascii").strip(), "git_dirty": bool(dirty)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--policy", choices=POLICIES, default="adaptive")
    args = parser.parse_args()
    data = args.config.read_bytes()
    config = load_config(read_json(data))
    binding = read_json((BASE / "models/replication-design.binding.json").read_bytes())
    source_hash = verify_binding(config, binding, BASE / "models/replication-design.gnn.md")
    public, evaluator = run(config, generate(config, args.seed), args.policy)
    public["seed"] = args.seed
    public["config_sha256"] = sha256(data).hexdigest()
    public["source_sha256"] = source_hash
    public["execution"] = revision()
    public_bytes = encode(public)
    evaluator["public_sha256"] = sha256(public_bytes).hexdigest()
    hidden_file = args.output.with_name(args.output.stem + ".evaluator.json")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    hidden_file.write_bytes(encode(evaluator))
    args.output.write_bytes(public_bytes)
    print(f"{args.policy}: {public['terminal']['spent']}/{config.budget} budget units")


if __name__ == "__main__":
    main()
