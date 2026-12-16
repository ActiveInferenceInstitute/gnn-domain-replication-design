import FepSketches.decision_risk
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace SolReplication

/-- Posterior variance from one normal observation with unit prior variance. -/
noncomputable def normalVariance (noise : ℝ) : ℝ :=
  noise / (1 + noise)

/-- Reusing a cohort leaves a strict variance floor. When there are at least
two reports, independent cohort draws give lower variance at matched precision. -/
theorem shared_cohort_floor (c r n : ℝ)
    (hc : 0 < c) (hr : 0 < r) (hn : 1 < n) :
    normalVariance c < normalVariance (c + r / n) ∧
    normalVariance ((c + r) / n) < normalVariance (c + r / n) := by
  have hnPos : 0 < n := by linarith
  have hres : 0 < r / n := div_pos hr hnPos
  have hshared : 0 < c + r / n := add_pos hc hres
  have hfresh : 0 < (c + r) / n := div_pos (add_pos hc hr) hnPos
  have hmono : ∀ a b : ℝ, 0 < a → 0 < b → a < b → normalVariance a < normalVariance b := by
    intro a b ha hb hab
    unfold normalVariance
    apply (div_lt_div_iff₀ (by positivity : 0 < 1 + a)
      (by positivity : 0 < 1 + b)).2
    nlinarith
  constructor
  · exact hmono c (c + r / n) hc hshared (by linarith)
  · apply hmono ((c + r) / n) (c + r / n) hfresh hshared
    apply (div_lt_iff₀ hnPos).2
    rw [add_mul, div_mul_cancel₀ r hnPos.ne']
    nlinarith [mul_pos hc (show 0 < n - 1 by linarith)]

open FEP FEP.FiniteInformation
open scoped BigOperators

/-- A deterministic copy of every published report carries exactly the
information of the original report, including when some reports have zero mass. -/
theorem duplicate_report_information {Claim Report : Type*} [Fintype Claim]
    [Fintype Report] [DecidableEq Report] [MeasurableSpace Claim] [MeasurableSpace Report]
    [DiscreteMeasurableSpace Claim] [DiscreteMeasurableSpace Report] (prior : FiniteLaw Claim)
    (measurement : FiniteKernel Claim Report) :
    mutualInformation ((FiniteKernel.comp
      (FiniteKernel.deterministic fun report => (report, report)) measurement).joint prior) =
      mutualInformation (measurement.joint prior) := by
  let copy : FiniteKernel Report (Report × Report) :=
    FiniteKernel.deterministic fun report => (report, report)
  let first : FiniteKernel (Report × Report) Report := FiniteKernel.deterministic Prod.fst
  have dropsCopy : FiniteKernel.comp first copy = FiniteKernel.identity := by
    apply FiniteKernel.ext_mass
    funext x z
    change (∑ y : Report × Report, (if y = (x, x) then (1 : ℝ) else 0) *
      (if z = y.1 then 1 else 0)) = (if z = x then 1 else 0)
    rw [Finset.sum_eq_single (x, x)]
    · simp
    · intro y _ unequal
      simp [unequal]
    · simp
  change mutualInformation ((FiniteKernel.comp copy measurement).joint prior) = _
  apply le_antisymm
  · exact FEP.DecisionRisk.finiteMutualInformation_mono_under_observationGarbling
      prior measurement copy
  · have restore := FEP.DecisionRisk.finiteMutualInformation_mono_under_observationGarbling
      prior (FiniteKernel.comp copy measurement) first
    rwa [FiniteKernel.comp_assoc, dropsCopy, FiniteKernel.comp_identity_left] at restore

#print axioms duplicate_report_information
#print axioms shared_cohort_floor

/-- Perfectly balanced positive and negative cohort shocks preserve the marginal
report probability at every overlap loading. The two conditional reports are
independent given the latent shock. -/
theorem symmetric_shock_marginal_and_covariance (base loading overlap : ℝ) :
    ((base + overlap * loading) + (base - overlap * loading)) / 2 = base ∧
    ((base + loading) * (base + overlap * loading) +
      (base - loading) * (base - overlap * loading)) / 2 - base ^ 2 =
      overlap * loading ^ 2 := by
  constructor <;> ring

/-- Choosing a feasible continuation after a binary report weakly dominates
committing to one continuation on both branches, for identical costs and payoff. -/
theorem contingent_choice_dominates_fixed (p a₀ a₁ b₀ b₁ : ℝ)
    (hp : 0 ≤ p) (hq : p ≤ 1) :
    max (p * a₀ + (1 - p) * a₁) (p * b₀ + (1 - p) * b₁) ≤
      p * max a₀ b₀ + (1 - p) * max a₁ b₁ := by
  apply max_le
  · exact add_le_add (mul_le_mul_of_nonneg_left (le_max_left _ _) hp)
      (mul_le_mul_of_nonneg_left (le_max_left _ _) (sub_nonneg.mpr hq))
  · exact add_le_add (mul_le_mul_of_nonneg_left (le_max_right _ _) hp)
      (mul_le_mul_of_nonneg_left (le_max_right _ _) (sub_nonneg.mpr hq))

#print axioms symmetric_shock_marginal_and_covariance
#print axioms contingent_choice_dominates_fixed

end SolReplication
