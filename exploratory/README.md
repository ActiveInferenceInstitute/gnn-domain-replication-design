# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does faster audit delivery matter when the audit is free?

The proposal `priced_audit` competes with `fixed_source`. Gain is measured in net deployment utility per funding decision. The two columns vary `audit_price`.

| `audit_delay` | Original 0.07, gain (SE) | Alternative 0.0, gain (SE) |
| --- | --- | --- |
| 3 | 0 (0) | 0 (0) |
| 2 | 0 (0) | 0 (0) |
| 1 | 0 (0) | 0.0021094 (0.0070203) |

The original endpoint change was 0 (0). The alternative change was 0.0021094 (0.0070203). Their paired interaction was **0.0021094 (0.0070203)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 0 | 0 | 0 | 0 | 0 |

Shorter waits alone leave the paid audit unused. With no fee and a one-period wait, the policies emit different records on 270 labels. Enumerating the 64 potential paths gives an expected gain of 0.003114 utility units there and zero at the other five cells. The simulation estimate is small beside its sampling error.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does a policy assuming nearly complete disclosure survive selective reporting?

The proposal `registry_likelihood` competes with `available_site_only`. Gain is measured in net deployment utility per multisite replication. The two columns vary `policy_publish_negative`.

| `publish_negative` | Original 0.3, gain (SE) | Alternative 0.9, gain (SE) |
| --- | --- | --- |
| 0.13 | 0.45039 (0.027912) | 0.11064 (0.015217) |
| 0.3225 | 0.25508 (0.025202) | 0.079199 (0.013132) |
| 0.515 | 0.090137 (0.020356) | 0.034277 (0.0090188) |
| 0.7075 | 0.0047852 (0.015432) | 0.0074219 (0.007006) |
| 0.9 | -0.021289 (0.01066) | 0.002832 (0.0035854) |

The original endpoint change was -0.47168 (0.027759). The alternative change was -0.10781 (0.015672). Their paired interaction was **0.36387 (0.026153)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 509 | 504 | 504 | 264 | 254 | 0 |

At the original assumed disclosure rate the registry rule goes from a substantial advantage to a small disadvantage as negative findings become observable. A rule expecting 90% disclosure has a much flatter profile. The registry likelihood is sensitive to its reporting assumptions even with the same realized site outcomes.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
