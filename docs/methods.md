# Replication replay methods

## Generating model and units

The [domain GNN specification](../models/replication-design.gnn.md) and [local binding](../models/replication-design.binding.json) identify the executable parts of the model. `fixtures/small.json` defines three claims, two labs, and three cohorts. The target effect for claim $c$ is $T_c=\theta_c+\delta_c$. The source effect is $\theta_c$ and the context offset is $\delta_c$. Study $i$ adds its lab effect, cohort effect, and independent residual to the corresponding context-specific claim effect. Effects are standardized and variances use squared effect units. All latent terms are independent at generation and the stated prior hyperparameters remain fixed during inference. The executable computes the conditional Gaussian distribution by Cholesky solve.

The one-hot incidence matrix `Z` marks each report's cohort. Given the claim and lab effects, the estimate covariance is `Z diag(v) Zᵀ + diag(r)`, where `v` is the cohort variance and `r` is the residual variance. For each vector `a`, its cohort quadratic form is a sum of squared entries of `Zᵀ a` weighted by nonnegative variances. Positive residual variances yield a positive definite matrix. The independent pooling comparison keeps individual residual and cohort variances, and zeros cross-report terms for the cohort factor only. The common claim and lab structure is shared across policies. The fixture gives a reanalysis smaller residual variance while it retains the original study's cohort error. The single fresh cohort is a capacity constraint on all new-sample and target-context actions combined.

## Information and event order

The seeded generator draws claim sources, transfer offsets, lab offsets, cohort offsets, historical study residuals, and prospective study residuals, in that order. It generates all potential outcomes before the first choice, using one isolated `random.Random` stream. Candidate action IDs are sorted when loading the fixture. All policies use the same world and no policy samples random actions.

1. Materialize and validate the historical public observations. Each has an ID, claim, lab, context, cohort, residual variance, and an estimate or null. The observed `pre_action` record includes these rows, purchases completed so far, and the remaining units. Unknown public fields are rejected, including an injected latent effect.
2. From that view, enumerate feasible subsets of the numbered actions for the active plan. Subsets contain each action at most once and permit at most one study of the new cohort across the entire episode. Costs are one for reanalysis, three for a new source sample, four for target assessment, and zero for stopping. Initial spend and the budget clock both start at zero, and remaining units start at six.
3. Choose the first action in the plan's sorted ID order and record the pre-action view, decision, cost, and tick before querying its outcome. Reveal and validate only the selected potential outcome, append it to public evidence, deduct its cost, and advance the tick by the same number of budget units. Under fixed allocation, the agent completes its original subset. Under adaptive allocation, it enumerates remaining subsets using the refreshed public view.
4. An empty plan produces a final `stop` event with zero cost and no reveal. Compute the terminal target forecasts, their 90% credible intervals and deployment decisions from the completed public record. Evaluator truth is used after the terminal forecast to score it.

Exact duplicate evidence rows with an estimate yield one likelihood contribution, regardless of row order. Conflicting contents under one ID raise an error. A tagged missing result would still consume its purchased budget and time. All fixture outcomes are complete. The evidence graph consists of shared claim, lab, context, and cohort labels on each estimate. Treatment of fractional overlap and an explicit publication- or method-selection model are separate extensions.

A valid null observation stays in the public record and contributes no likelihood. A planned study affects the forecast of target variance and leaves the current target mean unchanged. The [registered implementation](../src/gnn_replication/cohorts.py) checks labels on observations with estimates. For manually assembled inputs, the [checked example](api/index.md) also checks claim, lab, context and cohort labels on null and planned rows before forecasting.

## Utility, comparisons, and verification

With a deployment threshold of 0.2, current expected terminal utility per claim is the positive part of posterior mean minus threshold. Future measurements move the conditional mean according to a normal distribution with variance equal to the pre-study posterior variance minus the post-study posterior variance. The subset objective sums expected positive parts after measurement and subtracts current utility. Cost enters as a hard budget constraint. The empty design sets the zero-gain reference. Gains within `1e-12` are treated as tied, preferring lower cost and then the lexicographic tuple of action IDs. An exact tie at the deployment threshold forgoes deployment.

A covariance-aware fixed policy and an independent pooling policy both choose complete subsets at the initial view. A covariance-aware adaptive policy updates the open-loop choice after each revealed study. This is a receding-horizon computation, with no integration over later allocation branches. Target forecasting and deployment decisions are scored at termination using marginal Gaussian log loss, 90% interval coverage, and regret against the evaluator's fully informed deployment decision. The regret is measured in standardized effect units. The pilot compares matched worlds and holds the fixed-spend experiment's inference method constant. Study-choice effects outside simulation need additional evidence.

```sh
PYTHON=python3.14 sh run.sh
PYTHON=python3.15 sh run.sh
python3.15 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3.15 tests/independent_scorer.py fixtures/small.json output/run-17.json output/run-17.evaluator.json
python3.15 scripts/paper_data.py
```

The public configuration digest hashes raw fixture bytes, and the model digest hashes the source notation. The public execution metadata identifies the checked-out Git revision and whether the tree was dirty. Removing execution metadata from the public trace gives the stable decision and forecast bytes. The evaluator score is stable independently of the public-byte digest used to pair the files. Treat the evaluator trace and the generator seed as private during decisions that depend on confidential outcomes. The regression tests use a hand-calculated two-report case with shared covariance. The independent scorer rejects duplicate JSON members and nonfinite numbers. It enumerates feasible subsets from the recorded public observations using its own pairwise covariance calculation, checks the recorded plan, gain, and action for each event, and recomputes terminal forecasts and evaluator scores. Only the score calculation uses evaluator target effects. The executable binding checks every GNN factor against its specific code symbol or prior key.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

## Changing shared error without changing precision

The generic control attaches a copying probability to a favorable binary report. The replication model uses Gaussian cohort errors, which can partially correlate different numerical estimates. The parameter `weight` in [overlap.py](../src/gnn_replication/overlap.py) scales the common cohort variance and reallocates the remainder to independent study residuals. It neither copies a reported number nor estimates participant overlap. Apply the transformation once to the original configuration and original history. Repeated applications would multiply the assumed shared fractions.

Run `python3.15 scripts/model_study.py`. For each fixed history the study compares complete feasible first plans. A weight of zero gives the diagonal planning model. A weight of one recovers the reference covariance. All selected plans are rescored in reference effect units with the original covariance and a common terminal decision rule. Compare choices using the saved action IDs, and compare values using `loss`. Subtracting `planner_gain` values across weights mixes different predictive distributions. The ten histories come from the pilot. No prospective outcomes enter plan selection.

## Optional sensing and the domain experiment

The state denotes transfer of one claim. A second analysis of shared data can duplicate evidence. The two channels omit covariance between multiple claims and the allocation of a common budget. The first opportunity uses the repeat channel conditional on the original positive signal. The last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 10 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.414387 | 0.414387 | 0.000000 |
| 0.5 | 0.0075 | 0.0510 | 0.472887 | 0.472887 | 0.000000 |
| 1 | 0.0150 | 0.1020 | 0.531387 | 0.531387 | 0.000000 |
| 2 | 0.0300 | 0.2040 | 0.641468 | 0.641039 | 0.000429 |
| 4 | 0.0600 | 0.4080 | 0.668748 | 0.668748 | 0.000000 |
| 8 | 0.1200 | 0.8160 | 0.668748 | 0.668748 | 0.000000 |

At the base fees the best fixed schedule scored 0.531387 nats and the conditional rule scored 0.531387 nats. The largest reduction on the fee grid was 0.000429 nats at a multiplier of 2. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
