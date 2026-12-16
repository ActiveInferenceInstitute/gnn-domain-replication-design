# Optional sensing for Replication allocation

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
02-replication optional sensing

## ModelAnnotation
The state denotes transfer of one claim. A second analysis of shared data can duplicate evidence. The two channels omit covariance between multiple claims and the allocation of a common budget.
The first opportunity uses the repeat channel conditional on the original positive signal. The last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal.
State order matches reference.gnn.md. Read choices are skip or buy. Each sensor law is conditional on the corresponding hidden state. The fixed comparator must decide both purchases before any observations.

## StateSpaceBlock
state[2,type=float]
belief[2,type=float]
sensor[3,2,2,type=float]
transition[2,2,type=float]
read[2,type=int]
signal[3,type=int]
fee[2,type=float]
risk[1,type=float]

## Connections
state>sensor
read>sensor
sensor>signal
signal>belief
belief>transition
transition>state
fee>risk
belief>risk
risk>read

## InitialParameterization
prior_yes=0.61
early_cost=0.015
late_cost=0.102
outcomes=3

## Equations
observed_posterior=normalize(belief*likelihood)
predictive_belief=transition*observed_posterior
conditional_risk=minimum(skip_entropy,late_cost+expected_terminal_entropy)
initial_risk=minimum_over_early_choice(early_fee+expected_conditional_risk)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=2

## Footer
The observation laws come from the linked v1 reference. scripts/acquisition.py implements backward induction and exhaustive latent trajectory enumeration. Each cost scale multiplies both fees. No domain outcomes are used in fitting.
