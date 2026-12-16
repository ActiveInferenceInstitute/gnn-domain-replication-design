## Selective disclosure in registered multisite replication

A multisite replication can produce an apparently persuasive record when positive sites report more often than negative sites. A complete registry exposes the set of missing reports, even when their outcomes remain unavailable. This experiment compares decision policies that condition on the pattern of disclosure or analyze only the reports that arrive. Both policies use the same site registry and binary outcomes, so the contrast depends on how missingness enters the likelihood.

The population effect takes one of two signs before any reports are generated. Sites are conditionally independent given this sign, and a public site track changes the magnitude of the response signal. For track $j$, let $\pi_j(\theta)$ be the chance of a positive local result and let $\rho_{j,+}$ and $\rho_{j,-}$ describe disclosure for positive and negative results. An unreported site has likelihood

$$
L_j(\mathrm{missing}\mid\theta)
=
\pi_j(\theta)(1-\rho_{j,+})+
(1-\pi_j(\theta))(1-\rho_{j,-}).

$$
The registry policy applies this likelihood to missing records and uses the observed outcome and disclosure probabilities for reported records. The available-site policy uses only the outcome likelihood for each delivered report. Both compare the expected effect with the same deployment threshold. The evaluator measures deployment utility and calibration against the sampled population sign.

Matched settings include equal disclosure rates, under which missingness contributes a common factor to the exact likelihood. A stress setting lowers negative disclosure relative to the nominal registry model and makes one site track less informative. Modeling registry omissions should reduce upward bias when disclosure is calibrated. Calibration drift may weaken that gain because the true local outcomes at missing sites remain unavailable.

The simulator assumes a complete registry and a simple two-track structure. An empirical benchmark would assemble preregistered multisite protocols with dates, registered sites, report dispositions, and an independently obtained full set of outcomes. Disclosure models could be fitted on earlier projects and evaluated on later projects, including a prespecified outcome-stratified sensitivity analysis for sites that never supply independently recoverable results.
