import PRNG.MomentReduction

open PRNG.FiniteLaw
open scoped BigOperators
noncomputable section
namespace LM15

-- For a single removed channel, the output perturbation is z(x) times a column.
theorem one_channel {A D : Type} [Fintype A] [Fintype D]
    (μ : Law A) (z : A → ℝ) (w : D → ℝ) :
    expectation μ (fun x => ∑ i, (w i * z x)^2) =
      (∑ i, (w i)^2) * (variance μ z + (expectation μ z)^2) := by
  simp only [mul_pow, ← Finset.sum_mul, expectation_smul,
    PRNG.MomentReduction.variance_second_moment, sub_add_cancel]

theorem two_channels (a b : ℝ) : (a+b)^2 = a^2+b^2+2*a*b := by ring

-- Coordinate mask on a fixed dense gradient, without changing the forward path.
theorem frozen_error {A : Type} [Fintype A] (g : A → ℝ) (mask : A → Bool) :
    (∑ i, (g i - (if mask i then 0 else g i))^2) =
      ∑ i, if mask i then (g i)^2 else 0 := by
  apply Finset.sum_congr rfl
  intro i _
  cases mask i <;> simp

-- Every selected block lies below a common threshold and all others above.
-- Subtracting the threshold cancels for any competitor of equal cardinality.
theorem cheapest {A : Type} [Fintype A] (e : A → ℝ) (s t : A → Bool) (c : ℝ)
    (same : (∑ i, if s i then (1:ℝ) else 0) = ∑ i, if t i then (1:ℝ) else 0)
    (inside : ∀ i, s i = true → e i ≤ c) (outside : ∀ i, s i = false → c ≤ e i) :
    (∑ i, if s i then e i else 0) ≤ ∑ i, if t i then e i else 0 := by
  have h : (∑ i, ((if s i then e i else 0) - c*(if s i then 1 else 0))) ≤
      ∑ i, ((if t i then e i else 0) - c*(if t i then 1 else 0)) := by
    apply Finset.sum_le_sum
    intro i _
    cases hs : s i <;> cases t i <;> simp
    · exact outside i hs
    · exact inside i hs
  rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      ← Finset.mul_sum, same] at h
  linarith

#print axioms one_channel
#print axioms two_channels
#print axioms frozen_error
#print axioms cheapest
end LM15
