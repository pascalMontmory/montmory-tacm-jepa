import PRNG.FiniteLaw
import Mathlib.Analysis.SpecialFunctions.Log.Basic

open PRNG.FiniteLaw
open scoped BigOperators

-- Unnormalized mass for each expert on a fixed realized sequence.
noncomputable def evidence (a : Fin 6 → ℝ) : ℝ := ∑ i, a i

theorem predictive_ratio (a s : Fin 6 → ℝ) :
    (∑ i, a i / evidence a * s i) =
    evidence (fun i => a i * s i) / evidence a := by
  unfold evidence
  rw [Finset.sum_div]
  apply Finset.sum_congr rfl
  intro i _
  ring

-- The grid posterior acts as one predictable probability mixture.
theorem effective_weight (μ : Law (Fin 6)) (b : Fin 6 → ℝ) (p q : ℝ) :
    expectation μ (fun i => (1-b i)*p+b i*q) =
      (1-expectation μ b)*p+expectation μ b*q := by
  have h : (fun i => (1-b i)*p+b i*q) = (fun i => p + (q-p)*b i) := by
    funext i
    ring
  rw [h, expectation_add, expectation_const, expectation_smul]
  ring

noncomputable def pathProb (z : ℕ → ℝ) : ℕ → ℝ
  | 0 => 1
  | n+1 => pathProb z n * (z (n+1)/z n)

theorem telescope (z : ℕ → ℝ) (one : z 0 = 1) (pos : ∀ i, 0 < z i) (n : ℕ) :
    pathProb z n = z n := by
  induction n with
  | zero => exact one.symm
  | succ n ih =>
    rw [pathProb, ih, mul_div_cancel₀ _ (pos n).ne']

-- At any horizon each of six constant experts starts with equal mass.
theorem regret (L : Fin 6 → ℝ) (h : ∀ i, 0 < L i) (j : Fin 6) :
    -Real.log (evidence (fun i => L i / 6)) ≤ -Real.log (L j) + Real.log 6 := by
  have lower : L j / 6 ≤ evidence (fun i => L i / 6) :=
    Finset.single_le_sum (f := fun i => L i / 6)
      (fun i _ => div_nonneg (h i).le (by norm_num)) (Finset.mem_univ j)
  have bound := Real.log_le_log (div_pos (h j) (by norm_num : (0:ℝ) < 6)) lower
  rw [Real.log_div (h j).ne' (by norm_num : (6:ℝ) ≠ 0)] at bound
  linarith

#print axioms predictive_ratio
#print axioms effective_weight
#print axioms telescope
#print axioms regret

-- Combine the path identity and the log bound, including the initial
-- normalization of the six experts, for any positive prefix likelihoods.
theorem path_regret (L : ℕ → Fin 6 → ℝ)
    (init : ∀ i, L 0 i = 1) (pos : ∀ n i, 0 < L n i)
    (n : ℕ) (j : Fin 6) :
    -Real.log (pathProb (fun t => evidence (fun i => L t i / 6)) n) ≤
      -Real.log (L n j) + Real.log 6 := by
  have one : evidence (fun i => L 0 i / 6) = 1 := by
    norm_num [evidence, init]
  have hp (t : ℕ) : 0 < evidence (fun i => L t i / 6) := by
    have low : L t j / 6 ≤ evidence (fun i => L t i / 6) :=
      Finset.single_le_sum (f := fun i => L t i / 6)
        (fun i _ => div_nonneg (pos t i).le (by norm_num)) (Finset.mem_univ j)
    exact lt_of_lt_of_le (div_pos (pos t j) (by norm_num)) low
  rw [telescope _ one hp]
  exact regret (L n) (pos n) j

#print axioms path_regret
