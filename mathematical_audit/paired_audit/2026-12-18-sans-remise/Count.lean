import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith

open Finset
namespace WithoutReplacement
variable {I : Type*} [DecidableEq I]

-- History in reverse chronological order. D is a fixed subset of defects.
inductive Safe (A D : Finset I) : List I → Finset I → Prop
  | start : Safe A D [] A
  | draw {h R i} : Safe A D h R → i ∈ R \ D → Safe A D (i :: h) (R.erase i)

variable {A D R : Finset I} {h : List I}

theorem counts (init : D ⊆ A) (s : Safe A D h R) :
    D ⊆ R ∧ R.card + h.length = A.card := by
  induction s with
  | start => exact ⟨init, by simp⟩
  | @draw h R i _ ok ih =>
    obtain ⟨mem, good⟩ := mem_sdiff.mp ok
    constructor
    · intro j hj
      exact mem_erase.mpr ⟨fun eq => good (eq ▸ hj), ih.1 hj⟩
    · rw [List.length_cons, card_erase_of_mem mem]
      have := card_pos.mpr ⟨i, mem⟩
      omega

theorem limit (init : D ⊆ A) (s : Safe A D h R) :
    h.length + D.card ≤ A.card := by
  obtain ⟨sub, size⟩ := counts init s
  have := card_le_card sub
  omega

noncomputable def residual (p : List I → Finset I → I → ℝ) (D : Finset I) :
    ℕ → List I → Finset I → ℝ
  | 0, _, _ => 1
  | k+1, h, R => ∑ i ∈ R \ D, p h R i * residual p D k (i :: h) (R.erase i)

theorem cutoff (p : List I → Finset I → I → ℝ) (init : D ⊆ A)
    (k : ℕ) (s : Safe A D h R) (past : A.card < h.length + k + D.card) :
    residual p D k h R = 0 := by
  induction k generalizing h R with
  | zero => have := limit init s; omega
  | succ k ih =>
    rw [residual]
    apply sum_eq_zero
    intro i hi
    rw [ih (s.draw hi) (by rw [List.length_cons]; omega), mul_zero]

#print axioms counts
#print axioms limit
#print axioms cutoff

-- N counts remaining pairs, k counts remaining draws.
noncomputable def budget (e : ℝ) (b : ℕ) : ℕ → ℕ → ℝ
  | 0, _ => 1
  | k+1, n => (1 - (b : ℝ) * (e / n)) * budget e b k (n-1)

variable (p : List I → Finset I → I → ℝ) (e : ℝ)

structure Policy (A D : Finset I) : Prop where
  positive : ∀ {h R}, Safe A D h R → ∀ i ∈ R, 0 ≤ p h R i
  mass : ∀ {h R}, Safe A D h R → 0 < R.card → ∑ i ∈ R, p h R i = 1
  floor : ∀ {h R}, Safe A D h R → ∀ i ∈ R, e / R.card ≤ p h R i

theorem product_bound (init : D ⊆ A) (law : Policy p e A D)
    (k : ℕ) (s : Safe A D h R) (room : k + D.card ≤ R.card) :
    0 ≤ residual p D k h R ∧ residual p D k h R ≤ budget e D.card k R.card := by
  induction k generalizing h R with
  | zero => simp [residual, budget]
  | succ k ih =>
    have sub := (counts init s).1
    have child : ∀ i ∈ R \ D, 0 ≤ residual p D k (i :: h) (R.erase i) ∧
        residual p D k (i :: h) (R.erase i) ≤ budget e D.card k (R.card-1) := by
      intro i hi
      have size := card_erase_of_mem (mem_sdiff.mp hi).1
      rw [← size]
      exact ih (s.draw hi) (by omega)
    have pos : ∀ i ∈ R \ D, 0 ≤ p h R i :=
      fun i hi => law.positive s i (mem_sdiff.mp hi).1
    have ne : 0 < (R \ D).card := by rw [card_sdiff sub]; omega
    obtain ⟨j,hj⟩ := card_pos.mp ne
    have tailpos := (child j hj).1.trans (child j hj).2
    have det : (D.card : ℝ) * (e / R.card) ≤ ∑ i ∈ D, p h R i := by
      have low : ∀ i ∈ D, e / R.card ≤ p h R i := fun i hi => law.floor s i (sub hi)
      simpa using (sum_le_sum low : ∑ _i ∈ D, e / R.card ≤ ∑ i ∈ D, p h R i)
    have rem : ∑ i ∈ R \ D, p h R i ≤ 1 - D.card * (e / R.card) := by
      have total := sum_sdiff (f := p h R) sub
      rw [law.mass s (by omega)] at total
      linarith
    rw [residual, budget]
    constructor
    · exact sum_nonneg fun i hi => mul_nonneg (pos i hi) (child i hi).1
    · calc
        _ ≤ ∑ i ∈ R \ D, p h R i * budget e D.card k (R.card-1) :=
          sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (child i hi).2 (pos i hi)
        _ ≤ _ := by
          rw [← sum_mul]
          exact mul_le_mul_of_nonneg_right rem tailpos

#print axioms product_bound
end WithoutReplacement
