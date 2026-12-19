import PRNG.FiniteLaw

open PRNG.FiniteLaw

-- One loss per fine group and grid point. A coarse weight rule lifts
-- to the fine groups by composition, including the constant rule.
theorem nested_calibration {G W H : Type*} [Fintype G]
    (μ : Law G) (loss : G → W → ℝ) (fit : G → W)
    (best : ∀ g w, loss g (fit g) ≤ loss g w)
    (bucket : G → H) (coarse : H → W) :
    expectation μ (fun g => loss g (fit g)) ≤
      expectation μ (fun g => loss g (coarse (bucket g))) :=
  expectation_mono μ _ _ fun g => best g _

-- The aggregate loss gap must absorb both calibration-to-test shifts.
-- These are assumptions, not estimated confidence bounds.
theorem transfer_bound {G : Type*} [Fintype G]
    (μ ν : Law G) (calA calB testA testB : G → ℝ) (δA δB : ℝ)
    (up : expectation ν testA ≤ expectation μ calA + δA)
    (down : expectation μ calB ≤ expectation ν testB + δB) :
    expectation ν testA - expectation ν testB ≤
    expectation μ calA - expectation μ calB + δA + δB := by
  linarith

-- Binary scores have odds r. If calibration always sees the favored
-- outcome but test sees the other, increasing odds worsens test loss.
theorem odds_reversal (r s : ℝ) (hr : 0 < r) (hs : r < s) :
    r/(1+r) < s/(1+s) ∧ 1/(1+s) < 1/(1+r) := by
  have a : 0 < 1+r := by linarith
  have b : 0 < 1+s := by linarith
  constructor
  · rw [div_lt_div_iff a b]
    nlinarith
  · rw [div_lt_div_iff b a]
    linarith

#print axioms nested_calibration
#print axioms transfer_bound
#print axioms odds_reversal
