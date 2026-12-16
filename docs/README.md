# Developer guide

[Project entry](../README.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `sh run.sh` on Python 3.12 or later. Use `uv run --frozen --offline python -m unittest discover -s tests` for a locked environment. No credentials, network or sibling clone are required. The offline gate exercises the v1 control and the domain replay.

The [methods note](methods.md) specifies the covariance, deployment objective, policy information boundary, and budget clock. The [domain binding](../models/replication-design.binding.json) associates each notation factor with executable code. `tests/independent_scorer.py` reads a configuration and two serialized traces, reconstructs the forecasts using direct pairwise covariance, validates the budget and event order, and checks the reported scores.

```sh
python3 scripts/paper_data.py
```

This regenerates [pilot evidence](../evidence/pilot.json) from ten matched simulation worlds and the separate seed 17 replay. The [reproducibility chapter](manuscript/05_reproducibility.md) maps claims to the evidence fields and describes the offline verification.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
