import Decoder

open PRNG.FiniteLaw
open scoped BigOperators
noncomputable section
namespace LM11

def ceilingScore {D : Type} [Fintype D] (q lo hi : D → ℝ) : ℝ :=
  (∑ i, q i * (if 0 ≤ q i then hi i else lo i)) / 8

theorem score_le {D : Type} [Fintype D] (q k lo hi : D → ℝ)
    (low : ∀ i, lo i ≤ k i) (high : ∀ i, k i ≤ hi i) :
    LM10.dot q k / 8 ≤ ceilingScore q lo hi := by
  apply div_le_div_of_nonneg_right _ (by norm_num)
  apply Finset.sum_le_sum
  intro i _
  split
  · exact mul_le_mul_of_nonneg_left (high i) (by assumption)
  · exact mul_le_mul_of_nonpos_left (low i) (le_of_not_ge (by assumption))

theorem block_le {D : Type} [Fintype D] {n : ℕ} (q lo hi : D → ℝ)
    (k : Fin n → D → ℝ) (low : ∀ j i, lo i ≤ k j i) (high : ∀ j i, k j i ≤ hi i) :
    (∑ j, Real.exp (LM10.dot q (k j) / 8)) ≤ n * Real.exp (ceilingScore q lo hi) := by
  calc
    _ ≤ ∑ _j : Fin n, Real.exp (ceilingScore q lo hi) :=
      Finset.sum_le_sum fun j _ => Real.exp_le_exp.mpr (score_le q (k j) lo hi (low j) (high j))
    _ = _ := by simp

-- D is the exact discarded weight, Z a lower bound for retained weight R.
theorem mass_le (D U Z R ε : ℝ) (hd : 0 ≤ D) (hz : 0 < Z)
    (hu : D ≤ U) (hr : Z ≤ R) (he : 0 ≤ ε) (he' : ε ≤ 1)
    (gate : (1-ε)*U ≤ ε*Z) : D/(D+R) ≤ ε := by
  apply (div_le_iff (add_pos_of_nonneg_of_pos hd (hz.trans_le hr))).mpr
  have h := (mul_le_mul_of_nonneg_left hu (sub_nonneg.mpr he')).trans
    (gate.trans (mul_le_mul_of_nonneg_left hr he))
  linarith

theorem screen {A : Type} [Fintype A] (full keep lost : Law A)
    (v : A → ℝ) (a b D U Z R ε : ℝ) (hd : 0 ≤ D) (hz : 0 < Z)
    (hu : D ≤ U) (hr : Z ≤ R) (he : 0 ≤ ε) (he' : ε ≤ 1)
    (gate : (1-ε)*U ≤ ε*Z)
    (mix : ∀ i, full.mass i = (1-D/(D+R))*keep.mass i + D/(D+R)*lost.mass i)
    (lo : ∀ i, a ≤ v i) (hi : ∀ i, v i ≤ b) :
    |expectation full v - expectation keep v| ≤ ε*(b-a) := by
  have h := expectation_bounds full v a b lo hi
  have hn := div_nonneg hd (add_nonneg hd (hz.le.trans hr))
  exact (LM10.drop_bound full keep lost v a b _ hn mix lo hi).trans
    (mul_le_mul_of_nonneg_right (mass_le D U Z R ε hd hz hu hr he he' gate)
      (sub_nonneg.mpr (h.1.trans h.2)))

#print axioms score_le
#print axioms block_le
#print axioms mass_le
#print axioms screen
end LM11
