# Methods

## Design at a glance

Table [-@tbl:design] summarises the questions, units, arms, information boundaries, outcomes and sample sizes of the linked studies and original controls. All worlds are synthetic and finite. Every policy acts only on its public history as defined in [@def:information-boundary], while the evaluator scores terminal choices against latent outcomes that no policy observes. Uncertainty is expressed as a paired standard error over matched worlds or labels unless a calculation is deterministic. Figure [-@fig:design] visualises the two study designs and the original controls.

| Component and question | Unit and primary outcome | Arms and policies | Information boundary | Pairing, uncertainty and sample |
|:--|:--|:--|:--|:--|
| Study I: priced and delayed overlap audit. When is an overlap audit worth buying before selecting a replication source? | Net deployment utility per funding decision; secondary recovery is Brier loss on the sign of the true deployment effect. | `fixed_source` versus `priced_audit`; the audit reports the exact overlap state after a price and delay. | Historical report; audit output only if purchased and released before the deadline; no latent effect, shock or overlap state. | Matched worlds with paired proposed-minus-comparator SE; development 64, mechanism 128, stress 128; independent validation 512 labels; prospective replication 512 labels. |
| Study II: registry-aware multisite replication. Does modelling the disclosure pattern of registered sites improve generalization decisions? | Net deployment utility per multisite replication; secondary recovery is Brier loss for the sign of the population effect. | `available_site_only` versus `registry_likelihood`; 14 registered sites, seven per track. | Public registry with track, reported outcome or missing status; reported outcomes and calibrated disclosure rates; no latent population sign or missing outcomes. | Matched worlds with paired proposed-minus-comparator SE; development 64, mechanism 128, stress 128; independent validation 512 labels; prospective replication 512 labels. |
| Original Gaussian funding control. When should a funder buy a new sample or assess the target context instead of reanalyzing a shared cohort? | Target effect per claim in standardized effect units; log loss in nats per claim, 90% coverage and deployment regret. | Independent pooling, covariance-aware fixed and covariance-aware adaptive policies; equal-spend three reanalyses versus one fresh alpha study. | Public estimates, study metadata and purchased results; latent effects, offsets and residuals withheld. | Ten matched worlds (seeds 0–9) with three claims each; paired world SE; 53 feasible subsets at budget six. |
| Partial-sharing and budget-frontier extension. How does ignoring cohort dependence change plans and value across budget ceilings? | Expected deployment gain summed across claims in standardized effect units. | Full-sharing reference planner versus zero- or half-sharing planner over the same menu. | Historical record; evaluator prices selected plans under full sharing. | 48 matched histories (seeds 32–79); ceilings 0–6; sharing fractions 0, 0.5 and 1; paired SE over histories. |
| Generative delivery-disruption study. What is the deployment value of adapting purchases when historical cohort overlap is uncertain? | Net deployment utility per world; secondary terminal Brier loss over two binary effects. | Independent, fixed, replanning and contingent policies; a noisy provenance audit is available. | Public history of delivered reports, observable missingness, charges and calendar; 48 latent worlds. | Development 64 worlds (seeds 1000–1063, standard delivery); held-out 128 worlds (seeds 50000–50127, disrupted delivery); paired world SE. |
| Scalar cohort-floor and sensing controls. What variance survives cohort reuse at matched precision, and what is a second measurement worth? | Posterior variance in squared effect units; expected terminal log loss plus fees in nats. | Same-cohort reuse versus distinct-cohort reports for one to sixteen reports; fixed versus conditional sensing schedule. | Exchangeable Gaussian sufficient mean; binary transfer state with fixed observation channels. | Exact deterministic checks over three variance pairs and five report counts; ten sensing schedules across fee multipliers 0–8; no sampling error. |

: Design at a glance for the two linked paired studies and the original Gaussian controls {#tbl:design}

![Schematic and parameter summary of the two linked paired studies and original controls. Study I (fixed_source versus priced_audit, net deployment utility per funding decision) uses audit delay 1 and fee 0.005 in development, deadline 3, and 64 development, 128 mechanism, 128 stress, plus 512 validation and 512 prospective labels. Study II (available_site_only versus registry_likelihood, net deployment utility per multisite replication) uses 14 registered sites with positive disclosure 0.9 and negative disclosure 0.3 in development, plus equal-rate mechanism and selective stress settings on the same sample sizes (64/128/128 development/mechanism/stress; 512 validation; 512 prospective). Original controls use 10 pilot worlds, 48 frontier histories and 64/128 generative worlds; all components are finite synthetic simulators.](figures/design-schematic.png){#fig:design width=94% fig-alt="Protocol schematic with two study columns and a bottom control strip. Study I: fixed source versus priced audit, deadline 3, audit development delay 1, audit fee 0.005, overlap prevalence 0.5, threshold 0.4; units net deployment utility per funding decision. Study II: available site only versus registry likelihood, 14 sites, positive disclosure 0.9, negative disclosure 0.3, threshold 0.15; units net deployment utility per multisite replication. Sample sizes 64 development, 128 mechanism, 128 stress, 512 validation, 512 prospective labels per study; bottom strip lists 10 pilot worlds, 48 frontier histories, variance-floor counts [1, 2, 4, 8, 16] and 10 sensing schedules."}

## Policy information boundary and paired estimand

The paired comparisons rely on a strict separation between what a policy may condition on and what the evaluator uses to score it. The definition below fixes that boundary for every experiment in the paper and prevents latent outcomes from leaking into a purchase or deployment rule.

::: {#def:information-boundary .definition title="Public history and policy information boundary"}
Let $\omega$ denote the latent world and $h_t$ the public history at decision step $t$, comprising the observations delivered so far, the actions purchased, the charges incurred and the remaining budget or calendar. A policy $\pi$ maps each admissible history $h_t$ to a feasible action or to stopping, $\pi(h_t)\in\mathcal A(h_t)$, without access to $\omega$ or to potential outcomes that were not purchased and delivered. The evaluator applies the terminal decisions to $\omega$ only after the episode. Both arms of a comparison face the same observation rule and feasible-action set at every $h_t$ and differ only in how they map $h_t$ to actions.
:::

The definition in [@def:information-boundary] applies to the Gaussian controls, the delivery-disruption study and both paired studies. In particular, the evaluator may hold unchosen potential outcomes and latent effects fixed while a policy sees only the reports and registry entries that would be available before its decision.

::: {#def:paired-gain .definition title="Paired-world gain estimand"}
For matched labels $i=1,\dots,n$ and settings $c\in\{M,S\}$ (mechanism and stress), let $g_{ic}$ be the oriented score difference for world $i$ in setting $c$, positive when the proposed policy is preferred. The paired setting contrast is $\Delta=\mathbb E[g_{iS}-g_{iM}]$ under the shared label law. Its sample estimator and Monte Carlo variance are given in [@eq:m5e24285ad9e2]. Because the same label $i$ generates both settings, differences must be formed within each label before averaging; subtracting marginal standard errors is not a valid variance for $\Delta$.
:::

The definition in [@def:paired-gain] also covers a single-factor restoration, where one stressed factor returns to its mechanism value on the same label. The restoration contrast measures conditional sensitivity at the other stressed values, not equivalence of models.

## Study I: Priced and delayed overlap audit

The first linked study asks whether learning the cohort overlap state before choosing a replication source is worth an audit fee and wait. Each world draws a signed deployment effect $\theta\in\{-1,+1\}$, an independent symmetric cohort shock $S\in\{-1,+1\}$ and a binary overlap state $O$ with prevalence $0.50$ in development, $0.66$ in the mechanism setting and $0.85$ in stress. The historical binary report is positive with probability $0.5+0.18\theta+0.32S$. A reuse report follows $0.5+0.12\theta+0.32SO$, so it shares the cohort shock only when overlap is present; a fresh report follows $0.5+0.20\theta$ and has no cohort shock. The provenance audit reveals $O$ exactly after passing a delay $t$ and charges a fee $c$; it is not a noisy classifier in this study. The deadline is $d=3$ ticks. Reuse takes one tick and costs $0.02$, fresh sampling takes two ticks and costs $0.13$, and the audit has delay $1$ and fee $0.005$ in development, delay $1$ and fee $0$ in the mechanism setting, and delay $3$ and fee $0.07$ in stress. The deployment threshold is $0.40$.

The `fixed_source` policy chooses a source before any audit output is available and integrates over $O$. The `priced_audit` policy may purchase the audit when the remaining deadline still permits a source, then chooses a feasible source conditional on the observed overlap state. If $V(a,o)$ denotes the expected net value of source $a$ with known overlap $o$, the post-audit planning value of the option is

$$
\mathbb E_{O\mid H}\left[\max_{a\in\mathcal A(d-t)} V(a,O)\right]-c,
$$ {#eq:m67b0d6d9d212}

where $H$ is the historical report, $d$ is the deadline, $t$ is the audit delay and $c$ is the audit charge. In [@eq:m67b0d6d9d212], the feasible set $\mathcal A(d-t)$ contains stopping and any source whose duration fits the remaining ticks. When $d-t$ is too short for a source, the audit cannot inform procurement; with $d=3$ and stress delay $t=3$, the remaining allowance is zero. Both arms choose deployment after the report their schedule purchases. The primary score subtracts fees from deployment utility $\theta-0.40$ when deployment occurs; recovery is the Brier loss on the sign of the true deployment effect.

::: {#prop:audit-purchase-condition .proposition title="Purchase condition for a feasible final audit"}
Consider a fixed source and a feasible final audit with two deployment actions, holding later purchase options fixed. Under the finite likelihood and deployment loss of this study, buying the audit strictly improves optimal expected utility if and only if each fixed action's total regret across reports exceeds the audit fee.
:::

The condition in [@prop:audit-purchase-condition] formalises the decision boundary on audit purchase; Lean checks the equivalence and the fixed-action consequence in `formal/Integrated.lean` as `primary_audit` and `primary_fixed_action`, conditional on the finite law and fixed later options.

## Study II: Registry-aware multisite replication

The second linked study turns from dependence between reports to selective availability of registered sites. A latent population sign $\theta\in\{-1,+1\}$ is uniform. Fourteen sites are registered, seven in each of two tracks indexed by $j\in\{0,1\}$. Conditional on $\theta$, sites are independent and track $j$ has local positive-result probability $\pi_j(\theta)=0.5+0.22\,\theta(1-0.28j)$ in development and mechanism, with heterogeneity increased to $0.52$ under stress. Positive results are disclosed with probability $\rho_+=0.90$. Negative results are disclosed with probability $\rho_{j,-}=\max\{0,\rho_--0.10j\}$, where the true negative-report disclosure rate $\rho_-$ is $0.30$ in development, $0.90$ in the mechanism setting and $0.13$ in stress. The registry-aware policy uses its own assumed rates: $0.90$ in mechanism with zero track gap, and $0.30$ in development and stress with the nominal track gap. The mechanism setting therefore makes actual and assumed disclosure equal and removes the track gap; stress makes negative reports far less visible than the policy assumes.

An unreported site contributes the likelihood

$$
L_j(\mathrm{missing}\mid\theta)
=
\pi_j(\theta)(1-\rho_{j,+})+
(1-\pi_j(\theta))(1-\rho_{j,-}).
$$ {#eq:me9c23852dee0}

The `registry_likelihood` policy multiplies the terms in [@eq:me9c23852dee0] for missing sites together with outcome likelihoods for reported sites and compares the two resulting effect probabilities against the same deployment threshold $0.15$. The `available_site_only` policy ignores missing sites and uses only the reported outcomes. Both deploy when $2\,\Pr(\theta=+1\mid\text{registry})-1>0.15$, so the contrast isolates how missingness enters the likelihood rather than different decision thresholds. The evaluator scores deployment utility $\theta-0.15$ when deployment occurs against the sampled population sign and also records Brier recovery for that sign.

The following conditional identity explains when a missing report carries directional evidence and why equal disclosure erases it.

::: {#prop:missing-evidence-sign .proposition title="When a missing site favours a negative effect"}
Within one disclosure track, write $\pi_+=\pi_j(+1)$ and $\pi_-=\pi_j(-1)$ for the local positive-result probabilities and let $\rho_+$ and $\rho_-$ be the positive- and negative-result disclosure rates. Under [@eq:me9c23852dee0], the missing-report contrast is
$$
L_j(\mathrm{missing}\mid -1)-L_j(\mathrm{missing}\mid +1)
=(\pi_+-\pi_-)(\rho_+-\rho_-).
$$ {#eq:missing-sign-identity}
By [@eq:missing-sign-identity], if $\pi_+>\pi_-$, a missing report is strictly more likely under $\theta=-1$ than under $\theta=+1$ if and only if $\rho_+>\rho_-$; if $\rho_+=\rho_-$, the missing-report likelihood is independent of $\theta$. The identities and sign equivalence are checked in `formal/Integrated.lean` as `second_omission`, `second_evidence` and `second_ignorable`, conditional on the single-track likelihood.
:::

## Effects, evidence, and allocation

The original Gaussian controls ask a related question without binary outcomes or delivery delay. For claim $c$, let $\theta_c$ be the source effect and $\delta_c$ its change in the named target context. The estimand is the lab- and cohort-free target effect $T_c=\theta_c+\delta_c$. An estimate $Y_i$ for claim $c(i)$ in laboratory $\ell(i)$ obeys

$$
Y_i = \theta_{c(i)} + I_i\delta_{c(i)} + b_{\ell(i)} + \sum_k Z_{ik} u_k + \epsilon_i,
$$ {#eq:m29eb78da6df9}

where $I_i$ indicates that study $i$ took place in the target context, $b$ is a lab offset, $Z$ is the study-by-cohort incidence matrix, and $u$ is a cohort offset. All offsets and residuals have independent, centered Gaussian priors. The global claim effects have fixture-specified means and variances. In [@eq:m29eb78da6df9], the target-context indicator separates source and transfer contributions while the cohort incidence row assigns each report to its shared source. Conditional on the source effects, transfer offsets and laboratory effects, the estimate covariance is

$$
R = Z\operatorname{diag}(v)Z^\top + \operatorname{diag}(r),
$$ {#eq:m7b7231e65eb8}

where $v$ and $r$ are cohort and residual variances in squared standardized-effect units. For any vector $a$, the cohort term contributes $\sum_k v_k(a^\top Z)_k^2$. Positive residual variances make the sum in [@eq:m7b7231e65eb8] positive definite. The independent baseline discards the off-diagonal entries of this term and retains its diagonal. Its study marginals therefore start with the same stated measurement variances.

If $K$ is the marginal covariance of estimates after adding the prior contribution of claim, transfer, and lab effects, and $q_c$ is their cross-covariance with $T_c$, standard Gaussian conditioning yields

$$
m_c=\mathbb{E}[T_c]+q_c^\top K^{-1}(y-\mathbb{E}[Y]),\qquad
s_c^2=\operatorname{Var}(T_c)-q_c^\top K^{-1}q_c.
$$ {#eq:mec12990de75b}

The calculation in [@eq:mec12990de75b] uses linear solves, and it deduplicates reports by evidence ID before conditioning. The fixture has three claims, two labs, three cohorts, two contexts, and four initial estimates. Two alpha papers use the original cohort. The archive also has estimates from two claims, so a cohort offset can couple forecasts across claims. The only prospective fresh cohort can fund at most one new-sample or target-context action. A reanalysis costs one unit, a source replication costs three, a target assessment costs four, and stopping costs zero under the six-unit ceiling.

## Design objective

A terminal deployment yields $T_c-\tau$, with $\tau=0.2$ standardized effects. Forgoing deployment yields zero. Thus the decision is to deploy when the public posterior mean exceeds $\tau$. For a proposed subset $A$, Gaussian conditioning determines the post-study variance $s_{c,A}^2$ before values are observed. The prospective posterior mean $M_{c,A}$ is Gaussian with mean $m_c$ and variance $s_c^2-s_{c,A}^2$. The score for the proposed design is

$$
V(A)=\sum_c \left\{\mathbb{E}\big[(M_{c,A}-\tau)_+\big]-(m_c-\tau)_+\right\}.
$$ {#eq:mcc7122cc261b}

The decision rule maximizes the expected utility gain in [@eq:mcc7122cc261b] over feasible subsets. Cost enters the feasibility rule. A fixed policy commits to the chosen subset after seeing the historical estimates. The adaptive policy executes its first lexicographically ordered action, observes the selected outcome, and solves the remaining open-loop problem again. This replanning objective is a finite collection of subset searches. A decision tree optimized jointly over every possible intermediate outcome would have a different objective.

## Evaluation

The replay scores marginal Gaussian negative log density of $T_c$ in nats and checks equal-tailed 90% intervals. Deployment regret is $\max(T_c-\tau,0)-d_c(T_c-\tau)$, where $d_c$ is the terminal deployment indicator. Claim-level scores are averaged within a simulator world. Ten worlds generated from seeds 0 through 9 share historical observations and potential outcomes across policies. The fixed-spend comparison also uses these ten worlds and holds the inference rule constant. Paired uncertainty is the sample standard deviation of world-level differences divided by the square root of the number of worlds, matching the paired-gain definition in [@def:paired-gain]. This is descriptive Monte Carlo uncertainty for the fixture. Seed 17 is a separate reproducibility example.

## Sensitivity to omitting paired worlds

We compare log loss at equal spend by subtracting the right-hand design's per-claim log loss from the left-hand design's value in the same world. Negative differences favor the left-hand design. We count the worlds favoring each side or tied, and recalculate the mean over the nine retained pairs after omitting each world once. We then enumerate omission sets in increasing size, keeping at least one paired world. The minimum is the first size at which any set brings the remaining mean to zero or reverses its sign. Each deletion removes the same seed from both designs, preserving their common observations, potential outcomes and realized budget. This statistic measures how strongly particular worlds influence the pilot ranking in nats per claim. The analytical bound and paired-label extension are reported in [@eq:omitpairs].

## Partial sharing and the value of a changed decision

We isolate uncertainty about cohort dependence by fixing each published estimate and its marginal measurement variance. Let $C=Z\operatorname{diag}(v)Z^\top$ and let $D_C$ retain only its diagonal. For a shared fraction $w$ the planner uses

$$
R_w=wC+(1-w)D_C+\operatorname{diag}(r),\qquad 0\leq w\leq 1.
$$ {#eq:mab695eb8923a}

Each study retains its own residual error and gains an independent contribution equal to the unshared portion of its cohort variance. The same transformation in [@eq:mab695eb8923a] applies to historical and proposed observations. This preserves all diagonal entries. The covariance remains positive definite because the cohort terms are positive semidefinite and every residual variance is positive. The parameter represents a fraction of cohort error variance, with no implied estimate of the proportion of shared participants.

We enumerate fixed plans at sharing fractions from zero through one in steps of one quarter. For each historical record $h$, let $A_w(h)$ maximize the prospective value computed under $R_w$. We then price the initial purchases under the fixture model with full sharing.

$$
L_w(h)=V_1(A_1(h)\mid h)-V_1(A_w(h)\mid h).
$$ {#eq:m5679abaf4f10}

The loss in [@eq:m5679abaf4f10] is nonnegative up to numerical tie tolerance. It sums expected deployment benefits over claims in standardized effect units. It isolates the allocation step by applying the same reference updating rule after either purchase. It therefore differs from realized per-claim deployment regret and from the log loss of a misspecified forecast.

## Comparing budgets on a common reference scale

::: {#def:budget-frontier .definition title="Budget frontier and allocation regret"}
For a ceiling $b$ and observed record $h$, let $\mathcal{A}_b$ contain each feasible fixed set of purchases, including the empty set. The reference frontier is the greatest value of $V_1(A\mid h)$ over $A\in\mathcal{A}_b$ with full cohort sharing. Allocation regret is the difference between this frontier and the reference value of the set selected under the assumed sharing fraction $w$.
:::

Writing $A_{b,w}(h)$ for the chosen set, the two contrasts derived from [@def:budget-frontier] are

$$
F_b(h)=\max_{A\in\mathcal{A}_b}V_1(A\mid h),\qquad
L_{b,w}(h)=F_b(h)-V_1(A_{b,w}(h)\mid h),\qquad
I_b(h)=F_b(h)-F_{b-1}(h).
$$ {#eq:replication-budget-frontier}

::: {#prop:budget-nesting .proposition title="A higher ceiling expands choice"}
The reference frontier is weakly increasing and its allocation regret is nonnegative in exact arithmetic.

*Proof.* For $b'\geq b$, every set costing at most $b$ satisfies the ceiling $b'$ and the same fresh-cohort constraint. Hence $\mathcal{A}_b\subseteq\mathcal{A}_{b'}$ and maximizing the same function over the larger set cannot reduce its value. The misspecified planner still selects a member of $\mathcal{A}_b$. Its full-sharing valuation is therefore bounded by $F_b(h)$. Nested feasible sets impose neither nested maximizing sets nor diminishing increments.
:::

We evaluate [@eq:replication-budget-frontier] at ceilings zero through six and sharing fractions 0, 0.5 and 1 using 48 histories from seeds 32 through 79. For each history and fraction we enumerate feasible subsets once, score each set using the prospective Gaussian value, and filter the menu at each ceiling. At every ceiling both planners value the same feasible action set using historical estimates with the same marginal measurement variances. The evaluator then prices both selected plans under full sharing. Standard errors summarize matched history-level scores or contrasts as their sample standard deviation divided by $\sqrt{48}$. The two measurements have a common utility scale. Increments measure the expected benefit of relaxing the ceiling. Regret measures the opportunity cost of choosing under a different covariance at a given ceiling.

## An exact variance floor under reuse

A scalar control removes the laboratory and context-transfer terms and starts from a unit prior variance. It compares $n$ Gaussian measurements of one effect when the cohort component with variance $c$ is shared across them or independently drawn for each. Each row retains the same marginal noise $c+r$ and independent residual variance $r$. The sample mean is sufficient in this exchangeable normal design. Its noise variance is $c+r/n$ under reuse and $(c+r)/n$ across distinct cohorts. Adding precisions gives the posterior variance for mean noise $s$.

$$
V(s)=\frac{s}{1+s}.
$$ {#eq:replication-cohort-floor}

::: {#prop:replication-cohort-floor .proposition title="Irreducible uncertainty under cohort reuse"}
With positive $c$ and $r$ and $n>1$, $V(c+r/n)>V(c)$ and $V(c+r/n)>V((c+r)/n)$. The inequalities hold for a unit-variance prior and the model in [@eq:replication-cohort-floor].
:::

By [@prop:replication-cohort-floor], increasing the number of reports with reused samples can reduce independent residual noise while leaving a positive variance floor. We check the exact sufficient-mean calculation in [@eq:replication-cohort-floor] against the production Gaussian posterior for $n$ in $\{1,2,4,8,16\}$ and three shared-private variance pairs. The one-report arm controls for any change in marginal precision. These design rows are outside the fixed funding menu and carry no study costs.

## What is a second measurement worth?

The state denotes transfer of one claim. A second analysis of shared data can duplicate evidence. The two channels omit covariance between multiple claims and the allocation of a common budget.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The first opportunity uses the repeat channel conditional on the original positive signal. The last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

The recursion in [@eq:m8f4953e2faf6] compares buying the final reading with skipping it, adding the final fee only on purchase. The first opportunity is evaluated by integrating over all of its possible reports, propagating each posterior through the transition, adding the first fee only when that reading is purchased and then applying $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together from zero through eight times their base values.

## Generative delivery-disruption study

The delivery-disruption model has two binary target effects $\theta_i\in\{-1,+1\}$, two independent symmetric historical cohort shocks $Z_i\in\{-1,+1\}$, and a common overlap fraction $w\in\{0,1/2,1\}$. The prior is uniform on the 48 latent worlds. Each observed historical report has its own conditional Bernoulli draw. A reanalysis shares the same claim's old cohort shock, with strength scaled by $w$. For a report that arrives,

$$
\Pr(Y_i=1\mid \theta_i,Z_i,w)
=\frac12+\lambda_i\theta_i + 0.20\,c_i(w)Z_i .
$$ {#eq:replication-v2-report}

In [@eq:replication-v2-report], $c_i$ is one for the historical report, $w$ for reanalysis and zero for the fresh and direct-target studies. Sensitivity $\lambda_i$ is 0.18, 0.28 or 0.44 for historical or reanalysis, fresh, or direct target, respectively. An optional provenance audit reports the correct overlap category with probability 0.8 and each other category with probability 0.1. Prospective outcome draws are independent conditional on the latent world. Shared shocks therefore create dependence after marginalizing over that world.

The funder has four credits and four calendar ticks. Reanalysis, fresh sampling and direct target studies charge one, two and three credits. Their durations are one, two and two ticks in development. The held-out regime increases missing-result probabilities and adds a tick to the target duration. Missingness is independent of the latent world and separately observed. Purchases are sequential and a candidate purchase is feasible only if it can resolve by the deadline. Each charged credit subtracts 0.025 from utility. Deployment on a claim pays $\theta_i-0.2$ and withholding pays zero. Deployment uses the posterior mean with threshold 0.2. The secondary score is the terminal mean Brier loss over the two positive effects.

The fixed rule chooses the best feasible schedule before receiving any prospective result. Replanning recomputes that fixed problem after each reveal. The contingent policy enumerates branches at every public history and chooses the highest expected utility, with stopping included. Independence is a supplementary baseline that omits shared cohort loadings. All rules face the same charged actions, missingness and calendar. Development uses seeds 1000–1063. Held-out evaluation uses 50000–50127 under the prespecified disrupted-delivery profile. Standard errors use paired world differences.

::: {#prop:replication-v2-contingent .proposition title="The value of conditioning a continuation"}
A balanced two-point cohort shock leaves the single-report marginal fixed and makes the covariance of the historical and reuse indicators proportional to overlap. In a binary branch with identical options and charges, choosing the better continuation on each branch weakly dominates precommitting to either.
:::

Lean checks the marginal–covariance identity and the branching inequality in [@prop:replication-v2-contingent] in `formal/Domain.lean` as `symmetric_shock_marginal_and_covariance` and `contingent_choice_dominates_fixed`. The branching inequality concerns expected utility. The finite program implements it recursively on the full observation support, including missing results. Realized sample averages can differ from the expected ordering.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

The estimator in [@eq:m5e24285ad9e2] retains within-label dependence and implements the estimand of [@def:paired-gain]. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation. In the prospective replication, the preregistered primary estimate is the stress-setting mean paired gain, positive for improvement; the mechanism gain, stress-minus-mechanism shift and recovery contrast are secondary outcomes. Both symmetric beta prior shapes 0.5 and 1 are reported for win probabilities, and no significance screening or outcome-dependent stopping is applied.
