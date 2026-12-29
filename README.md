# Replication design under cohort overlap and selective disclosure

[Read the paper](paper/gnn-domain-replication-design.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581625](https://doi.org/10.5281/zenodo.25581625) · [Concept DOI 10.5281/zenodo.25247846](https://doi.org/10.5281/zenodo.25247846) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/v2026.12.23) · [Zenodo record 25581625](https://zenodo.org/records/25581625) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.replication-cohort-overlap-disclosure) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-replication-design.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Priced and delayed overlap audits

When is an overlap audit worth buying before selecting a replication source?

Evaluate the net expected value of access to an audit-conditioned replication source. The score measures net deployment utility per funding decision. Higher raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Sequential operators](studies/primary/sequential.py) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

For new policy work, run the [sequential trace](examples/README.md) with `python3.15 examples/trace.py primary`. It starts with the historical report and releases only a purchased audit and the chosen report, subject to the funding deadline. Each arm has its own input digest.

The frozen replay supplies both potential reports and the overlap audit in the initial observation. The original policies restrict which fields they use, but the shared input digest covers the whole packet. Keep the original commands for reproducing the archived results.

## Registry-aware multisite replication

Does modeling the disclosure pattern of registered sites improve generalization decisions?

Treat missing reports as observations using calibrated site-specific disclosure rates. The score measures net deployment utility per multisite replication. Higher raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use an independent generator and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed.

```sh
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
python3.15 examples/trace.py second
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**Which replication is worth funding next?**

Grow from a single claim with two related reports to labs, datasets, methods, research programs and competing funding priorities. Make overlapping evidence explicit.

[Contribute](docs/HANDOFF.md) · [GNN model](models/reference.gnn.md) · [Source binding](.github/GNN.md) · [Developer guide](docs/README.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

### Run the synthetic control

```sh
sh run.sh
python3 reference.py
```

Use Python 3.14 or newer. No dependencies or setup credentials are needed. The reference checks the GNN digest against the stored parser record and emits one `gnn-research/reference-v1` JSON object. Inspect [the expected output](tests/expected.json).

A one-step decision after a favorable observation. Compare a possibly copied report, a fresh report and stopping. Each net value equals expected information gain in nats minus the declared cost. Check the entropy difference against expected posterior KL divergence. All three projects in this group share one decision rule.

### Replay a replication allocation

```sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/independent_scorer.py fixtures/small.json output/run-17.json output/run-17.evaluator.json
```

The [fixture](fixtures/small.json) compares reanalysis, fresh sampling and target-context assessment under a six-unit budget. The default agent updates its allocation after each reveal. Use `--policy independent` for diagonal cohort pooling or `--policy fixed` for a covariance-aware plan chosen before prospective outcomes. The public file includes pre-action evidence, decisions and terminal forecasts. The paired evaluator file contains the synthetic truths, all potential outcomes and proper scores. Seed 17's adaptive path reanalyzes beta and alpha, assesses alpha in the target context and spends six units.

See the [methods](docs/methods.md), [domain GNN specification](models/replication-design.gnn.md), [code binding](models/replication-design.binding.json) and [pilot evidence](evidence/pilot.json).

### Research boundary

The data and outcomes are synthetic. The fixture specifies the variance components, complete follow-up and one reserved fresh cohort. Observed replication outcomes could score forecasts frozen before results arrive. Evaluating historical funding alternatives would require a separate identification strategy.

[Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Model analysis

Does an intermediate shared-error model recover the full-covariance funding plan?

Ignoring shared cohort error changed 7 of 10 fixed plans. Retaining three quarters of the shared variance changed 2. The mean reference loss at zero sharing was 0.007838 effect units. The comparison prices purchases under the original covariance using the same ten simulated histories.

Run `python3.15 scripts/model_study.py` to rebuild the [allocation sensitivity analysis](evidence/model-study.json). See the [partial covariance implementation](src/gnn_replication/overlap.py) and [independent checks](tests/test_model_study.py).

### Follow-up analysis

How much do particular matched worlds drive the equal-spend forecast rankings?

At least 3 paired worlds had to be omitted to erase the fixed advantage over independent pooling, 2 to erase the fixed advantage over adaptive, and 3 to erase the fresh advantage over reanalysis. Targeted omission measures influence in ten simulated worlds per contrast.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
