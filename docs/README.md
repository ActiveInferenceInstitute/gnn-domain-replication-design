# Developer guide

[Project entry](../README.md) · [Replication API guide](api/index.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-replication-design.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

The [methods note](methods.md) specifies the covariance, deployment objective, policy information boundary, and budget clock. The [domain binding](../models/replication-design.binding.json) associates each notation factor with executable code. `tests/independent_scorer.py` reads a configuration and two serialized traces, reconstructs the forecasts using direct pairwise covariance, validates the budget and event order, and checks the reported scores.

```sh
python3 scripts/paper_data.py
```

This regenerates [pilot evidence](../evidence/pilot.json) from ten matched simulation worlds and the separate seed 17 replay. The [reproducibility chapter](manuscript/05_reproducibility.md) maps claims to the evidence fields and describes the offline verification.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
