import Matrix

open PRNG PRNG.FiniteLaw PRNG.CertifiedControl PRNG.PredictableControl
noncomputable section
namespace LM22

-- A past-dependent multiplier may be tapered without looking at the new draw.
theorem lagged_mean {H A : Type} [Fintype H] [Fintype A]
    (μ : Law H) (K : H → Law A) (grad : H × A → ℝ)
    (freq : H → A → ℝ) (m b taper : H → ℝ) :
    expectation (joint μ K) (fun s =>
      grad s + (taper s.1 * b s.1 * m s.1)*innovation K freq s.1 s.2) =
    expectation (joint μ K) grad :=
  LM21.history_mean μ K grad freq (fun h => taper h * b h * m h)

def clip (c v : ℝ) : ℝ :=
  if 0 < v then min 1 (max 0 (c/v)) else 0

theorem clip_bounds (c v : ℝ) : 0 ≤ clip c v ∧ clip c v ≤ 1 := by
  unfold clip
  split
  · exact ⟨le_min zero_le_one (le_max_left _ _), min_le_left _ _⟩
  · exact ⟨le_rfl, zero_le_one⟩

-- Sufficient conditions on the true moments. No guarantee that EMA estimates satisfy them.
theorem taper_safe (C V lo up b t : ℝ) (hc : lo ≤ C) (hv : V ≤ up)
    (hu : 0 ≤ up) (hb : 0 ≤ b) (hcap : b*up ≤ lo)
    (ht : 0 ≤ t) (ht' : t ≤ 1) :
    -2*(t*b)*C+(t*b)^2*V ≤ 0 := by
  have hn := mul_nonneg ht hb
  have hh : t*b*up ≤ lo :=
    (mul_le_mul_of_nonneg_right (mul_le_of_le_one_left hb ht') hu).trans hcap
  have hp := mul_le_mul_of_nonneg_left hh hn
  have hl := (mul_nonneg hn hu).trans hh
  apply (robust_quadratic_bound C V lo up (t*b) hc hv hn).trans
  nlinarith [mul_nonneg hn hl]

theorem clipped_safe (C V lo up t : ℝ) (hc : lo ≤ C) (hv : V ≤ up)
    (hu : 0 < up) (ht : 0 ≤ t) (ht' : t ≤ 1) :
    -2*(t*clip lo up)*C+(t*clip lo up)^2*V ≤ 0 := by
  by_cases hl : lo ≤ 0
  · have h : clip lo up = 0 := by
      simp [clip, hu, max_eq_left (div_nonpos_of_nonpos_of_nonneg hl hu.le)]
    simp [h]
  · have hn := div_nonneg (le_of_not_ge hl) hu.le
    have cap : clip lo up ≤ lo/up := by
      rw [clip, if_pos hu, max_eq_right hn]
      exact min_le_right _ _
    exact taper_safe C V lo up _ t hc hv hu.le (clip_bounds _ _).1
      ((le_div_iff hu).mp cap) ht ht'

-- A stale positive estimate can increase variance when the true covariance vanishes.
theorem stale_example :
    0 < -2*(clip 1 1)*0+(clip 1 1)^2*1 := by norm_num [clip]

#print axioms lagged_mean
#print axioms clip_bounds
#print axioms taper_safe
#print axioms clipped_safe
#print axioms stale_example
end LM22
