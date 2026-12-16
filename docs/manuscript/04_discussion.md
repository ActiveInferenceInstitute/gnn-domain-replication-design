# Interpretation of the original control

The finite tree makes the option to branch explicit. The two-negative history has a positive expected difference under the specified model. The two sampled comparisons show limited precision about average realized improvement and expose how the procurement objective can differ from predictive Brier loss. The comparison with replanning also separates optimizing a contingent policy at the first purchase from rebuilding a fixed schedule after the purchase.

Shared samples can preserve a large uncertainty component even when reports have matching marginal precision. The older Gaussian design held those precisions fixed and found that a changed portfolio sometimes sacrificed little utility. The new experiment extends that mechanism to partial overlap and audit decisions. Its uniformly distributed overlap regimes, binary effects and state-independent missingness are modeling assumptions. The example values do not establish a real audit price or the optimal distribution of empirical funds.

A validation study should freeze cohort provenance, overlap definitions, protocol dates and access costs before observing study outcomes. Holding out whole cohort families would test posterior calibration with and without an audit, while a pilot with randomized follow-up offers could estimate selection and delivery. Evaluating actual funding counterfactuals requires observed decision variation or an explicit identification strategy. Predictive and allocation outcomes should remain on their own declared scales.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## The value of an overlap audit under a funding deadline

Replications that reuse a historical cohort can repeat the same cohort disturbance. Reuse is cheaper than fresh recruitment, which creates a decision problem when the extent of overlap is unknown. The parent funding study models uncertain overlap and report delivery. This experiment isolates the price and time consequences of learning whether the next report would reuse the historical disturbance. Either arm can fund one report or stop after seeing the historical result.

The historical binary report depends on a latent signed effect $\theta$ and symmetric cohort shock $S$. A reuse report has probability $1/2+b\theta+\lambda OS$, where $O$ indicates cohort overlap. A fresh report uses a different effect sensitivity and an independent draw without the shock. The overlap audit perfectly classifies $O$ after a paid delay. The policy computes the exact expected terminal value of each source under the finite model, including the option to decline deployment. If $V(a,o)$ gives the expected net value of source $a$ with known overlap $o$, then the post-audit planning value is

$$
\mathbb E_{O\mid H}\left[\max_{a\in\mathcal A(d-t)} V(a,O)\right]-c,
$$ {#eq:m67b0d6d9d212}
where $H$ is the historical report, $d$ is the deadline, $t$ is the audit delay, and $c$ is the audit charge. The fixed-source arm integrates over overlap and selects a source before any audit is released. Both arms choose deployment after whatever report their schedule purchases.

Matched worlds vary overlap prevalence and price. A delay that consumes the deadline prevents an audit from informing replication. The conditional option should be valuable when the preferred source differs across overlap states and the audit remains affordable and timely. Realized net deployment utility and effect-sign Brier loss capture complementary aspects of the decision.

The binary overlap state and exact audit idealize participant linkage. Empirical validation could use pooled trials with audited participant identifiers and logged recruitment timelines. An out-of-sample replay would compare realized sourcing costs, posterior calibration, and decision regret against an audited full-information benchmark while propagating uncertainty from unresolved linkages.

### Paired estimates

The comparator is fixed source. The proposed rule is priced audit. The score measures net deployment utility per funding decision, with higher scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.01844 | -0.006641 | -0.02508 | 0.0324 | 33 |
| Mechanism | 128 | -0.01719 | 0.0007031 | 0.01789 | 0.02156 | 109 |
| Stress | 128 | -0.01719 | -0.01719 | 0 | 0 | 128 |

All realized scores coincide under stress. The proposed rule improves the score in 0 stress worlds and worsens it in 0. Stored decision records differ in 0 worlds. The recovery measure is defined as follows. Brier loss on the sign of the true deployment effect. Its stress means are 0.2109 for the comparator and 0.2109 for the proposal.

Binary evidence and an exact overlap audit simplify actual procurement and reporting.

## Selective disclosure in registered multisite replication

A multisite replication can produce an apparently persuasive record when positive sites report more often than negative sites. A complete registry exposes the set of missing reports, even when their outcomes remain unavailable. This experiment compares decision policies that condition on the pattern of disclosure or analyze only the reports that arrive. Both policies use the same site registry and binary outcomes, so the contrast depends on how missingness enters the likelihood.

The population effect takes one of two signs before any reports are generated. Sites are conditionally independent given this sign, and a public site track changes the magnitude of the response signal. For track $j$, let $\pi_j(\theta)$ be the chance of a positive local result and let $\rho_{j,+}$ and $\rho_{j,-}$ describe disclosure for positive and negative results. An unreported site has likelihood

$$
L_j(\mathrm{missing}\mid\theta)
=
\pi_j(\theta)(1-\rho_{j,+})+
(1-\pi_j(\theta))(1-\rho_{j,-}).
$$ {#eq:me9c23852dee0}
The registry policy applies this likelihood to missing records and uses the observed outcome and disclosure probabilities for reported records. The available-site policy uses only the outcome likelihood for each delivered report. Both compare the expected effect with the same deployment threshold. The evaluator measures deployment utility and calibration against the sampled population sign.

Matched settings include equal disclosure rates, under which missingness contributes a common factor to the exact likelihood. A stress setting lowers negative disclosure relative to the nominal registry model and makes one site track less informative. Modeling registry omissions should reduce upward bias when disclosure is calibrated. Calibration drift may weaken that gain because the true local outcomes at missing sites remain unavailable.

The simulator assumes a complete registry and a simple two-track structure. An empirical benchmark would assemble preregistered multisite protocols with dates, registered sites, report dispositions, and an independently obtained full set of outcomes. Disclosure models could be fitted on earlier projects and evaluated on later projects, including a prespecified outcome-stratified sensitivity analysis for sites that never supply independently recoverable results.

### Paired estimates

The comparator is available site only. The proposed rule is registry likelihood. The score measures net deployment utility per multisite replication, with higher scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.1594 | 0.3578 | 0.1984 | 0.06844 | 46 |
| Mechanism | 128 | 0.2871 | 0.2871 | 0 | 0 | 128 |
| Stress | 128 | -0.2234 | 0.2625 | 0.4859 | 0.05812 | 60 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 60 stress worlds and worsens it in 8. Stored decision records differ in 128 worlds. The recovery measure is defined as follows. Brier loss for the sign of the population effect. Its stress means are 0.4081 for the comparator and 0.07853 for the proposal.

All sites are registered and conditionally independent given the population effect.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use separate scales.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Audit | 0.1172 | 0.001938 | −0.01789 | 0.02139 |
| Registry | 0.001938 | 0.4656 | 0.4859 | 0.05766 |

In the stress setting, the overlap audit and its comparator tie throughout. A registry can still change a deployment decision when some sites withhold results. The registry study ties throughout the mechanism setting and separates under stress. An external check would need a sampling frame that retains silent sites and a record of when each report became accessible.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

Delay can remove every actionable audit branch. Registry information matters when the chance of disclosure depends on the result. In the following table, study I measures net funding utility and study II measures net deployment utility. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.01664 | 0.01063 | 74 | 420 | 18 |
| I · stress | 0 | 0 | 0 | 512 | 0 |
| II · mechanism | 0 | 0 | 0 | 512 | 0 |
| II · stress | 0.349 | 0.02795 | 182 | 294 | 36 |

## Study I. Priced and delayed overlap audits

Lin and Sullivan show how shared participants induce dependence among study estimates and develop a method for combining such estimates [@lin2009overlap]. The binary disturbance here represents one consequence of shared recruitment. A funder can pay to learn whether the next report shares this disturbance before committing to a replication source.

An independent generator samples the joint distribution over 64 combinations of effect sign, cohort shock, overlap, historical result and the two potential reports. Some assignments have zero mass. The evaluator reconstructs audit fees and source prices from the choices, checks whether reports meet the deadline and then charges for the chosen investigation even if deployment is declined.

Integrating the implemented decisions over the full distribution gives mean development utility 0.01088 for fixed procurement and 0.01848 with the audit option. In the mechanism setting these utilities are 0.01060 and 0.01766. In stress each is 0.01060 because the delayed audit leaves no time for another source. Price and delay interact. At the development overlap rate and a fee of 0.005, increasing the delay from one to two slots lowers the expected gain from 0.00760 to 0.00230.

To evaluate this mechanism in practice, obtain overlap classifications independently of the funding decision, record recruitment lead times and assess the cost and accuracy of the audit itself. Compare decisions across randomized offers of earlier audit access and reserve later cohorts for evaluation.

Stress changed the mean gain by -0.01664 (paired SE 0.01063). The complete policy outputs differed in 245 mechanism worlds and 0 stress worlds. The recovery endpoint was Brier loss on the sign of the true deployment effect. Its proposed-minus-comparator contrast was 0.001244 under the mechanism and 0 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.0004873 to 0.0009728. Both positive estimates come entirely from smoothing. No stress win or loss was observed.

## Study II. Registry-aware multisite replication

Andrews and Kasy use systematic replications or collections of studies to identify publication probabilities that depend on results [@andrews2017publication]. This simulation supplies nominal disclosure probabilities and a complete list of registered sites. Varying the supplied rates tests how errors in external calibration affect a deployment decision, leaving identification of those rates as a separate empirical task.

The simulator draws a joint outcome and disclosure cell separately for each registered site. For the analytic check, group the seven sites in each track by counts of positive reports, negative reports and missing reports. Each track has 36 possible count triples, producing 1,296 combinations per effect sign. Weighting the associated decisions by their multinomial probabilities gives expected utility and Brier loss over the registered population.

Under outcome-independent disclosure the missing report contributes the same factor under either sign. This factor cancels in the odds. Both rules select the same action throughout the mechanism setting. In stress they disagree with probability 0.460 and the registry likelihood gains 0.405 utility units on average. That result depends on the assumed reporting process. A separate calculation varies actual and assumed negative disclosure probabilities between 0.13 and 0.30 at fixed heterogeneity.

A registry study could draw a random audit sample of missing reports and obtain their outcomes before fitting track-specific reporting rates. Validate on a later registration cohort and quantify sensitivity to unsuccessful audits and omission of entire sites.

Stress changed the mean gain by 0.349 (paired SE 0.02795). Both policies returned identical outputs under the mechanism. In stress the posterior or the decision differed in 511 worlds, including 218 changes in deployment. The recovery endpoint was Brier loss for the sign of the population effect. Its proposed-minus-comparator contrast was -1.437e-18 under the mechanism and -0.2293 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.3549 to 0.3544.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Priced and delayed overlap audits

Can quicker audit delivery alter the allocation even with audit fees fixed? The diagnostic changes `audit_delay` from 3 to 1. We measure gain in net deployment utility per funding decision.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | −0.005254 (0.01396) | 69 | 411 | 32 | 175 |
| Stress | 0 (0) | 0 | 512 | 0 | 0 |
| Restored | 0 (0) | 0 | 512 | 0 | 0 |

Stress minus mechanism was 0.005254 (0.01396). Restoration minus stress was 0 (0). The recovery endpoint was brier loss on the sign of the true deployment effect. Its stress difference, proposed minus baseline, was 0 (0).

The stress sample gave no evidence that pricing the audit affected terminal utility. Shortening the delay alone left every score tied. With price and overlap still at their stressed values, this comparison cannot attribute the tie to the delivery deadline.

**Decision boundary.** For a fixed source and a feasible final audit with two deployment actions, buying the audit strictly improves optimal expected utility exactly when each fixed action’s total regret across reports exceeds the audit fee. This comparison holds later purchase options fixed.

## Registry-aware multisite replication

Does visibility of negative findings improve recovery when the decision rule still expects selective disclosure? The diagnostic changes `publish_negative` from 0.13 to 0.9. We measure gain in net deployment utility per multisite replication.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0 (0) | 0 | 512 | 0 | 369 |
| Stress | 0.4504 (0.02791) | 219 | 268 | 25 | 268 |
| Restored | −0.02129 (0.01066) | 9 | 478 | 25 | 452 |

Stress minus mechanism was 0.4504 (0.02791). Restoration minus stress was −0.4717 (0.02776). The recovery endpoint was brier loss for the sign of the population effect. Its stress difference, proposed minus baseline, was −0.2835 (0.01705).

The registry model benefited when negative results were hardest to see. Restoring their reporting rate while retaining the policy assumptions removed that advantage. A more complete registry can expose a misspecified selection model.

**Decision boundary.** Within one disclosure track, a missing result is more likely under a negative effect than a positive effect if positive findings are more common under the positive effect and more likely to be published. Equal reporting rates erase this evidence.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Overlap audit

Does faster audit delivery matter when the audit is free?

The proposal `priced_audit` competes with `fixed_source`. Gain is measured in net deployment utility per funding decision. The two gain columns vary `audit_price`.

| Audit delay | Original 0.07, gain (SE) | Alternate 0.0, gain (SE) |
| --- | --- | --- |
| 3 | 0 (0) | 0 (0) |
| 2 | 0 (0) | 0 (0) |
| 1 | 0 (0) | 0.0021094 (0.0070203) |

The original endpoint change was 0 (0). The alternative change was 0.0021094 (0.0070203). Their paired interaction was **0.0021094 (0.0070203)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 0 labels, the pair of policy outputs for 0 and the pair of scores for 0. The gain changed for 0 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

Shorter waits alone leave the paid audit unused. With no fee and a one-period wait, the policies emit different records on 270 labels. Enumerating the 64 potential paths gives an expected gain of 0.003114 utility units there and zero at the other five cells. The simulation estimate is small beside its sampling error.

## Missing site reports

Does a policy assuming nearly complete disclosure survive selective reporting?

The proposal `registry_likelihood` competes with `available_site_only`. Gain is measured in net deployment utility per multisite replication. The two gain columns vary `policy_publish_negative`.

| Publish negative | Original 0.3, gain (SE) | Alternate 0.9, gain (SE) |
| --- | --- | --- |
| 0.13 | 0.45039 (0.027912) | 0.11064 (0.015217) |
| 0.3225 | 0.25508 (0.025202) | 0.079199 (0.013132) |
| 0.515 | 0.090137 (0.020356) | 0.034277 (0.0090188) |
| 0.7075 | 0.0047852 (0.015432) | 0.0074219 (0.007006) |
| 0.9 | -0.021289 (0.01066) | 0.002832 (0.0035854) |

The original endpoint change was -0.47168 (0.027759). The alternative change was -0.10781 (0.015672). Their paired interaction was **0.36387 (0.026153)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 504 labels, the pair of policy outputs for 504 and the pair of scores for 264. The gain changed for 254 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

At the original assumed disclosure rate the registry rule goes from a substantial advantage to a small disadvantage as negative findings become observable. A rule expecting 90% disclosure has a much flatter profile. The registry likelihood is sensitive to its reporting assumptions even with the same realized site outcomes.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 3 | 0 |
| Stress | 0 | 201 |
| Restored | 0 | 13 |

In the first mechanism setting, three targeted omissions suffice to erase the baseline’s net utility lead. Both stressed policies and their restored versions tie on the two means. In the second study, the proposal’s stress advantage requires 201 omissions to erase, while the restored baseline advantage requires 13. The mechanism score ties and its recovery difference of about −1.43e−18 is numerically negligible.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Two kinds of uncertainty in a registry

An overlap audit matters only if its answer can change the funding choice enough to cover its fee. Disclosure creates a separate identification problem. Andrews and Kasy use systematic replications or distributions across studies to learn how publication depends on results [@andrews2017publication]. The simulated decision maker instead receives a reporting model. The reversal after negative reports become more visible shows the cost of keeping that model fixed when reporting changes. It supplies no estimate of the actual selection process.

A useful audit would start with a prospective roster of eligible sites, including sites that never submit a result. Record recruitment overlap, completion dates, disclosure dates and the decision deadline separately. An unfinished study and a completed but undisclosed study produce the same public silence. Obtaining completion status independently makes it possible to test a competing administrative-delay model without inferring the sign of a missing result from its absence.

Before opening later outcomes, freeze the audit price, the forecast for each site and the rule that turns a forecast into a funding choice. Compare overlap information delivered on time with the same information deliberately masked in a retrospective replay. Evaluate the reporting model on a later registration cohort using independently recovered outcomes. Reject the proposed value of silence if it disappears among completed studies after accounting for reporting delay. If missing outcomes cannot be recovered, report the range of decisions under both extreme sign assignments and identify choices that remain unresolved.
