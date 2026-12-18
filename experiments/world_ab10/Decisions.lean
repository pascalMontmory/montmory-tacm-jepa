import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith

open Finset
namespace ABAudit

-- true means reject that family. Abstain on double rejection and double acceptance.
def decision (rejectNull rejectUseful : Bool) : Option Bool :=
  if rejectNull == rejectUseful then none else some rejectNull

theorem wrongSignal (a b : Bool) (h : decision a b = some true) : a = true := by
  cases a <;> cases b <;> simp [decision] at *

theorem wrongDefect (a b : Bool) (h : decision a b = some false) : b = true := by
  cases a <;> cases b <;> simp [decision] at *

-- The universe may include the calibration randomness. Flags are error events
-- for a fixed underlying truth, also on prefixes that would never be inspected.
theorem errorBudget {Ω : Type*} [Fintype Ω] (mass : Ω → ℝ)
    (bad e₁ e₂ e₃ : Ω → Bool) (pos : ∀ x, 0 ≤ mass x)
    (covers : ∀ x, bad x = true → e₁ x = true ∨ e₂ x = true ∨ e₃ x = true)
    (h₁ : ∑ x, (if e₁ x then mass x else 0) ≤ (1:ℝ)/100)
    (h₂ : ∑ x, (if e₂ x then mass x else 0) ≤ (1:ℝ)/100)
    (h₃ : ∑ x, (if e₃ x then mass x else 0) ≤ (3:ℝ)/100) :
    ∑ x, (if bad x then mass x else 0) ≤ (5:ℝ)/100 := by
  calc
    _ ≤ ∑ x, ((if e₁ x then mass x else 0) + (if e₂ x then mass x else 0)
          + (if e₃ x then mass x else 0)) := by
        apply Finset.sum_le_sum
        intro x _
        have hh := covers x
        have hx := pos x
        cases h : bad x <;> cases ha : e₁ x <;> cases hb : e₂ x <;> cases hc : e₃ x <;>
          simp [h,ha,hb,hc] at hh ⊢ <;> linarith
    _ ≤ _ := by
        rw [Finset.sum_add_distrib,Finset.sum_add_distrib]
        linarith

#print axioms wrongSignal
#print axioms wrongDefect
#print axioms errorBudget
end ABAudit
