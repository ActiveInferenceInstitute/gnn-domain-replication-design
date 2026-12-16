"""Find which paired pilot worlds determine equal-spend log-loss rankings."""
import json
from itertools import combinations
from math import fsum, isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCORE = "mean_negative_log_density"
CONTRASTS = (
    ("Fixed - independent", "pilot", "fixed", "independent", 6),
    ("Adaptive - fixed", "pilot", "adaptive", "fixed", 6),
    ("Fresh - reanalysis", "equal_spend", "One fresh sample", "Three reanalyses", 3),
)


def paired_worlds(left: list[dict], right: list[dict], spend: int) -> list[dict]:
    left_by_seed = {row["seed"]: row for row in left}
    right_by_seed = {row["seed"]: row for row in right}
    if len(left_by_seed) != len(left) or len(right_by_seed) != len(right):
        raise ValueError("Duplicate world seed")
    if set(left_by_seed) != set(right_by_seed) or len(left) < 2:
        raise ValueError("Need at least two matched world seeds")
    pairs = []
    for seed in sorted(left_by_seed):
        a, b = left_by_seed[seed], right_by_seed[seed]
        if a["spent"] != spend or b["spent"] != spend:
            raise ValueError(f"Unexpected spend for seed {seed}")
        if not isfinite(a[SCORE]) or not isfinite(b[SCORE]):
            raise ValueError(f"Nonfinite score for seed {seed}")
        pairs.append({"seed": seed, "left_log_loss": a[SCORE], "right_log_loss": b[SCORE],
                      "difference": a[SCORE] - b[SCORE]})
    return pairs


def influence(pairs: list[dict]) -> dict:
    differences = [pair["difference"] for pair in pairs]
    seeds = [pair["seed"] for pair in pairs]
    n = len(pairs)
    full = fsum(differences) / n
    leave_one_out = [
        {"omitted_seed": seed, "mean_difference": round(fsum(differences[:i] + differences[i + 1:]) / (n - 1), 12)}
        for i, seed in enumerate(seeds)
    ]

    direction = 1 if full > 0 else -1
    minimal_omissions = []
    for size in range(n):
        for omitted in combinations(range(n), size):
            remaining_sum = fsum(difference for index, difference in enumerate(differences)
                                 if index not in omitted)
            if full == 0 or direction * remaining_sum <= 0:
                minimal_omissions.append({
                    "omitted_seeds": [seeds[index] for index in omitted],
                    "mean_difference": round(remaining_sum / (n - size), 12),
                })
        if minimal_omissions:
            break

    return {
        "mean_difference": round(full, 12),
        "worlds_favoring_left": sum(value < 0 for value in differences),
        "worlds_favoring_right": sum(value > 0 for value in differences),
        "tied_worlds": differences.count(0),
        "leave_one_out": leave_one_out,
        "minimum_omissions_to_erase": len(minimal_omissions[0]["omitted_seeds"]) if minimal_omissions else None,
        "minimum_omission_sets": minimal_omissions,
    }


def measure(pilot: dict) -> dict:
    contrasts = {}
    for label, section, left, right, spend in CONTRASTS:
        worlds = pilot[section]["worlds"]
        paired = paired_worlds(worlds[left], worlds[right], spend)
        contrasts[label] = {
            "left": left, "right": right, "spend_per_world": spend,
            "paired_worlds": paired, **influence(paired),
        }
    counts = [contrast["minimum_omissions_to_erase"] for contrast in contrasts.values()]
    return {
        "question": "How much do particular matched worlds drive the equal-spend forecast rankings?",
        "finding": (
            f"At least {counts[0]} paired worlds had to be omitted to erase the fixed advantage over "
            f"independent pooling, {counts[1]} to erase the fixed advantage over adaptive, and "
            f"{counts[2]} to erase the fresh advantage over reanalysis."
        ),
        "limitation": "Targeted omission measures influence in ten simulated worlds per contrast.",
        "panel": {
            "title": "Worlds needed to erase log-loss lead", "unit": "minimum omitted paired worlds",
            "labels": ["Fixed vs pooled", "Fixed vs adaptive", "Fresh vs reanal."],
            "values": counts,
            "caption": "Fewer necessary deletions indicate a ranking that depends more on particular paired fixture worlds.",
        },
        "contrasts": contrasts,
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    path = Path(__file__).resolve().parents[1] / "evidence/pilot.json"
    pilot = json.loads(path.read_bytes())
    result = measure(pilot)
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
