import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

namespace WorldAB
-- Scalar form after using conditional mean prediction and unit variance.
noncomputable def risk (r d : ℝ) := (r + d^2)/(1+d^2)
theorem gap (r d : ℝ) :
    risk r d - r = (1-r)*d^2/(1+d^2) := by
  unfold risk
  field_simp
  ring

theorem small_gap (r d : ℝ) (hr : 0 ≤ r) (hu : r < 1) (hd : 0 < d) :
    0 < risk r d - r ∧ risk r d - r ≤ d^2 := by
  rw [gap]
  have h : 0 < 1+d^2 := by nlinarith [sq_nonneg d]
  constructor
  · exact div_pos (mul_pos (sub_pos.mpr hu) (pow_pos hd 2)) h
  · rw [div_le_iff h]
    nlinarith [mul_nonneg hr (sq_nonneg d), sq_nonneg (d^2)]

def bit (s : Bool) : ℝ := if s then 1 else -1
noncomputable def code (a b : Bool) (d : ℝ) := bit a + d * bit b
-- Noise of magnitude d can erase the second bit before normalization.
theorem collision (a : Bool) (d : ℝ) :
    code a true d - d = code a false d + d := by
  simp [code,bit]

theorem injective (d : ℝ) (pos : 0 < d) (lt : d < 1) (a b c e : Bool)
    (same : code a b d = code c e d) : a = c ∧ b = e := by
  cases a <;> cases b <;> cases c <;> cases e <;>
    norm_num [code,bit] at * <;> linarith

-- One fair persistent mask, paired with a global inversion of the entire bit path.
theorem hidden_path {T : Type*} (b : T → Bool) (mask : Bool) :
    (fun t => xor mask (b t)) = (fun t => xor (!mask) (!(b t))) := by
  funext t
  cases mask <;> cases b t <;> rfl

#print axioms gap
#print axioms small_gap
#print axioms collision
#print axioms injective
#print axioms hidden_path
end WorldAB

namespace WorldAB
-- Each matched cell contributes an independent two-draw product.
theorem cell_signal (p plus minus : ℝ) (hp : 0 < p) :
    (plus*plus - plus*minus - minus*plus + minus*minus)/p =
    p * ((plus-minus)/p)^2 := by
  field_simp
  ring

theorem signal_cases (p : ℝ) (hp : 0 < p) :
    p * ((p/2-p/2)/p)^2 = 0 ∧
    p * ((9*p/10-p/10)/p)^2 = 16*p/25 := by
  constructor
  · simp
  · field_simp
    ring

#print axioms cell_signal
#print axioms signal_cases
end WorldAB
