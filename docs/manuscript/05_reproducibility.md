# Reproducibility

## Held-out comparison

The preassigned contrast in Figure [-@fig:panel7] subtracts the mean for `fixed` (shown as Best fixed) from the mean for `adaptive` (shown as Contingent) within matched worlds. The endpoints measure net deployment utility per world. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions.

![Mean net deployment utility per world across the held-out worlds. Higher values are preferred. The first two rows form the paired comparison. 128 held-out worlds; error bars show ±1.96 SE. Paired adaptive-minus-fixed contrast +0.00293 (SE 0.03221; 44 favorable, 47 ties, 37 adverse); higher is better.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Dot plot with ±1.96 SE whiskers of mean held-out net deployment utility per world over 128 worlds: fixed 0.3385 (SE 0.05769), adaptive 0.3414 (SE 0.05929), independent 0.3385 (SE 0.05769), replanning 0.3385 (SE 0.06338). Paired adaptive-minus-fixed difference +0.00293 (SE 0.03221)."}

## Evidence map

Table [-@tbl:evidence-map] maps each reported evidence layer to its generator and checks. Each layer is stored separately because the original controls, independent validation, prospective replication and exploratory analyses use different labels or sampling designs and must not be pooled as independent replications.

| Evidence file | What it records | Generator and checks |
|:--|:--|:--|
| `evidence/pilot.json` | Ten-world Gaussian pilot, alpha variance, equal-spend designs and seed 17 replay | `scripts/paper_data.py`; independent scorer `tests/independent_scorer.py` |
| `evidence/robustness.json` | Leave-one-out and minimum-omission influence of paired pilot worlds | `scripts/robustness.py`; recomputed by `tests/test_publication.py` |
| `evidence/model-study.json` | Fixed-plan changes under assumed shared-variance fractions | `scripts/model_study.py`; recomputed by publication tests |
| `evidence/extension.json` | Frontier value, increments and allocation regret over budget ceilings 0–6 | `scripts/extension.py` |
| `evidence/domain-check.json` | Exact cohort-reuse variance floor against production Gaussian posterior | `scripts/domain_check.py`; `formal/Domain.lean` |
| `evidence/acquisition.json` | Optional sensing schedules and expected terminal log loss plus fees | `scripts/acquisition.py`; `formal/PaidRead.lean` and `formal/ReportMarket.lean` |
| `evidence/report-market.json` | Report postprocessing, information discount and price comparisons | `scripts/report_market.py`; `formal/ReportMarket.lean` |
| `evidence/generative.json` | Delivery-disruption paired ledgers (`evidence/trials.jsonl`, `evidence/evaluator.jsonl`) and interpolation | `scripts/generative.py`; `models/v2.gnn.md` |
| `evidence/primary.json`, `evidence/second.json` | Original 64/128-world paired study ledgers | `studies/*/operators.py`; `formal/Paired.lean`, `formal/Validation.lean`, `formal/Integrated.lean` |
| `evidence/validation-primary.json`, `evidence/validation-second.json`, `evidence/validation-summary.json` | Independent 512-label validation ledgers and summaries | `studies/*/validation.py`; `scripts/validation.patch` documents renderer history |
| `evidence/public-summary.json`, `evidence/public-primary.json`, `evidence/public-second.json` | Prospective 512-label replication with shared labels and restoration | Registered protocol commit; `sh run.sh round verify --all` |
| `evidence/exploratory` sources (`exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json`) | Post hoc single-factor sensitivity grids and omission margins | `exploratory/sensitivity.py`; `exploratory/test_sensitivity.py` |
| `evidence/inference.json`, `evidence/diagnostics-primary.json`, `evidence/diagnostics-second.json` | Paired outcome inference summaries and exact finite-population checks | Native inference checks and `studies/*/validation.py` |

: Evidence files, contents and regeneration checks {#tbl:evidence-map}

## Commands

Run all commands from the repository root with Linux or macOS, Git and a POSIX shell. Use Python 3.14 or 3.15 and only trusted local study components. The checks under both supported interpreters are:

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
```

To replay the controls and both paired studies, regenerate evidence from a clean working copy and inspect any diff before committing:

```sh
sh run.sh quick
sh run.sh evidence
git diff --exit-code -- evidence data
sh run.sh full
sh run.sh model
sh run.sh validate --all
python3.15 examples/trace.py second
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 exploratory/test_sensitivity.py
```

For prospective replication and native posterior checks, keep the sample explicit:

```sh
sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh study primary --backend jax
sh run.sh inference second --sample validation --backend rxinfer
```

Build the manuscript only from a clean committed revision with the pinned renderer tree `30248e8722ff73227b3c090829a57e913ef517f6` by setting `TEMPLATE_ROOT` to a dedicated checkout, then run:

```sh
PYTHON=python3.15 sh run.sh check
python3.15 scripts/number_equations.py --check
PYTHON=python3.15 sh run.sh paper
```

The build regenerates figures and checks that generated source matches the committed copy, then writes `output/pdf/gnn-domain-replication-design_combined.pdf`, `output/offline.html` and `output/reports/offline-edition.json`; the repository copies are `paper/gnn-domain-replication-design.pdf`, `paper/gnn-domain-replication-design.html` and `paper/receipt.json`. The receipt records the committed source and output digests, figure count, formalism numbering and display-equation numbering.

## Evidence and proof scope

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results; its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks.

Following the comparison-of-experiments framework [@blackwell1953], the separate report-market control prices a degraded report for logarithmic prediction in nats. Policy rankings under other losses require their own evaluation. The companion guide gives the derivations and the separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

## Replaying the paired studies

The GNN graph binds parameters and routes observations. Python operators implement the dynamics. For potential future readings, the policy enforces timed access. A valid graph alone cannot establish that timing is correct. Run `sh run.sh full` to replay the controls and both studies. The identities in `formal/Paired.lean` and `formal/Validation.lean` have separate Lean checks; implementation fidelity and empirical validity require additional evidence. Mathematical obligations and their assumptions are indexed in `formal/obligations.json` and `formal/integrated-obligations.json`.

## Posterior replay

The paired inference record (`evidence/inference.json`) preserves arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX [@jaxteam] and RxInfer [@bagaev2023] runs, together with their software versions and numerical tolerances. JAX reproduces discrete choices exactly and continuous outputs within the declared tolerance; RxInfer fits the probability factors on the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design). The paper uses simulated observations. The original controls, independent validation, prospective replication and exploratory diagnostics have different draw records and must be analyzed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint, and the public repository retains a dated copy of the original reservation. The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/f21352b7209b25cf91e3cee13b689bf44a4ce964) fixes both protocols. Run `sh run.sh round verify --all` to regenerate the public paired ledgers. Select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy. RxInfer fits the decisive and conditional rates for each setting; a conditional rate with no decisive outcomes retains its prior.

## Sensitivity analysis and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/v2026.12.23) to reproduce the figures. The `exploratory` directory records the additional analysis. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review.
