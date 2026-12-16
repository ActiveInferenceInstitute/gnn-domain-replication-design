# Evidence and claim provenance

| Claim | Source or executable measurement | Scope |
|---|---|---|
| Expected value of sample information compares the expected utility from an experiment with the optimal immediate terminal decision. | Raiffa and Schlaifer (1961), §§5.8.2–5.8.3 and Fig. 5.17, [scan](https://gwern.net/doc/statistics/decision/1961-raiffa-appliedstatisticaldecisiontheory.pdf#page=174). The text develops the comparison in terms of differential utility. | The fixture’s deployment payoff and integer funding restriction are authored assumptions. |
| Value is weakly increasing with a fixed nested budget menu. | src/gnn_replication/design.py::affordable and scripts/extension.py::frontier. The proposition uses nested feasible sets. | The tie rule uses tolerance of 1e-12. Neither nested selected plans nor diminishing returns follow. |
| The largest observed reference value increment was at four units, and mean regret peaked at three. | scripts/extension.py::world_frontiers and build → evidence/extension.json, budgets. Seed 32 actions reside under budgets 3 and 4, worlds/32/plans/1. | Forty-eight prior-predictive histories under one Gaussian reference and action menu. |
| Earlier pilot forecast scores, deletion sensitivity and sharing sweep. | evidence/pilot.json, evidence/robustness.json, evidence/model-study.json and evidence/acquisition.json. | Fixture rankings and model-based sensitivity. |

Real cohort overlaps, costs, policy utilities, selection mechanisms, adaptive value and target population applicability remain unverified.

## Matched report-count variance

- A scalar normal model with unit prior, cohort and private noise variances leaves posterior variance $17/33$ after 16 same-cohort reports and $1/9$ after 16 distinct-cohort reports. The [evidence](../evidence/domain-check.json) records the exact fractions. The [calculation](../scripts/domain_check.py) independently checks them against the production Gaussian model and [the tests](../tests/test_domain_check.py) check the floor and single-report control.
- [The Lean module](../formal/Domain.lean) verifies the variance-floor and design-ordering inequalities conditional on the Gaussian sufficient-mean expression. It does not formalize the multivariate funding optimizer.
- The companion [finite-channel theorem](../formal/Domain.lean) shows that an exact deterministic copy of a published report adds zero mutual information. It represents literal duplication, while the Gaussian same-cohort experiment includes genuinely new private error.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

What is the deployment value of adapting purchases when historical cohort overlap is uncertain?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is adaptive minus fixed. Binary endpoints, finite overlap regimes and hypothetical cost and delay schedules provide a design control. This is a synthetic deployment utility.
