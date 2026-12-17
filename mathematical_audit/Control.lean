import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring

open scoped BigOperators
namespace TacmJepa
-- The projection of the batch mean has known second moment c under isotropy.
theorem centered_projection {ι : Type*} [Fintype ι] (p s m : ι → ℝ)
    (b c : ℝ) (mass : ∑ i, p i = 1) (iso : ∑ i, p i * m i ^ 2 = c) :
    ∑ i, p i * (s i - b * (m i ^ 2 - c)) = ∑ i, p i * s i := by
  calc
    _ = ∑ i, (p i * s i - b * (p i * m i ^ 2) + b * c * p i) := by
      apply Finset.sum_congr rfl
      intro i _
      ring
    _ = _ := by
      rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
          ← Finset.mul_sum, iso, mass]
      ring

noncomputable def bridge (q k e : ℝ) :=
  max 0 (Real.log (q + e) - Real.log (k + e)) ^ 2

theorem inactive (q k e : ℝ) (hq : 0 ≤ q) (hk : q ≤ k) (he : 0 < e) :
    bridge q k e = 0 := by
  have h := Real.log_le_log (add_pos_of_nonneg_of_pos hq he) (add_le_add_right hk e)
  simp [bridge, max_eq_left (sub_nonpos.mpr h)]

#print axioms centered_projection
#print axioms inactive
end TacmJepa
