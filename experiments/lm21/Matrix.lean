import PRNG.PredictableControl

open PRNG PRNG.FiniteLaw PRNG.CertifiedControl PRNG.PredictableControl
open scoped BigOperators
noncomputable section
namespace LM21
variable {A H I : Type} [Fintype A] [Fintype H] [Fintype I]

-- i indexes a (row, column) pair. The history fixes the column multiplier.
theorem entry_mean (μ : Law A) (grad freq : A → ℝ) (m : ℝ) :
    expectation μ (fun s => grad s + m*(freq s - expectation μ freq)) =
    expectation μ grad := by
  have h := preserves_mean μ grad _ (-m) (centered_expectation_zero μ freq)
  unfold corrected at h
  simpa only [neg_mul, sub_neg_eq_add] using h

theorem history_mean (μ : Law H) (K : H → Law A) (grad : H × A → ℝ)
    (freq : H → A → ℝ) (m : H → ℝ) :
    expectation (joint μ K) (fun s =>
      grad s + m s.1*innovation K freq s.1 s.2) = expectation (joint μ K) grad := by
  simpa only [neg_mul, sub_neg_eq_add] using
    predictable_preserves_mean μ K grad freq (fun h => -m h)

-- Trace of covariance, including the input embedding path if weights are tied.
theorem trace_delta (μ : Law A) (g z : I → A → ℝ)
    (center : ∀ i, expectation μ (z i) = 0) :
    (∑ i, variance μ (corrected (g i) (z i) (-1))) =
      (∑ i, variance μ (g i)) +
      ∑ i, (2*expectation μ (fun s => (g i s - expectation μ (g i))*z i s)
           + expectation μ (fun s => (z i s)^2)) := by
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  rw [← centered_mse, preserves_mean _ _ _ _ (center i), mse_expansion, centered_mse]
  ring

theorem gain_condition (v c e : ℝ) :
    v + (2*c + e) < v ↔ 2*c < -e := by constructor <;> intro h <;> linarith

#print axioms entry_mean
#print axioms history_mean
#print axioms trace_delta
#print axioms gain_condition
end LM21
