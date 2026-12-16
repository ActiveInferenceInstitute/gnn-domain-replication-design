# Priced and delayed overlap audits

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Priced and delayed overlap audits

## ModelAnnotation
When is an overlap audit worth buying before selecting a replication source? Evaluate the net expected value of access to an audit-conditioned replication source. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
cohort_overlap[1,type=float]
funding_reports[1,type=float]
deployment_choice[1,type=float]
outcome[1,type=float]

## Connections
cohort_overlap>funding_reports
funding_reports>deployment_choice
deployment_choice>outcome
cohort_overlap>outcome

## InitialParameterization
overlap_prevalence=0.5
audit_price=0.005
audit_delay=1
deadline=3
shock=0.32
historical_signal=0.18
reuse_signal=0.12
fresh_signal=0.2
reuse_price=0.02
fresh_price=0.13
deployment_threshold=0.4

## Equations
funding_reports=observe(cohort_overlap)
deployment_choice=decide(funding_reports)
outcome=score(cohort_overlap,deployment_choice)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
cohort_overlap=HiddenState
funding_reports=Observation
deployment_choice=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
