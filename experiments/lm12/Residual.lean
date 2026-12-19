import Screen
import Mathlib.Data.Real.Sqrt

open PRNG.FiniteLaw
open scoped BigOperators
noncomputable section
namespace LM12

variable {I J A : Type} [Fintype I] [Fintype J] [Fintype A]

def lengthR (u : I → ℝ) : ℝ := Real.sqrt (∑ i, u i ^ 2)
def cap (base : ℝ) (u v : I → ℝ) : ℝ :=
  (base + lengthR u * lengthR v) / 8

-- base holds the mean contribution and the retained coordinates.
theorem score_bound (s base : ℝ) (u v : I → ℝ)
    (splitScore : s = (base + LM10.dot u v) / 8) :
    s ≤ cap base u v := by
  rw [splitScore]
  exact div_le_div_of_nonneg_right
    (add_le_add_left (Real.sum_mul_le_sqrt_mul_sqrt Finset.univ u v) _)
    (by norm_num)

-- J indexes exactly the removed positions, across all selected blocks.
theorem removed_le (s base : J → ℝ) (u : I → ℝ) (v : J → I → ℝ)
    (splitScore : ∀ j, s j = (base j + LM10.dot u (v j)) / 8) :
    (∑ j, Real.exp (s j)) ≤ ∑ j, Real.exp (cap (base j) u (v j)) :=
  Finset.sum_le_sum fun j _ =>
    Real.exp_le_exp.mpr (score_bound _ _ _ _ (splitScore j))

theorem residual_screen (s base : J → ℝ) (u : I → ℝ) (v : J → I → ℝ)
    (splitScore : ∀ j, s j = (base j + LM10.dot u (v j)) / 8)
    (full keep lost : Law A) (f : A → ℝ) (a b Z R ε : ℝ)
    (hz : 0 < Z) (hr : Z ≤ R) (he : 0 ≤ ε) (he' : ε ≤ 1)
    (gate : (1-ε)*(∑ j, Real.exp (cap (base j) u (v j))) ≤ ε*Z)
    (mix : ∀ i, full.mass i =
      (1-(∑ j, Real.exp (s j))/((∑ j, Real.exp (s j))+R))*keep.mass i +
      (∑ j, Real.exp (s j))/((∑ j, Real.exp (s j))+R)*lost.mass i)
    (lo : ∀ i, a ≤ f i) (hi : ∀ i, f i ≤ b) :
    |expectation full f - expectation keep f| ≤ ε*(b-a) :=
  LM11.screen full keep lost f a b _ _ Z R ε
    (Finset.sum_nonneg fun _ _ => (Real.exp_pos _).le) hz
    (removed_le s base u v splitScore) hr he he' gate mix lo hi

#print axioms score_bound
#print axioms removed_le
#print axioms residual_screen
end LM12
