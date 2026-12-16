# Registry-aware multisite replication

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Registry-aware multisite replication

## ModelAnnotation
Does modeling the disclosure pattern of registered sites improve generalization decisions? Treat missing reports as observations using calibrated site-specific disclosure rates. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
population_effect[1,type=float]
site_disclosures[1,type=float]
population_deployment[1,type=float]
outcome[1,type=float]

## Connections
population_effect>site_disclosures
site_disclosures>population_deployment
population_deployment>outcome
population_effect>outcome

## InitialParameterization
sites=14
signal=0.22
heterogeneity=0.28
publish_positive=0.9
publish_negative=0.3
policy_publish_negative=0.3
negative_report_gap=0.1
deployment_threshold=0.15

## Equations
site_disclosures=observe(population_effect)
population_deployment=decide(site_disclosures)
outcome=score(population_effect,population_deployment)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
population_effect=HiddenState
site_disclosures=Observation
population_deployment=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
