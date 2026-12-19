import PRNG.ConditionalAveraging

open PRNG.FiniteLaw PRNG.PredictableControl PRNG.ConditionalAveraging
noncomputable section
namespace LM13

variable {G T : Type} [Fintype G] [Fintype T]

-- a is the exact prefix mass, b the unchanged contribution outside it.
theorem fixed_mass (a b f c : ℝ) :
    ((b+a*f)-(b+a*c))^2 = a^2*(f-c)^2 := by ring

-- μ weights groups, K weights queries within groups (proportional to a²).
theorem shared_error (μ : Law G) (K : G → Law T) (f : G × T → ℝ) (c : G → ℝ) :
    expectation (joint μ K) (fun p => (f p - c p.1)^2) =
      removedVariance μ K f + expectation μ (fun g => (integrate K f g - c g)^2) := by
  rw [expectation_joint]
  simp only [mse_bias_variance, expectation_add, integrate, removedVariance]

theorem shared_minimum (μ : Law G) (K : G → Law T) (f : G × T → ℝ) (c : G → ℝ) :
    expectation (joint μ K) (fun p => (f p - integrate K f p.1)^2) ≤
      expectation (joint μ K) (fun p => (f p - c p.1)^2) := by
  rw [shared_error μ K f (integrate K f), shared_error μ K f c]
  simp only [sub_self, zero_pow (by decide : (2:ℕ) ≠ 0), expectation_const, add_zero]
  exact le_add_of_nonneg_right (expectation_nonneg μ _ fun _ => sq_nonneg _)

-- Changing the mass adds a second term even with unchanged anchor mean h.
theorem changed_mass (a d f c h : ℝ) :
    (a*f+(1-a)*h)-(d*c+(1-d)*h) = a*(f-c)+(a-d)*(c-h) := by ring

#print axioms fixed_mass
#print axioms shared_error
#print axioms shared_minimum
#print axioms changed_mass
end LM13
