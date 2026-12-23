# Results

The preregistered primary estimate is the stress-setting mean paired gain, proposed policy minus comparator, with positive values favoring the proposal. In the 512-label prospective replication, Study I's overlap audit did not change net deployment utility under stress: mean gain 0 (paired SE 0; 0 wins, 512 ties, 0 losses), because the three-tick audit delay exhausted the three-tick deadline. Study II's registry likelihood gained 0.4504 utility units per multisite replication under stress (paired SE 0.02791; 219 wins, 268 ties, 25 losses) when negative reports were scarce. Independent 512-label validation reproduced the sign pattern: Study I gained 0.01664 per funding decision in the mechanism setting (paired SE 0.01063; 74 wins, 420 ties, 18 losses) and tied in all 512 stress pairs; Study II gained 0.349 per multisite replication under stress (paired SE 0.02795; 182 wins, 294 ties, 36 losses) and tied in all 512 mechanism pairs. The original Gaussian controls gave smaller conditional effects: covariance-aware fixed pooling reduced log loss by 0.086 nats per claim relative to independent pooling (world SE 0.060), and sixteen reports from one reused cohort left posterior variance 17/33 against 1/9 for distinct cohorts. Figure [-@fig:evidence] aligns the paired estimates across evidence layers, and Table [-@tbl:prospective] gives the prospective primary and secondary estimates.

## Primary prospective replication

The prospective replication registered both protocols before drawing 512 fresh labels per study. Labels are shared across the mechanism, stress and restored settings within a study. A positive gain favors the proposed policy in the study's own units; parentheses give paired standard errors. The primary estimate is the stress mean; mechanism, the stress-minus-mechanism shift and recovery are secondary outcomes. Restoring one factor to its mechanism value reuses the same label. If $g_i(s)$ is the signed gain on label $i$ in setting $s$ and $r$ restores a single factor of stress setting $s$, the paired restoration contrast and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The contrast in [@eq:pairedrestore] measures how the policy comparison changes under the intervention; a positive value can arise even when both policies deteriorate. Table [-@tbl:prospective] reports wins, losses, exact ties and the subset of ties on which the full reference outputs differ, including reported probabilities.

| Study | Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:--|:--|--:|--:|--:|--:|--:|
| I · audit | Mechanism | −0.005254 (0.01396) | 69 | 411 | 32 | 175 |
| I · audit | Stress | 0 (0) | 0 | 512 | 0 | 0 |
| I · audit | Restored | 0 (0) | 0 | 512 | 0 | 0 |
| II · registry | Mechanism | 0 (0) | 0 | 512 | 0 | 369 |
| II · registry | Stress | 0.4504 (0.02791) | 219 | 268 | 25 | 268 |
| II · registry | Restored | −0.02129 (0.01066) | 9 | 478 | 25 | 452 |

: Prospective replication on 512 shared labels per study: paired gain, paired standard error, wins, ties, losses and ties with differing complete outputs {#tbl:prospective}

In Study I, the stress-minus-mechanism shift was 0.005254 (paired SE 0.01396) and restoration-minus-stress was 0 (0). Shortening the audit delay alone while retaining the stressed fee and overlap prevalence left every one of the 512 scores tied, so this single-factor diagnostic cannot attribute the stress tie to the delivery deadline alone [@eq:pairedrestore]. The stress recovery difference, proposed minus baseline, was 0 (0). In Study II, the stress-minus-mechanism shift was 0.4504 (paired SE 0.02791), restoration-minus-stress was −0.4717 (paired SE 0.02776), and the stress recovery difference was −0.2835 (paired SE 0.01705). The reversal of the registry mean when negative reports become more visible is summarised in [@ex:registry-sensitivity-reversal].

::: {#ex:registry-sensitivity-reversal .example title="Sensitivity of the registry advantage to visible negative reports"}
In the 512-label prospective replication, the stress setting sets negative-report disclosure to 0.13 while the registry policy assumes 0.30; the registry likelihood gains 0.4504 utility units per multisite replication (paired SE 0.02791; 219 wins, 268 ties, 25 losses). Restoring negative-report disclosure to 0.90 while the policy retains its 0.30 assumption reverses the mean to −0.02129 (paired SE 0.01066; 9 wins, 478 ties, 25 losses); the paired restoration-minus-stress change is −0.4717 (paired SE 0.02776). The exploratory grid in Figure [-@fig:sensitivity] shows the same decline across true disclosure rates from 0.13 to 0.90.
:::

## Independent validation

A second implementation drew 512 fresh labels per study from the pre-existing independent generator and scored both policies on the same admissible observations. Table [-@tbl:validation] reports paired gains, standard errors, win counts and complete-output differences. The exact finite-population calculations reported below use the same model definitions but integrate over the enumerated population rather than sampling labels.

| Study | Setting | Gain (SE) | Wins | Ties | Losses | Changed outputs |
|:--|:--|--:|--:|--:|--:|--:|
| I · audit | Mechanism | 0.01664 (0.01063) | 74 | 420 | 18 | 245 |
| I · audit | Stress | 0 (0) | 0 | 512 | 0 | 0 |
| II · registry | Mechanism | 0 (0) | 0 | 512 | 0 | 0 |
| II · registry | Stress | 0.349 (0.02795) | 182 | 294 | 36 | 511 |

: Independent validation on 512 fresh labels per study: paired gain, paired standard error, wins, ties, losses and worlds with differing complete outputs {#tbl:validation}

For Study I, exact integration over the 64 latent combinations gives mean development utility 0.01088 for fixed procurement and 0.01848 with the audit option; in the mechanism setting those utilities are 0.01060 and 0.01766, and in stress each is 0.01060 because the delayed audit leaves no time for another source. At the development overlap rate and a fee of 0.005, increasing the delay from one to two ticks lowers the expected gain from 0.00760 to 0.00230. Stress changed the mean validation gain by −0.01664 (paired SE 0.01063); complete policy outputs differed in 245 mechanism worlds and 0 stress worlds. The recovery contrast, proposed minus comparator, was 0.001244 in the mechanism setting and 0 under stress. Changing the symmetric beta prior shape from 0.5 to 1 changed the posterior predictive probability of a stress win from 0.0004873 to 0.0009728; both positive values arise from smoothing when no stress win or loss is observed.

For Study II, the analytic check groups the seven sites in each track by counts of positive, negative and missing reports. Each track has 36 possible count triples, giving 1,296 combinations per effect sign, and weighting decisions by their multinomial probabilities integrates over the registered population. Under outcome-independent disclosure the missing report contributes the same factor under either sign and cancels in the odds, so both rules select the same action throughout the mechanism setting. Under stress the rules disagree with probability 0.460 and the registry likelihood gains 0.405 utility units on average; the corresponding development analytic gain is 0.28665. A separate finite-population calculation varies actual and assumed negative disclosure probabilities between 0.13 and 0.30 at fixed heterogeneity. These population values agree with the direction of the sampled contrasts in Table [-@tbl:validation]. Stress changed the mean validation gain by 0.349 (paired SE 0.02795); both policies returned identical outputs under the mechanism, and in stress the posterior or decision differed in 511 worlds, including 218 changes in deployment. The recovery contrast was −1.437e−18 under the mechanism and −0.2293 under stress. Changing the symmetric beta prior shape from 0.5 to 1 changed the predicted probability of a stress win from 0.3549 to 0.3544.

![Alignment of paired policy gains across the original, independent-validation and prospective evidence layers for both studies. Points are mean paired gains with ±1.96 paired SE whiskers; panels use separate scales in each study's own utility unit and positive values favor the proposed policy. Study I prospective mechanism −0.005254 (SE 0.01396) and stress 0 (SE 0, 512 ties); Study II prospective stress 0.4504 (SE 0.02791) and restored −0.02129 (SE 0.01066). Each layer uses separate labels; they are not pooled replications of one population.](figures/evidence-layers.png){#fig:evidence width=94% fig-alt="Two stacked forest plots aligning original, validation and prospective paired gains with ±1.96 SE whiskers. Study I: original mechanism +0.01789 (SE 0.02156), original stress 0, validation mechanism +0.01664 (SE 0.01063), validation stress 0, prospective mechanism −0.005254 (SE 0.01396), prospective stress 0 with 512 ties, prospective restored 0. Study II: original stress 0.4859 (SE 0.05812), validation stress 0.349 (SE 0.02795), prospective stress 0.4504 (SE 0.02791), prospective restored −0.02129 (SE 0.01066)."}

## Original paired estimates and stress shifts

The original paired study ledgers compare the comparator and proposed rule over development, mechanism and stress settings with 64, 128 and 128 worlds respectively. Tables [-@tbl:paired-audit] and [-@tbl:paired-registry] report realized means, paired differences, paired standard errors and identical-score ties; the difference subtracts the comparator from the proposed rule. All realized scores in Study I coincide under stress: the proposed rule improves the score in 0 stress worlds and worsens it in 0, stored decision records differ in 0 worlds, and the stress Brier means are 0.2109 for both comparator and proposal. In Study II under stress the mean favors the proposed rule, which improves the score in 60 worlds and worsens it in 8; stored decision records differ in 128 worlds, and the stress Brier means are 0.4081 for the comparator and 0.07853 for the proposal.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.01844 | −0.006641 | −0.02508 | 0.0324 | 33 |
| Mechanism | 128 | −0.01719 | 0.0007031 | 0.01789 | 0.02156 | 109 |
| Stress | 128 | −0.01719 | −0.01719 | 0 | 0 | 128 |

: Study I original paired estimates for fixed source versus priced audit in net deployment utility per funding decision {#tbl:paired-audit}

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.1594 | 0.3578 | 0.1984 | 0.06844 | 46 |
| Mechanism | 128 | 0.2871 | 0.2871 | 0 | 0 | 128 |
| Stress | 128 | −0.2234 | 0.2625 | 0.4859 | 0.05812 | 60 |

: Study II original paired estimates for available-site-only versus registry likelihood in net deployment utility per multisite replication {#tbl:paired-registry}

We also estimate the posterior probability that a decisive pair ends in a win and the chance of a win conditional on a difference, using independent symmetric beta priors with half-unit shapes for both probabilities. When every pair ties, the conditional win probability stays at its prior. For the magnitude comparison, orient each score difference $g_i$ so positive favors the proposal, keep the same seed label $i$ across mechanism and stress, and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of the changes in [@eq:md0883ca386be] in each study's own score units; SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels, describing sensitivity to their relative weights and not outcomes absent from the simulations. Table [-@tbl:shift] reports these summaries and the posterior predictive win probability in a fresh simulation under each setting.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Audit | 0.1172 | 0.001938 | −0.01789 | 0.02139 |
| Registry | 0.001938 | 0.4656 | 0.4859 | 0.05766 |

: Posterior predictive win probabilities and matched-label stress shifts for the original 128-world pairs {#tbl:shift}

In the stress setting the overlap audit and its comparator tie throughout, while the registry can still change a deployment decision when some sites withhold results. The registry study ties throughout the mechanism setting and separates under stress. An external check would need a sampling frame that retains silent sites and a record of when each report became accessible.

## Exploratory single-factor sensitivity

The following diagnostics were chosen after examining the registered outcomes. All calculations reuse the 512 public labels and supply no independent replication. Each grid changes one factor across two contexts of a second assumption while all other parameters remain at their stressed values. Write $g_i(a,b)$ for the oriented gain on label $i$, with the registered parameter moving from stressed value $a_0$ to restored value $a_1$ and a second parameter moving from $b_0$ to $b_1$. The within-label interaction is

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain and is averaged over the 512 labels with a paired standard error. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

For Study I, the question is whether faster audit delivery matters across the original fee of 0.07 and an alternative fee of 0. Table [-@tbl:audit-grid] varies `audit_delay` across those two fees. Only the free, one-tick audit separates the policies: gain 0.0021094 (SE 0.0070203) with 48 decisive labels and 270 labels whose complete outputs differ. Exact enumeration over the 64 potential paths gives an expected gain of 0.003114 utility units in that cell and zero in the other five; the simulation estimate is small beside its sampling error. At the original fee, moving between endpoints changed 0 released observations, 0 policy output pairs, 0 score pairs and 0 gains; the strict winning policy switched for 0 labels. The original endpoint change was 0 (0), the alternative endpoint change was 0.0021094 (SE 0.0070203), and their paired interaction from [@eq:twofactors] was 0.0021094 (SE 0.0070203).

| Audit delay | Assumed fee 0.07: gain (SE) | Assumed fee 0.0: gain (SE) |
|:---|---:|---:|
| 3 | 0 (0) | 0 (0) |
| 2 | 0 (0) | 0 (0) |
| 1 | 0 (0) | 0.0021094 (0.0070203) |

: Study I exploratory sensitivity of the audit contrast to delivery delay across two assumed audit fees on 512 shared labels {#tbl:audit-grid}

For Study II, the question is whether a policy assuming nearly complete disclosure survives selective reporting. Table [-@tbl:registry-grid] varies true `publish_negative` across the original policy assumption of 0.30 and an alternative assumption of 0.90. At the original assumed negative-disclosure rate of 0.30, the registry rule falls from a substantial advantage to a small disadvantage as negative reports become more likely to be disclosed; a rule that assumes 0.90 negative-report disclosure has a much flatter profile. The original endpoint change was −0.47168 (SE 0.027759), the alternative endpoint change was −0.10781 (SE 0.015672), and their paired interaction from [@eq:twofactors] was 0.36387 (SE 0.026153). At the original setting of the second parameter, moving between endpoints changed released observations for 504 labels, policy output pairs for 504, score pairs for 264 and gains for 254; the strict winning policy switched for 0 labels. A policy output can include a probability even when the terminal action stays the same.

| Publish negative | Assumed 0.30: gain (SE) | Assumed 0.90: gain (SE) |
|---:|---:|---:|
| 0.13 | 0.45039 (0.027912) | 0.11064 (0.015217) |
| 0.3225 | 0.25508 (0.025202) | 0.079199 (0.013132) |
| 0.515 | 0.090137 (0.020356) | 0.034277 (0.0090188) |
| 0.7075 | 0.0047852 (0.015432) | 0.0074219 (0.007006) |
| 0.9 | −0.021289 (0.01066) | 0.002832 (0.0035854) |

: Study II exploratory sensitivity of the registry contrast to true negative-report disclosure across two policy assumptions on 512 shared labels {#tbl:registry-grid}

Panels in Figure [-@fig:sensitivity] show both exploratory grids in their own units. Points are mean paired gains and bars represent ±1.96 paired standard errors within a cell; lines join evaluated settings to guide the eye and do not specify an interpolation law.

![Exploratory single-factor sensitivity on 512 shared labels per cell; points are mean paired gains with ±1.96 paired SE whiskers and lines guide the eye. Left: Study I gain in net deployment utility per funding decision across audit delay for two assumed audit fees; only the free one-tick cell is nonzero (0.002109, SE 0.00702; paired interaction 0.002109, SE 0.00702). Right: Study II gain in net deployment utility per multisite replication across true negative-report disclosure for policy assumptions 0.30 and 0.90; the 0.30 curve falls from 0.4504 (SE 0.02791) to −0.02129 (SE 0.01066) while the 0.90 curve spans 0.1106 to 0.002832; paired interaction 0.3639 (SE 0.02615).](figures/sensitivity-forest.png){#fig:sensitivity width=94% fig-alt="Two-panel exploratory sensitivity forest with ±1.96 SE whiskers on 512 shared labels per cell. Study I audit grid: delay 3 at fee 0.07: gain 0 (SE 0), delay 2 at fee 0.07: gain 0 (SE 0), delay 1 at fee 0.07: gain 0 (SE 0), delay 3 at fee 0.0: gain 0 (SE 0), delay 2 at fee 0.0: gain 0 (SE 0), delay 1 at fee 0.0: gain 0.002109 (SE 0.00702). Study II registry grid: publish 0.13 assumed 0.3: 0.4504 (SE 0.02791); publish 0.3225 assumed 0.3: 0.2551 (SE 0.0252); publish 0.515 assumed 0.3: 0.09014 (SE 0.02036); publish 0.7075 assumed 0.3: 0.004785 (SE 0.01543); publish 0.9 assumed 0.3: −0.02129 (SE 0.01066); publish 0.13 assumed 0.9: 0.1106 (SE 0.01522); publish 0.3225 assumed 0.9: 0.0792 (SE 0.01313); publish 0.515 assumed 0.9: 0.03428 (SE 0.009019); publish 0.7075 assumed 0.9: 0.007422 (SE 0.007006); publish 0.9 assumed 0.9: 0.002832 (SE 0.003585)."}

## Recovery weights and omission sensitivity

Let $g$ denote mean gain and $r$ the proposed policy's mean recovery loss minus the baseline's. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score; the weight measures an additional preference and needs a separate justification before practical use.

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing. We report the smallest prefix that can erase the lead while retaining at least one label; a zero denotes an initial tie, and if every pair favors one policy no such prefix exists. Table [-@tbl:omissions] gives the counts.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 3 | 0 |
| Stress | 0 | 201 |
| Restored | 0 | 13 |

: Smallest targeted omissions that erase a lead on 512 paired labels {#tbl:omissions}

In Study I's mechanism setting, three targeted omissions suffice to erase the baseline's net utility lead. In Study I's stress and restored settings, both policies tie on the score and recovery means. In the second study, the proposal's stress advantage requires 201 omissions to erase, while the restored baseline advantage requires 13; the mechanism score ties and its recovery difference of about −1.43e−18 is numerically negligible. The formal margin checks recorded in `exploratory/margins.json` verify the conditional deletion thresholds and recorded comparisons; they do not establish field validity or the appropriateness of any recovery weight.

## Original Gaussian controls: alpha variance and matched outcomes

The initial six-unit problem has 53 feasible subsets, including stopping. Using covariance-aware inference, the alpha forecast variance after the four historical estimates was 0.3675 squared effect units. Adding a reanalysis of the original cohort reduced it to 0.3581, an independent source sample reduced it to 0.2927, and an assessment in the target context reduced it to 0.1684, as shown in Figure [-@fig:panel1]. The gains are conditional on the specified observation precisions, cohort memberships and prior. The target study reduces both population and transfer uncertainty, whereas the source study measures the source effect and can improve inference about shared nuisance offsets.

All three pilot policies spent six units in every pilot world. Table [-@tbl:pilot] reports their marginal forecast and decision scores and compares the predetermined three-unit designs that use identical covariance-aware inference. Lower log loss and deployment regret are favorable. Coverage is the observed fraction of claims in their nominal 90% intervals.

| Design or policy | Spend | Log loss (nats per claim) | 90% coverage | Deployment regret (effect units per claim) |
|:--|--:|--:|--:|--:|
| Independent pooling | 6 | 0.801 | 0.833 | 0.092 |
| Covariance-aware fixed | 6 | 0.715 | 0.867 | 0.071 |
| Covariance-aware adaptive | 6 | 0.790 | 0.867 | 0.083 |
| Three reanalyses | 3 | 0.986 | 0.867 | 0.166 |
| One fresh alpha study | 3 | 0.912 | 0.833 | 0.127 |

: Original pilot forecast and decision scores on ten matched worlds with three claims each {#tbl:pilot}

The paired fixed-minus-independent log-loss difference was −0.086 nats per claim with a world-level standard error of 0.060 (Figure [-@fig:panel2]). Adaptive-minus-fixed was +0.075 with a standard error of 0.058, and the three-unit fresh-minus-reanalysis difference was −0.074 with a standard error of 0.069. The fresh sample directed the three-unit budget to one claim, while the reanalyses spread that budget across the claim set. Predictive log loss, 90% interval coverage and deployment regret tell different aspects of the same allocation; Figure [-@fig:panel3] shows marginal coverage and Figure [-@fig:panel4] compares the equal-spend designs. The observed scores measure the consequences of these specific allocations for this sample of worlds.

## Sensitivity to particular worlds

For each contrast in Table [-@tbl:influence], each row subtracts the right design's log loss from the left design's value in the same world. We report the range of mean differences after omitting one world at a time in nats per claim; the last column gives the fewest deletions that erase the lead. Figure [-@fig:panel5] displays the deletion counts and leave-one-out ranges.

| Contrast | Left wins | Omit one world | Deletions |
|:--|--:|:--|--:|
| Fixed minus independent | 6 of 10 | −0.113 to −0.041 | 3 |
| Adaptive minus fixed | 3 of 10 | 0.033 to 0.087 | 2 |
| Fresh minus reanalysis | 5 of 10 | −0.105 to −0.041 | 3 |

: Influence of individual pilot worlds on the equal-spend log-loss rankings in ten paired worlds {#tbl:influence}

The adaptive and fixed rules tied in five worlds. The fixed rule's mean advantage over adaptive reversed when seeds 0 and 4 were omitted, giving adaptive-minus-fixed log loss of −0.0108 nats per claim among the other eight worlds. No single omission changed any contrast's sign. The fresh sample won only half the worlds, so its lower mean loss reflects the magnitude of its better forecasts in those worlds.

![Fewer necessary deletions indicate a ranking that depends more on particular paired fixture worlds. Minimum omissions across 10 paired worlds: fixed versus pooled 3, fixed versus adaptive 2, fresh versus reanalysis 3.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Horizontal dot plot of minimum paired-world omissions needed to erase each log-loss lead over 10 matched worlds: fixed minus independent 3 (leave-one-out range −0.1126 to −0.04107 nats per claim), adaptive minus fixed 2 (range 0.03277 to 0.08738), fresh minus reanalysis 3 (range −0.1048 to −0.04053)."}

In the seed 17 replay, the adaptive policy reanalyzed beta, reanalyzed alpha, and assessed alpha in the target context before stopping. Its terminal alpha forecast mean was −0.655 and its interval was [−1.318, 0.009]. The independent scorer recovered the mean log loss of 0.665502219696 within the declared $10^{-12}$ numerical tolerance. Seed 17's selected studies, forecasts and scores are recorded under `replay` in `evidence/pilot.json`; the pilot contrasts and fixed-spend alternatives are under `pilot` and `equal_spend`.

## Sensitivity to assumed cohort dependence

Ignoring shared cohort error changed 7 of 10 fixed plans; retaining three quarters of the shared variance changed 2 (Table [-@tbl:sharing]). The mean reference loss at zero sharing was 0.007838 effect units. The table uses the same ten published histories for each weight, and alpha variance depends on the observation design alone. Losses are expected effects summed across claims before aggregating across histories.

| Shared fraction | Alpha variance | Plans changed | Mean loss | Maximum loss |
|---:|---:|---:|---:|---:|
| 0 | 0.326339 | 7 | 0.007838 | 0.032304 |
| 0.25 | 0.338615 | 5 | 0.004097 | 0.026259 |
| 0.50 | 0.349414 | 3 | 0.000891 | 0.008366 |
| 0.75 | 0.358984 | 2 | 0.000580 | 0.005703 |
| 1 | 0.367518 | 0 | 0 | 0 |

: Allocation loss when the planner assumes partial cohort sharing instead of the full reference covariance {#tbl:sharing}

In the largest loss at zero sharing, seed 4, the diagonal planner purchased reanalyses of alpha and gamma plus a target study of beta. The reference planner kept the gamma reanalysis, substituted a beta reanalysis and allocated the target study to alpha. Both spent six units. This sharing comparison is separate from the paired influence analysis of realized log loss in Figure [-@fig:panel5].

## A budget frontier and the cost of an incorrect covariance

Table [-@tbl:frontier] reports the reference frontier, the incremental value of each budget ceiling, allocation regret when the planner assumes zero sharing, and the number of histories whose plan changes at zero sharing. Values sum expected deployment gains across claims in standardized effect units and average over 48 matched histories. Figure [-@fig:panel6] plots the increments and regrets with standard errors.

| Ceiling | Reference value | Gain from previous ceiling (SE) | Regret, zero sharing (SE) | Plans changed, zero sharing |
|--:|--:|--:|--:|--:|
| 0 | 0.00000 | — | 0.00000 (0.00000) | 0 |
| 1 | 0.02898 | 0.02898 (0.00309) | 0.00212 (0.00077) | 12 |
| 2 | 0.04307 | 0.01409 (0.00205) | 0.00163 (0.00053) | 18 |
| 3 | 0.06359 | 0.02052 (0.00263) | 0.00853 (0.00233) | 17 |
| 4 | 0.12221 | 0.05862 (0.00179) | 0.00622 (0.00211) | 11 |
| 5 | 0.13723 | 0.01502 (0.00230) | 0.00522 (0.00161) | 16 |
| 6 | 0.14398 | 0.00675 (0.00110) | 0.00677 (0.00186) | 19 |

: Reference budget frontier and allocation regret from assuming zero cohort sharing across 48 matched histories {#tbl:frontier}

Regret peaked at ceiling three even though the most plans changed at ceiling six. At budget three, restoring half of the shared error reduced mean reference regret by 0.00603 effect units (paired SE 0.00218). The largest incremental value was at ceiling four, the first ceiling at which a target-context study is affordable. The weakly increasing frontier and nonnegative regret agree with [@prop:budget-nesting]; the non-monotone regret shows that nested feasible sets do not imply nested selected plans.

::: {#ex:replication-budget-substitution .example title="A larger budget can replace earlier purchases"}
In seed 32, the full-sharing planner selected three reanalyses at ceiling three. At ceiling four it selected a single assessment of gamma in the target context. This is a comparison of two fixed commitments on the same history.
:::

The substitution in [@ex:replication-budget-substitution] is compatible with the larger frontier value in [@prop:budget-nesting]. The per-history actions, costs and valuations are retained in the extension evidence.

![Mean reference allocation regret from ignoring cohort dependence, by budget ceiling, across 48 matched histories. Over 48 matched histories (seeds 32–79); error bars show ±1.96 SE. Zero-sharing regret peaks at ceiling 3 (0.008533, SE 0.002329); the largest reference increment is at ceiling 4 (0.05862, SE 0.00179).](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Two-panel budget chart over 48 matched histories: top bars show mean reference value increment by ceiling with ±1.96 SE error bars; bottom lines show allocation regret in effect units summed across claims. Zero sharing: ceiling 0: regret 0 (SE 0), ceiling 1: regret 0.002124 (SE 0.0007686), ceiling 2: regret 0.001631 (SE 0.0005331), ceiling 3: regret 0.008533 (SE 0.002329), ceiling 4: regret 0.006217 (SE 0.002105), ceiling 5: regret 0.005223 (SE 0.001611), ceiling 6: regret 0.006772 (SE 0.001856). Half sharing: ceiling 0: regret 0 (SE 0), ceiling 1: regret 0.001249 (SE 0.0006424), ceiling 2: regret 0.0004637 (SE 0.0002606), ceiling 3: regret 0.002502 (SE 0.001128), ceiling 4: regret 0.002829 (SE 0.001102), ceiling 5: regret 0.001456 (SE 0.0007643), ceiling 6: regret 0.001426 (SE 0.0008086)."}

## Shared sampling error survives higher report counts

For unit shared and residual noise variance, the two designs agreed with a single report at variance 2/3. At sixteen reports the numerical matrix calculation agreed with the exact scalar variances 17/33 for one reused cohort and 1/9 for distinct cohorts, in squared effect units. The reused-cohort floor is 1/2. With shared noise variance two and residual variance one, the sixteen-report comparison was 33/49 versus 3/19. Both designs used the same per-report marginal variance within each comparison. The matrix and scalar calculations agreed over all tested counts and variance pairs, confirming the variance floor in [@prop:replication-cohort-floor].

## Optional sensing control

At the base fees the best fixed schedule scored 0.531387 nats and the conditional rule scored 0.531387 nats. The largest reduction on the fee grid was 0.000429 nats at a multiplier of 2. These scores concern prediction of the binary state under the specified channels [@eq:m8f4953e2faf6]. They cannot be converted to the domain outcome, and the fee grid is exact rather than sampled.

## Contingent purchases under delivery disruption

No policy bought a provenance audit in either delivery regime. The fixed covariance-aware and independence rules earned identical deployment utility in each matched world, although their probability scores differed. The available audit has a price and an observation model, but these runs cannot attribute a gain to its use. Table [-@tbl:contingent] compares the fixed, replanning and contingent policies.

| Regime | Worlds | Best fixed | Replanning | Contingent | Gap (SE) |
|:--|--:|--:|--:|--:|--:|
| Standard delivery | 64 | 0.43789 | 0.43086 | 0.39453 | −0.04336 (0.03649) |
| Disrupted delivery | 128 | 0.33848 | 0.33848 | 0.34141 | +0.00293 (0.03221) |

: Contingent purchases under standard and disrupted delivery on paired worlds {#tbl:contingent}

The gap in Table [-@tbl:contingent] is the mean utility of the contingent policy minus that of the best fixed policy. The scores are realized net deployment utilities. In the two-negative development history, the best fixed plan buys a direct target study; its expected value is 0.10135. The contingent plan begins with reanalysis and attains 0.13027 under the specified likelihood. The continuation differs between its two reports, consistent with the branching inequality in [@prop:replication-v2-contingent]. Across held-out worlds, the average terminal Brier score was 0.15042 for fixed allocation and 0.15760 for contingent allocation. Deployment utility and Brier loss credit different outcomes. At a fixed positive effect, half overlap leaves the reuse report's positive marginal probability at 0.68 and its covariance with the historical report at 0.02; a known missing report has zero total-variation effect on the posterior in this model. These checks distinguish study informativeness from delivery.

## What the evidence supports—and what it does not

**What the evidence supports.** In the specified finite models, three conditional conclusions are well supported by the paired evidence and exact checks. First, giving a policy access to exact overlap information can improve funding utility when the audit is affordable, timely and can change the preferred source; the independent validation mechanism gain in Study I and the exact population utilities agree on this direction, while the delayed stress audit cannot act. Second, a registry likelihood that treats missing sites as observations can improve deployment utility when disclosure depends on the result and the assumed disclosure rates are calibrated; the independent validation and prospective stress gains in Study II agree, and equal disclosure rates erase the missingness factor exactly as proved in [@prop:missing-evidence-sign]. Third, in the Gaussian controls, accounting for shared cohort covariance improves expected scores over an independent baseline, cohort reuse retains a positive variance floor, and a larger budget ceiling weakly increases the reference frontier while its allocation regret need not be monotone. All formal statements in this paper are conditional identities or inequalities; executable checks confirm that the implementations match them on constructed and enumerated cases.

**What the evidence does not support.** The results do not estimate a real audit price, real overlap prevalence, real disclosure probabilities or a field-calibrated funding utility. No empirical populations or field interventions were observed. A tie in the stress audit setting does not show that audit information is worthless in general: under stress the audit cannot be followed by a source before the deadline, and the single-factor restoration that shortened delay alone also tied at the stressed fee and prevalence. The mechanism tie in Study II is a consequence of equal disclosure rates, not evidence that registries are uninformative. The small adaptive-versus-fixed pilot difference (0.075 nats per claim, world SE 0.058) is sensitive to particular worlds, and the prospective Study I mechanism and restoration contrasts are compatible with zero. Exploratory grids in Figure [-@fig:sensitivity] are post hoc, reuse the registered labels and receive no multiplicity correction, so they describe sensitivity inside the simulator rather than confirmatory effects. Finally, the finite worlds assume binary effects, conditionally independent sites, complete registries, fixed disclosure rates within a setting and simplified audit or covariance structures; departures outside the tested grids are unassessed.
