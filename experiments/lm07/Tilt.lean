import PRNG.FiniteLaw

open PRNG.FiniteLaw
open scoped BigOperators

variable {V : Type*} [Fintype V] (p : Law V) (w : V → ℝ)

-- Conditional on a fixed prefix, w is the positive factor q^b.
theorem normalizer_positive (hw : ∀ i, 0 < w i) :
    0 < expectation p w := by
  obtain ⟨i, hi⟩ : ∃ i, 0 < p.mass i := by
    by_contra h
    push_neg at h
    have hz : ∀ i, p.mass i = 0 := fun i => le_antisymm (h i) (p.nonneg i)
    have ht := p.total
    simp [hz] at ht
  exact Finset.sum_pos' (fun j _ => mul_nonneg (p.nonneg j) (hw j).le)
    ⟨i, Finset.mem_univ _, mul_pos hi (hw i)⟩

noncomputable def tilted (hw : ∀ i, 0 < w i) : Law V where
  mass i := p.mass i * w i / expectation p w
  nonneg i := div_nonneg (mul_nonneg (p.nonneg i) (hw i).le)
    (normalizer_positive p w hw).le
  total := by
    rw [← Finset.sum_div]
    exact div_self (normalizer_positive p w hw).ne'

theorem target_improves (hw : ∀ i, 0 < w i) (y : V) (hy : 0 < p.mass y) :
    p.mass y < (tilted p w hw).mass y ↔ expectation p w < w y := by
  change p.mass y < p.mass y * w y / expectation p w ↔ _
  rw [lt_div_iff (normalizer_positive p w hw), mul_lt_mul_left hy]

theorem uniform_factor (c : ℝ) (hc : 0 < c) (y : V) :
    (tilted p (fun _ => c) (fun _ => hc)).mass y = p.mass y := by
  change p.mass y * c / expectation p (fun _ => c) = _
  rw [expectation_const, mul_div_cancel_right₀ _ hc.ne']

#print axioms normalizer_positive
#print axioms tilted
#print axioms target_improves
#print axioms uniform_factor

-- Supplement for direct probability mixing. If the table is wrong,
-- the mixture retains at least (1-b) times the raw model probability.
theorem mix_floor (x y b : ℝ) (hy : 0 ≤ y) (hb : 0 ≤ b) :
    (1-b)*x ≤ (1-b)*x + b*y :=
  le_add_of_nonneg_right (mul_nonneg hb hy)

theorem mix_gain (x y b : ℝ) (hb : 0 < b) :
    x < (1-b)*x+b*y ↔ x < y := by
  have hmul : b * x < b * y ↔ x < y := mul_lt_mul_left hb
  rw [← hmul]
  constructor <;> intro h <;> linarith

#print axioms mix_floor
#print axioms mix_gain
