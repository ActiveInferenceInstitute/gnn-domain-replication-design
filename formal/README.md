# Scope of the Lean check

At identical report count and marginal precision, what variance can repeated cohort use remove?

The paper-specific module `Domain.lean` uses `FepSketches.decision_risk`. The checked declarations are `shared_cohort_floor`, `duplicate_report_information`.

The empirical scope of the executable check is narrower than a claim about real-world performance. The scalar design removes laboratory and transfer uncertainty and assigns no study costs. The variance floor does not select a funding plan.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the earlier Lean 4.36 audit, use the original versioned release and its pinned dependencies. The new decision checks below require the separate Lean 4.37 packet.

## Terminal reports

`PaidRead.lean` proves the last-reading rule under Bayes logarithmic loss and the inclusion result for fixed plans. `ReportMarket.lean` prices a postprocessed report and a decoder supported on all possible truths. Its strict purchase condition compares with both the fine experiment and the option to skip. A zero threshold requires recoverability on prior support and calibration on occupied signals.

In `scripts/report_market.py` the fixed quarter-swap channel preserves any third label. Exact integer weights witness garbling. A rational separating payoff rules out reverse simulation for the tested pairs. The binary error comparison uses a different loss and is checked independently by summing the smaller joint mass in each report column. The log scores use floating point with a direct cross-entropy check. The Lean theorems do not certify those computations or the domain simulator.

## Integrated decision checks

[Two new arguments](Integrated.lean) accompany the paired experiments. The [source record](integrated-obligations.json) binds each claim to the model, parameters, intervention, evaluator and policy code.

- For a fixed source and a feasible final audit with two deployment actions, buying the audit strictly improves optimal expected utility exactly when each fixed action’s total regret across reports exceeds the audit fee. This comparison holds later purchase options fixed.
- Within one disclosure track, a missing result is more likely under a negative effect than a positive effect if positive findings are more common under the positive effect and more likely to be published. Equal reporting rates erase this evidence.

For a standalone numerical check, run the [boundary cases](https://github.com/ActiveInferenceInstitute/gnn-research/tree/main/formal/decision-check) from a matching research checkout. With the two repositories side by side, run this from the domain directory.

~~~sh
python3.15 -I -B ../gnn-research/formal/decision-check/controls.py .
~~~

Follow the packet instructions to compile the decision bridge and all domain modules. The statements are conditional reductions. The numerical cases test particular boundaries of the executable models.
