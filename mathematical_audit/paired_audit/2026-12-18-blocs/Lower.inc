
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
