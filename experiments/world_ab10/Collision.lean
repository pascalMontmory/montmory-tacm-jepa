import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

open Finset
namespace PassiveAB

-- A common probability space carrying a null and a useful-world transcript.
-- bad denotes the verdict "defect". Shared randomness
-- is included in the transcripts when the audit is randomized.
theorem transfer {Ω X : Type*} [Fintype Ω] (mass : Ω → ℝ)
    (null alt : Ω → X) (collision : Ω → Bool) (bad : X → Bool)
    (α δ : ℝ) (pos : ∀ i, 0 ≤ mass i)
    (same : ∀ i, collision i = false → null i = alt i)
    (risk : ∑ i, (if bad (alt i) then mass i else 0) ≤ α)
    (rare : ∑ i, (if collision i then mass i else 0) ≤ δ) :
    ∑ i, (if bad (null i) then mass i else 0) ≤ α + δ := by
  calc
    _ ≤ ∑ i, ((if bad (alt i) then mass i else 0) +
              (if collision i then mass i else 0)) := by
      apply Finset.sum_le_sum
      intro i _
      cases h : collision i with
      | false => simp [same i h]
      | true =>
        have hi := pos i
        cases bad (null i) <;> cases bad (alt i) <;> simp <;> linarith
    _ ≤ _ := by
      rw [Finset.sum_add_distrib]
      exact add_le_add risk rare

theorem average_risk {F : Type*} [Fintype F] (p r : F → ℝ) (α : ℝ)
    (pos : ∀ f, 0 ≤ p f) (mass : ∑ f, p f = 1) (cap : ∀ f, r f ≤ α) :
    ∑ f, p f * r f ≤ α := by
  calc
    _ ≤ ∑ f, p f * α := Finset.sum_le_sum fun f _ => mul_le_mul_of_nonneg_left (cap f) (pos f)
    _ = _ := by rw [← Finset.sum_mul, mass, one_mul]

theorem numeric_bound : (1:ℝ)/20 + (512*511/2)/2^24 < 578/10000 := by norm_num

theorem paired_probability :
    ((9:ℝ)/10)^2 + (1/10)^2 = 41/50 := by norm_num

#print axioms transfer
#print axioms average_risk
#print axioms numeric_bound
#print axioms paired_probability
end PassiveAB
