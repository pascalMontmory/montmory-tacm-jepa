import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring

open Finset
namespace LatentSignal
-- u includes the label product, v is the nuisance-only kernel.
-- The two sums index independent signal pairs and nuisance pairs.
theorem product_kernel {S T : Type*} [Fintype S] [Fintype T]
    (p u : S → ℝ) (q v : T → ℝ) :
    (∑ i, ∑ j, (p i * q j) * (u i * v j)) =
      (∑ i, p i * u i) * (∑ j, q j * v j) := by
  rw [Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro j _
  ring

-- Normalizing cancels a common nuisance factor, not arbitrary row distortion.
theorem common_factor (signal mass factor : ℝ) (h : factor ≠ 0) :
    (signal * factor) / (mass * factor) = signal / mass := by
  exact mul_div_mul_right _ _ h

theorem finite_attenuation (signal : ℝ) :
    signal * ((1:ℝ)/3)^14 = signal/4782969 := by
  ring

#print axioms product_kernel
#print axioms common_factor
#print axioms finite_attenuation
end LatentSignal
