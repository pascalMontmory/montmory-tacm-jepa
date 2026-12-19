import PRNG.ConditionalAveraging

open PRNG.FiniteLaw PRNG.ConditionalAveraging PRNG.PredictableControl

-- One gradient coordinate at fixed parameters. For equal strata sampled
-- independently, the within-stratum variance divided by n is the noise
-- of their average. This lemma compares the two variance expressions.
theorem stratified_noise {α β : Type*} [Fintype α] [Fintype β]
    (μ : Law α) (K : α → Law β) (g : α × β → ℝ)
    (n : ℝ) (hn : 0 < n) :
    expectation (joint μ K) g = expectation μ (integrate K g) ∧
    variance (joint μ K) g / n - removedVariance μ K g / n =
      variance μ (integrate K g) / n ∧
    removedVariance μ K g / n ≤ variance (joint μ K) g / n := by
  refine ⟨(mean_preserved μ K g).symm, ?_, ?_⟩
  · rw [variance_decomposition]
    ring
  · rw [variance_decomposition]
    exact div_le_div_of_nonneg_right
      (le_add_of_nonneg_left (variance_nonneg μ _)) hn.le

#print axioms stratified_noise
