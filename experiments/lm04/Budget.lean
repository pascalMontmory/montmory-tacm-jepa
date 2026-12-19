import PRNG.Allocation
import Mathlib.Tactic.IntervalCases

open scoped BigOperators
open PRNG.Allocation

-- q i is one quarter of the standard deviation in stratum i.
-- For positive integer quotas this continuous bound remains valid.
theorem quota_bound (q : Fin 4 → ℝ) (n : Fin 4 → ℕ)
    (hp : ∀ i, 0 < n i) (hb : ∑ i, n i = 12) :
    (∑ i, q i)^2 / 12 ≤ ∑ i, (q i)^2 / (n i : ℝ) := by
  have hn : ∀ i, 0 < (n i : ℝ) := by
    intro i
    exact_mod_cast hp i
  have ht : ∑ i, (1:ℝ)^2 * (n i : ℝ) = 12 := by
    simp only [one_pow, one_mul]
    exact_mod_cast hb
  simpa using allocation_minimum_bound q (fun _ => 1)
    (fun i => (n i : ℝ)) hn 12 (by norm_num) ht

-- Taking a weighted average over n samples restores each stratum's mass.
theorem stratum_mass (n : ℕ) (hn : 0 < n) :
    (n : ℝ) * (1 / (4 * (n : ℝ))) = 1 / 4 := by
  have h : (n : ℝ) ≠ 0 := by exact_mod_cast (ne_of_gt hn)
  field_simp [h]
  ring

theorem pilot_paid :
    (100 + 494) * 12 * 64 + 4 * 18 * 64 = 600 * 12 * 64 ∧
    4 * (600 * 12 * 64) = 3 * (600 * 16 * 64) := by decide

#print axioms quota_bound
#print axioms stratum_mass
#print axioms pilot_paid

-- A price per extra window gives a certificate for all feasible rivals.
-- For each group check the supporting line on counts 1 through 9.
theorem integer_certificate (v : Fin 4 → ℝ) (n m : Fin 4 → ℕ) (price : ℝ)
    (budget : ∑ i, n i = ∑ i, m i)
    (range_m : ∀ i, 1 ≤ m i ∧ m i ≤ 9)
    (line : ∀ i, ∀ k : ℕ, 1 ≤ k → k ≤ 9 →
      v i / n i + price * (n i : ℝ) ≤ v i / k + price * (k : ℝ)) :
    ∑ i, v i / (n i : ℝ) ≤ ∑ i, v i / (m i : ℝ) := by
  have bound := Finset.sum_le_sum (s := Finset.univ)
    (fun i _ => line i (m i) (range_m i).1 (range_m i).2)
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib,
      ← Finset.mul_sum, ← Finset.mul_sum, ← Nat.cast_sum, ← Nat.cast_sum, budget] at bound
  exact le_of_add_le_add_right bound

#print axioms integer_certificate

-- If every variance lies between a and 2a, p = a/6 supports n=3.
theorem equal_optimal (v : Fin 4 → ℝ) (a : ℝ)
    (spread : ∀ i, a ≤ v i ∧ v i ≤ 2*a)
    (m : Fin 4 → ℕ) (budget : ∑ i, m i = 12)
    (bounds : ∀ i, 1 ≤ m i ∧ m i ≤ 9) :
    ∑ i, v i / ((3 : ℕ) : ℝ) ≤ ∑ i, v i / (m i : ℝ) := by
  apply integer_certificate v (fun _ => 3) m (a/6) _ bounds
  · intro i k lk uk
    obtain ⟨hl, hu⟩ := spread i
    interval_cases k <;> norm_num <;> linarith
  · rw [budget]
    simp

theorem transfer_improves_iff (low high : ℝ) :
    low / 2 + high / 4 < low / 3 + high / 3 ↔ 2 * low < high := by
  constructor <;> intro h <;> linarith

#print axioms equal_optimal
#print axioms transfer_improves_iff
