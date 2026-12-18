import Mathlib.Tactic.NormNum
import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith

open Finset
open Classical
namespace PairedAudit
-- A signed scalar output must clear both command margins.
def passes (p m threshold : ℝ) : Prop := threshold ≤ p ∧ m ≤ -threshold

theorem separation (p m threshold : ℝ) (h : passes p m threshold) :
    2 * threshold ≤ p - m := by
  rcases h with ⟨hp,hm⟩
  linarith

theorem collision_fails {X : Type*} (decode : X → ℝ) (x y : X)
    (same : x = y) (t : ℝ) (pos : 0 < t) : ¬ passes (decode x) (decode y) t := by
  intro h
  have sep := separation _ _ _ h
  rw [same] at sep
  linarith

theorem opposite_is_insufficient : (-1 : ℝ) * 1 < 0 ∧ ¬ passes (-1) 1 1 := by
  unfold passes
  norm_num

variable {S I : Type*} [Fintype I]
-- State includes the complete history if needed. Index n counts down.
variable (p : ℕ → S → I → ℝ) (step : ℕ → S → I → S)
variable (bad : ℕ → S → Finset I)
noncomputable def miss : ℕ → S → ℝ
  | 0, _ => 1
  | n+1, s => ∑ i ∈ (bad n s)ᶜ, p n s i * miss n (step n s i)

noncomputable def bound (floor : ℕ → ℝ) : ℕ → ℝ
  | 0 => 1
  | n+1 => (1 - floor n) * bound floor n

theorem nonneg_bound (f : ℕ → ℝ) (h : ∀ n, f n ≤ 1) (n : ℕ) :
    0 ≤ bound f n := by
  induction n with
  | zero => simp [bound]
  | succ n ih => exact mul_nonneg (sub_nonneg.mpr (h n)) ih

theorem adaptive_miss (f : ℕ → ℝ) (hf : ∀ n, f n ≤ 1)
    (hp : ∀ n s i, 0 ≤ p n s i) (mass : ∀ n s, ∑ i, p n s i = 1)
    (detect : ∀ n s, f n ≤ ∑ i ∈ bad n s, p n s i) (n : ℕ) (s : S) :
    miss p step bad n s ≤ bound f n := by
  induction n generalizing s with
  | zero => simp [miss,bound]
  | succ n ih =>
    have rem : ∑ i ∈ (bad n s)ᶜ, p n s i ≤ 1 - f n := by
      have h := Finset.sum_add_sum_compl (bad n s) (p n s)
      rw [mass] at h
      linarith [detect n s]
    rw [miss, bound]
    calc
      _ ≤ ∑ i ∈ (bad n s)ᶜ, p n s i * bound f n :=
        Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (ih _) (hp n s i)
      _ ≤ _ := by
        rw [← Finset.sum_mul]
        exact mul_le_mul_of_nonneg_right rem (nonneg_bound f hf n)

theorem exploration_floor (B : Finset I) (q : I → ℝ) (a : ℝ)
    (h : ∀ i ∈ B, a ≤ q i) : (B.card : ℝ) * a ≤ ∑ i ∈ B, q i := by
  simpa using (Finset.sum_le_sum h : ∑ _i ∈ B, a ≤ ∑ i ∈ B, q i)

#print axioms collision_fails
#print axioms opposite_is_insufficient
#print axioms adaptive_miss
#print axioms exploration_floor
end PairedAudit
#print axioms PairedAudit.separation
