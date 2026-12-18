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

namespace WithoutReplacement
open Finset
variable {e : ℝ} {b d n k : ℕ}

theorem compare_budget (lo : 0 ≤ e) (hi : e ≤ 1) (bd : b ≤ d)
    (room : k + d ≤ n) :
    0 ≤ budget e d k n ∧ budget e d k n ≤ budget e b k n := by
  induction k generalizing n with
  | zero => simp [budget]
  | succ k ih =>
    obtain ⟨pos, mono⟩ := ih (n := n-1) (by omega)
    have hn : (0 : ℝ) < n := by exact_mod_cast (show 0 < n by omega)
    have dn : (d : ℝ) ≤ n := by exact_mod_cast (show d ≤ n by omega)
    have unit : (d : ℝ) * (e / n) ≤ 1 := by
      rw [← mul_div_assoc, div_le_iff hn, one_mul]
      exact (mul_le_of_le_one_right (Nat.cast_nonneg d) hi).trans dn
    have nonneg := sub_nonneg.mpr unit
    have step : 1 - (d : ℝ) * (e / n) ≤ 1 - (b : ℝ) * (e / n) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_right (by exact_mod_cast bd)
        (div_nonneg lo hn.le)) _
    rw [budget, budget]
    exact ⟨mul_nonneg nonneg pos, mul_le_mul step mono pos (nonneg.trans step)⟩

variable {I : Type*} [DecidableEq I] {A D R : Finset I} {h : List I}
    {p : List I → Finset I → I → ℝ}

theorem lower_bound (init : D ⊆ A) (law : Policy p e A D)
    (lo : 0 ≤ e) (hi : e ≤ 1) (cert : b ≤ D.card)
    (s : Safe A D h R) (k : ℕ) :
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + b ≤ R.card then budget e b k R.card else 0 := by
  by_cases room : k + D.card ≤ R.card
  · rw [if_pos (by omega)]
    obtain ⟨pos, upper⟩ := product_bound p e init law k s room
    exact ⟨pos, upper.trans (compare_budget lo hi cert room).2⟩
  · have size := (counts init s).2
    rw [cutoff p init k s (by omega)]
    refine ⟨le_rfl, ?_⟩
    split
    · exact (compare_budget lo hi (le_refl b) (by assumption : k + b ≤ R.card)).1
    · exact le_rfl

#print axioms compare_budget
#print axioms lower_bound
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D R : Finset I} {h : List I}
    {p : List I → Finset I → I → ℝ} {e : ℝ}

-- A block may also fail the background test with zero directional failures.
theorem from_cells (init : D ⊆ A) (law : Policy p e A D)
    (lo : 0 ≤ e) (hi : e ≤ 1) (c : I → ℕ)
    (cap : ∀ i ∈ A, c i ≤ 4) (cover : ∀ i ∈ A, i ∉ D → c i = 0)
    (m : ℕ) (known : m ≤ ∑ i ∈ A, c i) (s : Safe A D h R) (k : ℕ) :
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + (m+3)/4 ≤ R.card then budget e ((m+3)/4) k R.card else 0 := by
  have empty : ∑ i ∈ A \ D, c i = 0 := by
    apply sum_eq_zero
    intro i hi'
    exact cover i (mem_sdiff.mp hi').1 (mem_sdiff.mp hi').2
  have total := sum_sdiff (f := c) init
  rw [empty, zero_add] at total
  have upper : ∑ i ∈ D, c i ≤ D.card * 4 := by
    simpa using (sum_le_sum (s := D) (f := c) (g := fun _ => 4)
      (fun i hi' => cap i (init hi')))
  rw [← total] at known
  exact lower_bound init law lo hi (by omega : (m+3)/4 ≤ D.card) s k

#print axioms from_cells
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D : Finset I}

def multiplicity (a b : ℕ) (R : Finset I) (j i : I) :=
  a + if i = j then (b-a)*R.card else 0

theorem total_tickets {a b : ℕ} (ab : a ≤ b) {R : Finset I} {j : I}
    (mem : j ∈ R) :
    ∑ i ∈ R, multiplicity a b R j i = b * R.card := by
  simp [multiplicity, sum_add_distrib, mem]
  rw [mul_comm R.card, ← add_mul, Nat.add_sub_of_le ab]

noncomputable def tickets (a b : ℕ) (pick : List I → Finset I → I)
    (h : List I) (R : Finset I) (i : I) : ℝ :=
  (multiplicity a b R (pick h R) i : ℝ) / ((b : ℝ) * R.card)

theorem ticket_policy {a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (pick : List I → Finset I → I)
    (valid : ∀ {h R}, Safe A D h R → 0 < R.card → pick h R ∈ R) :
    Policy (tickets a b pick) ((a : ℝ) / b) A D where
  positive := by
    intro h R _ i _
    unfold tickets
    positivity
  mass := by
    intro h R s hr
    unfold tickets
    rw [← sum_div, ← Nat.cast_sum, total_tickets ab (valid s hr), Nat.cast_mul]
    exact div_self (by positivity)
  floor := by
    intro h R _ i _
    unfold tickets
    rw [div_div]
    unfold multiplicity
    exact div_le_div_of_nonneg_right (by exact_mod_cast
      (Nat.le_add_right a (if i = pick h R then (b-a)*R.card else 0))) (by positivity)

#print axioms total_tickets
#print axioms ticket_policy
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D : Finset I}

-- Any enumeration of the remainder and any history score.
noncomputable def selectIndex (fallback : I) (score : List I → ℕ)
    (order : Finset I → List I) (h : List I) (R : Finset I) : I :=
  if hn : 0 < (order R).length then
    (order R).get ⟨score h % (order R).length, Nat.mod_lt _ hn⟩
  else fallback

theorem indexed_policy {a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I) (score : List I → ℕ) (order : Finset I → List I)
    (size : ∀ R, (order R).length = R.card)
    (inside : ∀ R, ∀ i ∈ order R, i ∈ R) :
    Policy (tickets a b (selectIndex fallback score order)) ((a : ℝ) / b) A D := by
  apply ticket_policy ab pos
  intro h R _ hr
  have hn : 0 < (order R).length := by rwa [size]
  unfold selectIndex
  rw [dif_pos hn]
  exact inside R _ (List.get_mem _ _ _)

#print axioms indexed_policy
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D R : Finset I} {h : List I}

theorem indexed_bound {a b B : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I) (score : List I → ℕ) (order : Finset I → List I)
    (size : ∀ S, (order S).length = S.card)
    (inside : ∀ S, ∀ i ∈ order S, i ∈ S)
    (init : D ⊆ A) (known : B ≤ D.card) (s : Safe A D h R) (k : ℕ) :
    let p := tickets a b (selectIndex fallback score order)
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + B ≤ R.card then budget ((a : ℝ) / b) B k R.card else 0 := by
  exact lower_bound init (indexed_policy ab pos fallback score order size inside)
    (by positivity) ((div_le_one (by positivity : (0 : ℝ) < b)).mpr (by exact_mod_cast ab))
    known s k

#print axioms indexed_bound
end WithoutReplacement
