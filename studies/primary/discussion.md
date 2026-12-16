## The value of an overlap audit under a funding deadline

Replications that reuse a historical cohort can repeat the same cohort disturbance. Reuse is cheaper than fresh recruitment, which creates a decision problem when the extent of overlap is unknown. The parent funding study models uncertain overlap and report delivery. This experiment isolates the price and time consequences of learning whether the next report would reuse the historical disturbance. Either arm can fund one report or stop after seeing the historical result.

The historical binary report depends on a latent signed effect $\theta$ and symmetric cohort shock $S$. A reuse report has probability $1/2+b\theta+\lambda OS$, where $O$ indicates cohort overlap. A fresh report uses a different effect sensitivity and an independent draw without the shock. The overlap audit perfectly classifies $O$ after a paid delay. The policy computes the exact expected terminal value of each source under the finite model, including the option to decline deployment. If $V(a,o)$ gives the expected net value of source $a$ with known overlap $o$, then the post-audit planning value is

$$
\mathbb E_{O\mid H}\left[\max_{a\in\mathcal A(d-t)} V(a,O)\right]-c,

$$
where $H$ is the historical report, $d$ is the deadline, $t$ is the audit delay, and $c$ is the audit charge. The fixed-source arm integrates over overlap and selects a source before any audit is released. Both arms choose deployment after whatever report their schedule purchases.

Matched worlds vary overlap prevalence and price. A delay that consumes the deadline prevents an audit from informing replication. The conditional option should be valuable when the preferred source differs across overlap states and the audit remains affordable and timely. Realized net deployment utility and effect-sign Brier loss capture complementary aspects of the decision.

The binary overlap state and exact audit idealize participant linkage. Empirical validation could use pooled trials with audited participant identifiers and logged recruitment timelines. An out-of-sample replay would compare realized sourcing costs, posterior calibration, and decision regret against an audited full-information benchmark while propagating uncertainty from unresolved linkages.
