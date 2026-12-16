import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace PairedReplicationDesign

/-- If waiting through the audit consumes the deadline, a positive-duration replication cannot follow. -/
theorem audit_deadline_excludes_replication
    (deadline delay duration : ℕ) (hdelay : deadline ≤ delay) (hduration : 0 < duration) :
    ¬ duration ≤ deadline - delay := by
  omega

/-- Equal positive and negative disclosure rates make unreported status independent of the binary outcome rate. -/
theorem equal_disclosure_missing (positive disclosure : ℝ) :
    positive * (1 - disclosure) + (1 - positive) * (1 - disclosure) = 1 - disclosure := by
  ring

#print axioms audit_deadline_excludes_replication
#print axioms equal_disclosure_missing

end PairedReplicationDesign
