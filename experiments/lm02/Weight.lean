import PRNG.CertifiedControl

open PRNG.FiniteLaw PRNG.CertifiedControl

-- f = uniform probability minus label, z = uniform minus trigram.
-- One outcome indexes a calibration position and a vocabulary coordinate.
theorem calibration_optimum {α : Type*} [Fintype α] (μ : Law α)
    (f z : α → ℝ) (c v : ℝ)
    (hc : c = expectation μ (fun s => (f s - 0) * z s))
    (hv : v = expectation μ (fun s => (z s)^2)) (pos : 0 < v) (b : ℝ) :
    mse μ (corrected f z b) 0 =
      mse μ (corrected f z (c/v)) 0 + v*(b-c/v)^2 := by
  rw [mse_expansion, mse_expansion, ← hc, ← hv]
  have h := robust_weight_optimal c v b pos
  have k := robust_weight_optimal c v (c/v) pos
  rw [sub_self, zero_pow (by decide : 2 ≠ 0), mul_zero, add_zero] at k
  linarith

#print axioms calibration_optimum
