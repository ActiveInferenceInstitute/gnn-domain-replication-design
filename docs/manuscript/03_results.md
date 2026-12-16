# Results

No policy bought a provenance audit in either regime. The fixed covariance-aware and independence rules earned identical deployment utility in each matched world, although their probability scores differed. The available audit has a price and an observation model, but these runs cannot attribute a gain to its use.

## Contingent purchases under delivery disruption

The gap is the mean utility of the contingent policy minus that of the best fixed policy. Parentheses give the paired standard error.

| Regime | Worlds | Best fixed | Replanning | Contingent | Gap (SE) |
|:--|--:|--:|--:|--:|--:|
| Standard delivery | 64 | 0.43789 | 0.43086 | 0.39453 | −0.04336 (0.03649) |
| Disrupted delivery | 128 | 0.33848 | 0.33848 | 0.34141 | +0.00293 (0.03221) |

The scores are realized net deployment utilities. In the two-negative development history, the best fixed plan buys a direct target study. Its expected value is 0.10135. The contingent plan begins with reanalysis and attains 0.13027 under the specified likelihood. The continuation differs between its two reports. Across held-out worlds, the average terminal Brier score was 0.15042 for fixed allocation and 0.15760 for contingent allocation. Deployment utility and Brier loss credit different outcomes.

At fixed positive effect, half overlap leaves the reuse report’s positive marginal probability at 0.68. Its covariance with the historical report is 0.02. A known missing report has zero total-variation effect on the posterior in this model. These checks distinguish study informativeness from delivery.

## Which evidence reduces alpha's target variance?

The initial six-unit problem has 53 feasible subsets, including stopping. Using covariance-aware inference, the alpha forecast variance after the four historical estimates was 0.3675 squared effect units. Adding a reanalysis of the original cohort reduced it to 0.3581, an independent source sample reduced it to 0.2927, and an assessment in the target context reduced it to 0.1684. The gains are conditional on the specified observation precisions, cohort memberships, and prior. The target study reduces both population and transfer uncertainty, whereas the source study measures the source effect and can improve inference about shared nuisance offsets.

## Matched outcomes

All three policies spent six units in every pilot world. The first three rows report their marginal forecast and decision scores. The last two rows compare predetermined designs at three units with identical covariance-aware inference. Lower log loss and deployment regret are favorable. Coverage is the observed fraction of claims in their nominal 90% intervals.

| Design or policy | Spend | Log loss (nats per claim) | 90% coverage | Deployment regret (effect units per claim) |
|:--|--:|--:|--:|--:|
| Independent pooling | 6 | 0.801 | 0.833 | 0.092 |
| Covariance-aware fixed | 6 | 0.715 | 0.867 | 0.071 |
| Covariance-aware adaptive | 6 | 0.790 | 0.867 | 0.083 |
| Three reanalyses | 3 | 0.986 | 0.867 | 0.166 |
| One fresh alpha study | 3 | 0.912 | 0.833 | 0.127 |

The paired fixed-minus-independent log-loss difference was $-0.086$ nats per claim with a world-level standard error of 0.060. Adaptive-minus-fixed was $+0.075$ with a standard error of 0.058. The three-unit fresh-minus-reanalysis difference was $-0.074$ with a standard error of 0.069. The fresh sample directed the three-unit budget to one claim, while the reanalyses spread that budget across the claim set. The observed scores measure the consequences of these specific allocations for this sample of worlds.

Each row subtracts the right design’s log loss from the left’s. We report the range of mean differences after omitting one world at a time, in nats per claim. The last column gives the fewest deletions that erase the lead.

| Contrast | Left wins | Omit one world | Deletions |
|:--|--:|:--|--:|
| Fixed minus independent | 6 of 10 | $-0.113$ to $-0.041$ | 3 |
| Adaptive minus fixed | 3 of 10 | $0.033$ to $0.087$ | 2 |
| Fresh minus reanalysis | 5 of 10 | $-0.105$ to $-0.041$ | 3 |

The adaptive and fixed rules tied in five worlds. The fixed rule's mean advantage over adaptive reversed when we omitted seeds 0 and 4, giving adaptive-minus-fixed log loss of $-0.0108$ nats per claim among the other eight worlds. No single omission changed any contrast's sign. The fresh sample won only half the worlds, so its lower mean loss reflects the magnitude of its better forecasts in those worlds.

In the seed 17 replay, the adaptive policy reanalyzed beta, reanalyzed alpha, and assessed alpha in the target context before stopping. Its terminal alpha forecast mean was $-0.655$ and its interval was $[-1.318, 0.009]$. The independent scorer recovered the mean log loss of 0.665502219696 within the declared $10^{-12}$ numerical tolerance. Seed 17's selected studies, forecasts, and scores are recorded under `replay` in `evidence/pilot.json`. The pilot contrasts and fixed-spend alternatives are under `pilot` and `equal_spend`.

## Sensitivity to assumed cohort dependence

Ignoring shared cohort error changed 7 of 10 fixed plans. Retaining three quarters of the shared variance changed 2. The mean reference loss at zero sharing was 0.007838 effect units. The table uses the same ten published histories for each weight. The alpha variance depends on the observation design alone. Losses are expected effects summed across claims before aggregating across histories.

| Shared fraction | Alpha variance | Plans changed | Mean loss | Maximum loss |
|---:|---:|---:|---:|---:|
| 0 | 0.326339 | 7 | 0.007838 | 0.032304 |
| 0.25 | 0.338615 | 5 | 0.004097 | 0.026259 |
| 0.50 | 0.349414 | 3 | 0.000891 | 0.008366 |
| 0.75 | 0.358984 | 2 | 0.000580 | 0.005703 |
| 1 | 0.367518 | 0 | 0 | 0 |

In the largest loss at zero sharing, seed 4, the diagonal planner purchased reanalyses of alpha and gamma plus a target study of beta. The reference planner kept the gamma reanalysis, substituted a beta reanalysis and allocated the target study to alpha. Both spent six units. The following influence plot refers to the separate paired comparison of realized log loss.



## A budget frontier and the cost of an incorrect covariance

| Ceiling | Reference value | Gain from previous ceiling (SE) | Regret, zero sharing (SE) | Plans changed, zero sharing |
|--:|--:|--:|--:|--:|
| 0 | 0.00000 | — | 0.00000 (0.00000) | 0 |
| 1 | 0.02898 | 0.02898 (0.00309) | 0.00212 (0.00077) | 12 |
| 2 | 0.04307 | 0.01409 (0.00205) | 0.00163 (0.00053) | 18 |
| 3 | 0.06359 | 0.02052 (0.00263) | 0.00853 (0.00233) | 17 |
| 4 | 0.12221 | 0.05862 (0.00179) | 0.00622 (0.00211) | 11 |
| 5 | 0.13723 | 0.01502 (0.00230) | 0.00522 (0.00161) | 16 |
| 6 | 0.14398 | 0.00675 (0.00110) | 0.00677 (0.00186) | 19 |

Values sum expected deployment gains across claims in standardized effect units. They average over 48 matched histories. Regret peaked at ceiling three even though the most plans changed at ceiling six. At budget three, restoring half of the shared error reduced mean reference regret by 0.00603 effect units (paired SE 0.00218). The largest incremental value was at ceiling four, the first at which a target-context study is affordable.

::: {#ex:replication-budget-substitution .example title="A larger budget can replace earlier purchases"}
In seed 32, the full-sharing planner selected three reanalyses at ceiling three. At ceiling four it selected a single assessment of gamma in the target context. This is a comparison of two fixed commitments on the same history.
:::

The substitution in [@ex:replication-budget-substitution] is compatible with the larger frontier value in [@prop:budget-nesting]. The per-history actions, costs and valuations are retained in the extension evidence.

## Shared sampling error survives higher report counts

For unit shared and residual noise variance, the two designs agreed with a single report at variance $2/3$. At sixteen reports the numerical matrix calculation agreed with the exact scalar variances $17/33$ for one reused cohort and $1/9$ for distinct cohorts, in squared effect units. The reused-cohort floor is $1/2$. With shared noise variance two and residual variance one, the sixteen-report comparison was $33/49$ versus $3/19$. Both designs used the same per-report marginal variance within each comparison. The matrix and scalar calculations agreed over all tested counts and variance pairs.

## Optional sensing control

At the base fees the best fixed schedule scored 0.531387 nats and the conditional rule scored 0.531387 nats. The largest reduction on the fee grid was 0.000429 nats at a multiplier of 2. These scores concern prediction of the binary state under the specified channels. They cannot be converted to the domain outcome.

![Fewer necessary deletions indicate a ranking that depends more on particular paired fixture worlds.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="minimum omitted paired worlds. Fixed vs pooled 3, Fixed vs adaptive 2, Fresh vs reanal. 3."}

![Mean reference allocation regret from ignoring cohort dependence, by budget ceiling, across 48 matched histories.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="effect units summed across claims. 0 0, 1 0.0021242, 2 0.001631, 3 0.0085327, 4 0.0062173, 5 0.0052233, 6 0.0067718."}
