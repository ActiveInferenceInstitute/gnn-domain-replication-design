import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationReplicationDesign

theorem audit_deadline (delay duration deadline : ℕ) (late : deadline ≤ delay) (positive : 0 < duration) :
    deadline < delay + duration := by
  omega

#print axioms audit_deadline

theorem random_disclosure (mass rate : ℝ) :
    mass * (1 - rate) + (1 - mass) * (1 - rate) = 1 - rate := by
  ring

#print axioms random_disclosure

end ValidationReplicationDesign
