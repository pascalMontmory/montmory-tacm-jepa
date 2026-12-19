import PRNG.FiniteLaw

open PRNG.FiniteLaw

-- A doubled representative changes the batch sum by a signed difference.
theorem representative (x y : ℝ) :
    2*x - (x+y) = x-y ∧ 2*y - (x+y) = -(x-y) := by
  constructor <;> ring

-- A, B, C, D are the four signed differences for one coordinate.
-- The hypotheses only require centering and pairwise orthogonality.
theorem paired_error {Ω : Type*} [Fintype Ω] (μ : Law Ω)
    (A B C D : Ω → ℝ)
    (a : expectation μ A = 0) (b : expectation μ B = 0)
    (c : expectation μ C = 0) (d : expectation μ D = 0)
    (ab : expectation μ (fun s => A s * B s) = 0)
    (ac : expectation μ (fun s => A s * C s) = 0)
    (ad : expectation μ (fun s => A s * D s) = 0)
    (bc : expectation μ (fun s => B s * C s) = 0)
    (bd : expectation μ (fun s => B s * D s) = 0)
    (cd : expectation μ (fun s => C s * D s) = 0) :
    expectation μ (fun s => (A s + B s + C s + D s)/16) = 0 ∧
    expectation μ (fun s => ((A s + B s + C s + D s)/16)^2) =
      (expectation μ (fun s => A s ^ 2) + expectation μ (fun s => B s ^ 2) +
       expectation μ (fun s => C s ^ 2) + expectation μ (fun s => D s ^ 2))/256 := by
  constructor
  · simp only [div_eq_inv_mul, expectation_smul, expectation_add, a, b, c, d]
    ring
  · have expand (s : Ω) : ((A s + B s + C s + D s)/16)^2 =
        (1/256:ℝ) * (A s^2+B s^2+C s^2+D s^2 +
          2*(A s*B s+A s*C s+A s*D s+B s*C s+B s*D s+C s*D s)) := by ring
    simp only [expand, expectation_smul, expectation_add, ab, ac, ad, bc, bd, cd]
    ring

theorem cheaper_than_subset (pairEnergy scatter : ℝ) :
    pairEnergy/256 < scatter/720 ↔ 45*pairEnergy < 16*scatter := by
  constructor <;> intro h <;> linarith

#print axioms representative
#print axioms paired_error
#print axioms cheaper_than_subset

-- Conditional on the 16 gradients, x denotes one centered coordinate.
-- Joint inclusion probabilities are 12/16 on the diagonal, 12*11/(16*15)
-- off it. The difference between these two coefficients is 1/5.
open scoped BigOperators
theorem subset_error (x : Fin 16 → ℝ) (center : ∑ i, x i = 0) :
    (∑ i, ∑ j, ((11/20 : ℝ) + if i = j then 1/5 else 0)*x i*x j) / 12^2 =
      (∑ i, x i ^ 2) / 720 := by
  have row (i : Fin 16) :
      (∑ j, ((11/20 : ℝ) + if i = j then 1/5 else 0)*x i*x j) = (1/5:ℝ)*x i^2 := by
    simp only [add_mul, Finset.sum_add_distrib, ← Finset.mul_sum, center]
    simp [ite_mul]
    ring
  simp_rw [row]
  rw [← Finset.mul_sum]
  ring

-- Equal histograms alone give no gradient bound. Two opposite vectors
-- in each of four selected pairs, eight zeros elsewhere, are a witness.
theorem adversarial_pairing (a : ℝ) (ha : a ≠ 0) :
    (8*a^2)/720 < (4*(a-(-a))^2)/256 := by
  nlinarith [sq_pos_of_ne_zero ha]

#print axioms subset_error
#print axioms adversarial_pairing
