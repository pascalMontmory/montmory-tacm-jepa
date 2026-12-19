import PRNG.PredictableControl
import PRNG.Allocation
import PRNG.FiniteDynamics
import PRNG.Entropy

open PRNG PRNG.FiniteLaw PRNG.PredictableControl
open scoped BigOperators
noncomputable section
namespace Training

variable {A B : Type} [Fintype A] [Fintype B]

-- LM-16. The target coordinate is a known control on the training pool.
theorem bias_centered (μ : Law A) (grad freq : A → ℝ) :
    expectation μ (fun i => grad i + (freq i - expectation μ freq)) =
    expectation μ grad := by
  have h := CertifiedControl.preserves_mean μ grad
    (fun i => freq i - expectation μ freq) (-1) (centered_expectation_zero μ freq)
  unfold CertifiedControl.corrected at h
  simpa only [neg_one_mul, sub_neg_eq_add] using h

-- LM-17. Gain in the declared q²/n variance objective for one extra slot.
theorem marginal (q n : ℝ) (hn : 0 < n) :
    q^2/n - q^2/(n+1) = q^2/(n*(n+1)) := by
  field_simp
  ring

theorem allocation_floor (q N : A → ℝ) (hN : ∀ i, 0 < N i)
    (budget : ∑ i, N i = 8) :
    (∑ i, q i)^2 / 8 ≤ ∑ i, (q i)^2 / N i := by
  simpa using Allocation.allocation_minimum_bound q (fun _ => 1) N hN 8
    (by norm_num) (by simpa using budget)

-- LM-18. Frozen function only, not a claim about a changing optimizer.
theorem permutation {n : ℕ} (hn : 0 < n) (e : Fin n ≃ Fin n) (f : Fin n → ℝ) :
    expectation (FiniteSupport.uniform n hn) (fun x => f (e x)) =
      expectation (FiniteSupport.uniform n hn) f :=
  FiniteDynamics.uniform_permutation_expectation hn e f

-- LM-19. Entropy is bounded and the inverse probability correction is exact.
theorem entropy_cap (μ : Law (Fin 256)) : entropy μ ≤ Real.log 256 := by
  simpa using entropy_le_log_card (n := 256) (by decide) μ

theorem reweight (p q : Law A) (pos : ∀ i, 0 < q.mass i) (f : A → ℝ) :
    expectation q (fun i => p.mass i / q.mass i * f i) = expectation p f := by
  unfold expectation
  apply Finset.sum_congr rfl
  intro i _
  have h := (pos i).ne'
  field_simp

-- LM-20. The table must be determined by the history before the draw.
theorem stale_table (μ : Law A) (K : A → Law B) (f : A × B → ℝ)
    (table : A → B → ℝ) :
    expectation (joint μ K) (fun z => f z-(1/2)*innovation K table z.1 z.2) =
      expectation (joint μ K) f :=
  predictable_preserves_mean μ K f table (fun _ => 1/2)

#print axioms bias_centered
#print axioms marginal
#print axioms allocation_floor
#print axioms permutation
#print axioms entropy_cap
#print axioms reweight
#print axioms stale_table
end Training
