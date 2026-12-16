# Methods

## Paid studies with overlap and a delivery clock

The new process has two binary target effects $\theta_i\in\{-1,+1\}$, two independent symmetric historical cohort shocks $Z_i\in\{-1,+1\}$, and a common overlap fraction $w\in\{0,1/2,1\}$. The prior is uniform on the 48 latent worlds. Each observed historical report has its own conditional Bernoulli draw. A reanalysis shares the same claim’s old cohort shock, with strength scaled by $w$. For a report that arrives,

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

Lean checks both identities in [@prop:replication-v2-contingent]. The branching inequality concerns expected utility. The finite program implements it recursively on the full observation support, including missing results. Realized sample averages can differ from the expected ordering.

## Effects, evidence, and allocation

For claim $c$, let $\theta_c$ be the source effect and $\delta_c$ its change in the named target context. The estimand is the lab- and cohort-free target effect $T_c=\theta_c+\delta_c$. An estimate $Y_i$ for claim $c(i)$ in laboratory $\ell(i)$ obeys

$$
Y_i = \theta_{c(i)} + I_i\delta_{c(i)} + b_{\ell(i)} + \sum_k Z_{ik} u_k + \epsilon_i,
$$ {#eq:m29eb78da6df9}

where $I_i$ indicates that study $i$ took place in the target context, $b$ is a lab offset, $Z$ is the study-by-cohort incidence matrix, and $u$ is a cohort offset. All offsets and residuals have independent, centered Gaussian priors. The global claim effects have fixture-specified means and variances. Conditional on the source effects, transfer offsets and laboratory effects, the estimate covariance is

$$
R = Z\operatorname{diag}(v)Z^\top + \operatorname{diag}(r),
$$ {#eq:m7b7231e65eb8}

where $v$ and $r$ are cohort and residual variances in squared standardized-effect units. For any vector $a$, the cohort term contributes $\sum_k v_k(a^\top Z)_k^2$. Positive residual variances make the sum positive definite. The independent baseline discards the off-diagonal entries of this term and retains its diagonal. Its study marginals therefore start with the same stated measurement variances.

If $K$ is the marginal covariance of estimates after adding the prior contribution of claim, transfer, and lab effects, and $q_c$ is their cross-covariance with $T_c$, standard Gaussian conditioning yields

$$
m_c=\mathbb{E}[T_c]+q_c^\top K^{-1}(y-\mathbb{E}[Y]),\qquad
s_c^2=\operatorname{Var}(T_c)-q_c^\top K^{-1}q_c.
$$ {#eq:mec12990de75b}

The calculation uses linear solves, and it deduplicates reports by evidence ID before conditioning. The fixture has three claims, two labs, three cohorts, two contexts, and four initial estimates. Two alpha papers use the original cohort. The archive also has estimates from two claims, so a cohort offset can couple forecasts across claims. The only prospective fresh cohort can fund at most one new-sample or target-context action. A reanalysis costs one unit, a source replication costs three, a target assessment costs four, and stopping costs zero under the six-unit ceiling.

## Design objective

A terminal deployment yields $T_c-\tau$, with $\tau=0.2$ standardized effects. Forgoing deployment yields zero. Thus the decision is to deploy when the public posterior mean exceeds $\tau$. For a proposed subset $A$, Gaussian conditioning determines the post-study variance $s_{c,A}^2$ before values are observed. The prospective posterior mean $M_{c,A}$ is Gaussian with mean $m_c$ and variance $s_c^2-s_{c,A}^2$. The score for the proposed design is

$$
V(A)=\sum_c \left\{\mathbb{E}\big[(M_{c,A}-\tau)_+\big]-(m_c-\tau)_+\right\}.
$$ {#eq:mcc7122cc261b}

The decision rule maximizes this expected utility gain over feasible subsets. Cost enters the feasibility rule. A fixed policy commits to the chosen subset after seeing the historical estimates. The adaptive policy executes its first lexicographically ordered action, observes the selected outcome, and solves the remaining open-loop problem again. This replanning objective is a finite collection of subset searches. A decision tree optimized jointly over every possible intermediate outcome would have a different objective.

## Evaluation

The replay scores marginal Gaussian negative log density of $T_c$ in nats and checks equal-tailed 90% intervals. Deployment regret is $\max(T_c-\tau,0)-d_c(T_c-\tau)$, where $d_c$ is the terminal deployment indicator. Claim-level scores are averaged within a simulator world. Ten worlds generated from seeds 0 through 9 share historical observations and potential outcomes across policies. The fixed-spend comparison also uses these ten worlds and holds the inference rule constant. Paired uncertainty is the sample standard deviation of world-level differences divided by the square root of the number of worlds. This is descriptive Monte Carlo uncertainty for the fixture. Seed 17 is a separate reproducibility example.

## Sensitivity to omitting paired worlds

We compare log loss at equal spend by subtracting the right-hand design's per-claim log loss from the left-hand design's value in the same world. Negative differences favor the left-hand design. We count the worlds favoring each side or tied, and recalculate the mean over the nine retained pairs after omitting each world once. We then enumerate omission sets in increasing size, keeping at least one paired world. The minimum is the first size at which any set brings the remaining mean to zero or reverses its sign. Each deletion removes the same seed from both designs, preserving their common observations, potential outcomes and realized budget. This statistic measures how strongly particular worlds influence the pilot ranking in nats per claim.

## Partial sharing and the value of a changed decision

We isolate uncertainty about cohort dependence by fixing each published estimate and its marginal measurement variance. Let $C=Z\operatorname{diag}(v)Z^\top$ and let $D_C$ retain only its diagonal. For a shared fraction $w$ the planner uses

$$
R_w=wC+(1-w)D_C+\operatorname{diag}(r),\qquad 0\leq w\leq 1.
$$ {#eq:mab695eb8923a}

Each study retains its own residual error and gains an independent contribution equal to the unshared portion of its cohort variance. The same transformation applies to historical and proposed observations. This preserves all diagonal entries. The covariance remains positive definite because the cohort terms are positive semidefinite and every residual variance is positive. The parameter represents a fraction of cohort error variance, with no implied estimate of the proportion of shared participants.

We enumerate fixed plans at sharing fractions from zero through one in steps of one quarter. For each historical record $h$, let $A_w(h)$ maximize the prospective value computed under $R_w$. We then price the initial purchases under the fixture model with full sharing.

$$
L_w(h)=V_1(A_1(h)\mid h)-V_1(A_w(h)\mid h).
$$ {#eq:m5679abaf4f10}

The loss is nonnegative up to numerical tie tolerance. It sums expected deployment benefits over claims in standardized effect units. It isolates the allocation step by applying the same reference updating rule after either purchase. It therefore differs from realized per-claim deployment regret and from the log loss of a misspecified forecast.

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

By [@prop:replication-cohort-floor], increasing the number of reports with reused samples can reduce independent residual noise while leaving a positive variance floor. We check the exact sufficient-mean calculation against the production Gaussian posterior for $n$ in $\{1,2,4,8,16\}$ and three shared-private variance pairs. The one-report arm controls for any change in marginal precision. These design rows are outside the fixed funding menu and carry no study costs.

## What is a second measurement worth?

The state denotes transfer of one claim. A second analysis of shared data can duplicate evidence. The two channels omit covariance between multiple claims and the allocation of a common budget.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The first opportunity uses the repeat channel conditional on the original positive signal. The last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

We compare buying the first reading with skipping it, adding the first fee only on purchase. We integrate over all possible reports and propagate each posterior through the transition before evaluating $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together from zero through eight times their base values.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
