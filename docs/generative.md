# Uncertain overlap and contingent funding

The edition model is `models/v2.gnn.md`. Its executable is `scripts/generative.py`. With `PYTHONPATH="$PWD/vendor:$PWD"`, call `world(seed, scenario)` from the repository root using seeds 1000–1063 for `standard-delivery` and 50000–50127 for `disrupted-delivery`. Primary scores are realized net deployment utility. Recovery is terminal Brier loss over the two binary effects. The public trace gives chosen reports only at declared availability times. The evaluator sees the latent effects and the unchosen potential outcomes.

## Independent numerical expectations

- `half_overlap_marginal` is $(0.68-0.10+0.68+0.10)/2=0.68$ when the target effect is $+1$ and the underlying symmetric shock is marginalized.
- `half_overlap_covariance` is $0.20(0.20/2)=0.02$. The historical and reuse probabilities are $0.68+0.20Z$ and $0.68+0.10Z$. Given $Z$ the Bernoulli draws are independent. Expanding the product and using $E[Z]=0$ and $E[Z^2]=1$ gives the covariance.
- `missing_total_variation` is 0. A positive state-independent missingness probability is the same multiplier for each state in Bayes’ rule and cancels upon normalization.

The tests use `python3 -m unittest discover -s tests -p test_generative.py`. The Lean declarations `symmetric_shock_marginal_and_covariance` and `contingent_choice_dominates_fixed` verify the covariance and branching steps. The finite tree uses a uniform prior and enumerates the complete observation support. Report delivery and utility are stipulated in this synthetic design.
