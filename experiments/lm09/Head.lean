import PRNG.LawOperations
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Add

open PRNG.FiniteLaw
open scoped BigOperators

-- A law over compact row indices induces the dense loss weights.
-- Works for the loss and for each parameter derivative separately.
theorem gather_rows {A T : Type*} [Fintype A] [Fintype T]
    (μ : Law A) (index : A → T) (v : T → ℝ) :
    expectation (PRNG.FiniteLaw.map μ index) v =
    expectation μ (fun i => v (index i)) :=
  expectation_map μ index v

-- A partial last block needs its actual count, not equal block weights.
theorem split_loss {A : Type*} (s t : Finset A) [DecidableEq A]
    (disjoint : Disjoint s t) (v : A → ℝ) (n : ℝ) :
    (∑ i ∈ s ∪ t, v i) / n =
    (∑ i ∈ s, v i) / n + (∑ i ∈ t, v i) / n := by
  rw [Finset.sum_union disjoint, add_div]

-- Logits may depend on the same parameter through both the trunk and head.
theorem cross_entropy_derivative {V : Type*} [Fintype V] (y : V)
    (z : V → ℝ → ℝ) (dz : V → ℝ) (x : ℝ)
    (h : ∀ i, HasDerivAt (z i) (dz i) x) :
    HasDerivAt (fun t => Real.log (∑ i, Real.exp (z i t)) - z y t)
      ((∑ i, Real.exp (z i x) * dz i) / (∑ i, Real.exp (z i x)) - dz y) x := by
  have pos : 0 < ∑ i, Real.exp (z i x) :=
    Finset.sum_pos (fun i _ => Real.exp_pos _) ⟨y, Finset.mem_univ _⟩
  have deriv : HasDerivAt (fun t => ∑ i, Real.exp (z i t))
      (∑ i, Real.exp (z i x) * dz i) x := by
    exact HasDerivAt.sum (A := fun i t => Real.exp (z i t))
      (fun i _ => (h i).exp)
  exact (deriv.log pos.ne').sub (h y)

theorem softmax_delta {V : Type*} [Fintype V] [DecidableEq V]
    (y : V) (w d : V → ℝ) (Z : ℝ) :
    (∑ i, (w i / Z - if i = y then 1 else 0)*d i) =
    (∑ i, w i*d i)/Z - d y := by
  simp only [sub_mul, Finset.sum_sub_distrib, ite_mul, one_mul, zero_mul,
    div_mul_eq_mul_div, Finset.sum_div]
  simp

theorem logits_saved : (512-128)*49152*4 = 75497472 := by decide

#print axioms gather_rows
#print axioms split_loss
#print axioms cross_entropy_derivative
#print axioms softmax_delta
#print axioms logits_saved
