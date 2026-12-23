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

## Paired study claims added in the manuscript upgrade

| Claim | Source or executable measurement | Scope |
|---|---|---|
| Policies act on a public history and are scored against latent worlds by an evaluator; both arms share observation rules and feasible sets. | Definition `def:information-boundary`; matched by `studies/primary/operators.py`, `studies/second/operators.py` and `scripts/generative.py`. | A formal boundary for the reported comparisons, not a claim about deployed systems. |
| Paired setting contrasts are formed within shared labels, with the estimator and variance stated in the Methods. | Definition `def:paired-gain`; `vendor/gnn_research/validation.py`; `evidence/validation-summary.json`. | Monte Carlo uncertainty over simulated labels only. |
| A feasible final audit improves optimal expected utility for a fixed source if and only if each fixed action's total regret across reports exceeds the audit fee, holding later options fixed. | Proposition `prop:audit-purchase-condition`; `formal/Integrated.lean` (`primary_audit`, `primary_fixed_action`). | Conditional on the finite likelihood, two deployment actions and fixed later purchase options. |
| Under the single-track disclosure likelihood, a missing site is more likely under a negative effect when positive results are more common and negative results are less likely to be disclosed; equal rates erase the evidence. | Proposition `prop:missing-evidence-sign`; `formal/Integrated.lean` (`second_omission`, `second_evidence`, `second_ignorable`); exact population values in `evidence/diagnostics-second.json` (`stress_distinct=0.45987490265`, `stress_gain=0.40543145184`). | Conditional on fixed disclosure rates, one track and conditionally independent sites. |
| Stress delay can remove the value of the audit option; equal disclosure removes the benefit of the registry likelihood. | Validation `0.01664` mechanism gain and `0` stress in `evidence/validation-summary.json`; prospective `0` stress in `evidence/public-summary.json`; `formal/Paired.lean` (`audit_deadline_excludes_replication`) and `formal/Integrated.lean` (`second_ignorable`). | Specific finite deadlines, prices, prevalence and disclosure rates; ties are not equivalence in general. |
| Registry policy advantage depends on assumed disclosure rates and can reverse when negative reports become visible. | Example `ex:registry-sensitivity-reversal`; `evidence/public-summary.json` Study II stress `0.450390625` (SE `0.027911844597059324`), restored `-0.0212890625` (SE `0.010660401556055129`), restoration `-0.4716796875` (SE `0.02775904523780466`); `exploratory/second.json` grid. | 512 shared labels; exploratory grid is post hoc and reuses the registered labels. |
| The paired evidence aligns across original, independent-validation and prospective layers while remaining separate ledgers. | `evidence/primary.json`, `evidence/second.json`, `evidence/validation-summary.json`, `evidence/public-summary.json`; manuscript figure `fig:evidence`. | No layer is a field replication; labels and generators differ across layers. |
| A balanced two-point cohort shock preserves the single-report marginal and makes the historical–reuse covariance proportional to overlap; with identical branch options and charges, choosing the better continuation on each branch weakly dominates precommitting to either. | Proposition `prop:replication-v2-contingent`; `formal/Domain.lean` (`symmetric_shock_marginal_and_covariance`, `contingent_choice_dominates_fixed`). | Conditional identities and expected-utility inequality; realized sample averages can differ from the expected ordering. |

## Related-work provenance check

The five added bibliography entries were verified through public DOI metadata (OpenAlex/Crossref records and publisher landing pages) before inclusion: Chaloner and Verdinelli (1995, `10.1214/ss/1177009939`), Rosenthal (1979, `10.1037/0033-2909.86.3.638`), Franco et al. (2014, `10.1126/science.1255484`), Nosek et al. (2018, `10.1073/pnas.1708274114`) and Sterne et al. (2011, `10.1136/bmj.d4002`). They support the related-work synthesis only and do not supply numerical claims.
