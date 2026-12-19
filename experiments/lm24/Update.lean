import Matrix

open PRNG PRNG.FiniteLaw PRNG.CertifiedControl
noncomputable section
namespace LM24
variable {A : Type} [Fintype A]

def step (θ η : ℝ) (g : A → ℝ) : A → ℝ := fun x => θ + (-η)*g x

-- At fixed history, the same sampled window supplies the gradient and control.
theorem sgd_mean (μ : Law A) (g f : A → ℝ) (θ η m : ℝ) :
    expectation μ (step θ η (fun s => g s + (66/100*m)*(f s-expectation μ f))) =
    expectation μ (step θ η g) := by
  unfold step
  rw [expectation_add, expectation_add, expectation_smul, expectation_smul,
      LM21.entry_mean]

theorem sgd_variance (μ : Law A) (g : A → ℝ) (θ η : ℝ) :
    variance μ (step θ η g) = η^2 * variance μ g := by
  unfold variance step
  rw [expectation_add, expectation_const, expectation_smul, ← expectation_smul μ _ (η^2)]
  apply congrArg (expectation μ)
  funext s
  ring

theorem sgd_difference (μ : Law A) (g h : A → ℝ) (θ η : ℝ) :
    variance μ (step θ η h) - variance μ (step θ η g) =
      η^2 * (variance μ h - variance μ g) := by
  rw [sgd_variance, sgd_variance, mul_sub]

#print axioms sgd_mean
#print axioms sgd_variance
#print axioms sgd_difference
end LM24
