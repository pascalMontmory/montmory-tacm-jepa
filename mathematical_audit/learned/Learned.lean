import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

namespace LearnedAudit
noncomputable section
open Real

-- AB-16. Scaling the prediction and its target together shrinks raw MSE.
theorem scale_error (a p y : ℝ) :
    (a*p - a*y)^2 = a^2*(p-y)^2 := by ring

theorem scaled_mse {n : ℕ} (a : ℝ) (p y : Fin n → ℝ) :
    (∑ i, (a*p i - a*y i)^2) / n = a^2*((∑ i, (p i-y i)^2) / n) := by
  simp only [scale_error, ← Finset.mul_sum, mul_div_assoc]

-- AB-17. Conditional accuracy for any decision with current-bit fidelity f
-- under an independent 10% flip.
theorem future_accuracy (f : ℝ) :
    f*(9/10)+(1-f)*(1/10) = 1/10 + 4/5*f := by ring

theorem ceiling (f : ℝ) (hf : f ≤ 1) :
    1/10 + 4/5*f ≤ 9/10 ∧ (1/10 + 4/5*f = 9/10 ↔ f = 1) := by
  constructor
  · linarith
  · constructor <;> intro h <;> linarith

-- AB-18. Compensating one scalar channel preserves the downstream observation.
theorem compensate (e b : ℝ) (he : e ≠ 0) : (e*b)/e = b := by
  field_simp

-- With bounded additive noise, opposite bits may have the very same readout.
theorem overlap (e radius : ℝ) (he : 0 < e) (hr : e ≤ radius) :
    ∃ u v : ℝ, |u| ≤ radius ∧ |v| ≤ radius ∧ e*1+u=e*(-1)+v := by
  refine ⟨-e,e,?_,?_,?_⟩
  · rw [abs_neg,abs_of_pos he]
    exact hr
  · rw [abs_of_pos he]
    exact hr
  · ring

-- AB-19. q_i is the probability assigned to the observed binary label.
def gate (loss threshold : ℝ) := (1/4:ℝ)*max 0 (loss-threshold)

theorem inactive (loss threshold : ℝ) : gate loss threshold = 0 ↔ loss ≤ threshold := by
  simp [gate, max_eq_left_iff, sub_nonpos]

theorem errors_cost (p : ℝ) (hp : 0 < p) (hu : p ≤ 1) :
    (if p ≤ 1/2 then Real.log 2 else 0) ≤ - Real.log p := by
  split
  next h =>
    have hh := Real.log_le_log hp h
    rw [one_div, Real.log_inv] at hh
    linarith
  next => exact neg_nonneg.mpr (Real.log_nonpos hp.le hu)

theorem bank_bound {n : ℕ} (p : Fin n → ℝ)
    (lo : ∀ i, 0 < p i) (hi : ∀ i, p i ≤ 1) (threshold : ℝ)
    (off : gate (∑ i, - Real.log (p i)) (n*threshold) = 0) :
    (∑ i, if p i ≤ 1/2 then Real.log 2 else 0) ≤ n*threshold := by
  exact le_trans (Finset.sum_le_sum fun i _ => errors_cost (p i) (lo i) (hi i))
    ((inactive _ _).mp off)

-- Four mistakes among ten. All probabilities strictly between zero and one.
def entropy := -(9/10:ℝ)*Real.log (9/10) - (1/10:ℝ)*Real.log (1/10)

theorem below_entropy :
    -(4/10:ℝ)*Real.log (49/100) - (6/10:ℝ)*Real.log (99/100) < entropy := by
  have cmp : (9/10:ℝ)^9 * (1/10) < (49/100:ℝ)^4 * (99/100)^6 := by norm_num
  have h := Real.log_lt_log (by norm_num) cmp
  rw [Real.log_mul (by norm_num) (by norm_num),
      Real.log_mul (by norm_num) (by norm_num),
      Real.log_pow, Real.log_pow, Real.log_pow] at h
  norm_num only [Nat.cast_ofNat] at h
  unfold entropy
  linarith

theorem false_comfort :
    gate (-(4/10:ℝ)*Real.log (49/100) - (6/10:ℝ)*Real.log (99/100)) entropy = 0 :=
  (inactive _ _).mpr below_entropy.le

-- 6/16 or 24/64 incorrect labels have an even smaller mean loss.
theorem pilot_budgets :
    gate (-(6/16:ℝ)*Real.log (49/100) - (10/16:ℝ)*Real.log (99/100)) entropy = 0 ∧
    gate (-(24/64:ℝ)*Real.log (49/100) - (40/64:ℝ)*Real.log (99/100)) entropy = 0 := by
  have cmp : Real.log (49/100) < Real.log (99/100) :=
    Real.log_lt_log (by norm_num) (by norm_num)
  constructor <;> apply (inactive _ _).mpr <;> linarith [below_entropy]

end
end LearnedAudit
