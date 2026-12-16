# Replication allocation with shared cohorts

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Replication allocation with shared cohorts

## ModelAnnotation
Three binary deployment decisions are associated with continuous effects in a named target setting. The frozen fixture labels the claim axis alpha, beta, gamma, the lab axis lab-a, lab-b, the cohort axis original, archive, new, and the context axis source, target.
The effect units are standardized effect units. Original and archive supply historical evidence, with the first two papers sharing original. At most one prospective study may use new.
The prior has independent normal coordinates: claim mean and variance from the fixture, zero-mean context deviations, zero-mean lab offsets, and zero-mean cohort offsets. Latent variables are static across the budget clock. Each intended study has an independent residual with declared positive variance.
Public observations contain estimate, residual variance, study ID, claim, lab, context and cohort. Exact duplicate IDs contribute once. The agent sees a result after choosing its action.
Costs in budget units are 1 for reanalysis, 3 for new sampling in the source context, 4 for assessing the target context, and 0 for stopping.

## StateSpaceBlock
theta[3,type=float]
delta[3,type=float]
lab[2,type=float]
cohort[3,type=float]
target[3,type=float]
estimate[1,type=float]
residual[1,type=float]
Z[1,3,type=float]
action[1,type=int]
remaining[1,type=int]
deploy[3,type=int]

## Connections
theta>target
delta>target
theta>estimate
delta>estimate
lab>estimate
cohort>estimate
residual>estimate
Z>estimate
action>estimate
action>remaining
estimate>deploy

## InitialParameterization
claim_count=3
lab_count=2
cohort_count=3
context_count=2
budget=6
reanalysis_cost=1
new_sample_cost=3
target_assessment_cost=4
stop_cost=0
deployment_threshold=0.2

## Equations
target[c] = theta[c] + delta[c]
estimate[i] = theta[claim_i] + is_target[i]*delta[claim_i] + lab[lab_i] + Z[i,:]*cohort + residual[i]
covariance = Z*diag(cohort_variance)*transpose(Z) + diag(residual_variance)
remaining_next = remaining - cost[action]
deploy[c] = posterior_mean(target[c]) > deployment_threshold

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=6

## Footer
Clock time advances by the purchased study cost, with a zero-cost terminal stop. The domain implementation conditions a Gaussian model and enumerates feasible subsets for expected terminal deployment value. Its adaptive policy recomputes the best remaining open-loop design after each reveal.
