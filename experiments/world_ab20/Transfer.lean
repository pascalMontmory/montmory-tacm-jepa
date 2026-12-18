import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Transfer
noncomputable section

-- Each state has nine unflipped continuations and one flipped continuation.
def credit (prediction current : Bool) : ℝ :=
  (9 * (if prediction = current then 1 else 0) +
       (if prediction = !current then 1 else 0)) / 10

theorem credit_formula (prediction current : Bool) :
    credit prediction current = 1/10 + 4/5 * (if prediction = current then 1 else 0) := by
  cases prediction <;> cases current <;> norm_num [credit]

variable {n : ℕ}

def hits (p y : Fin n → Bool) : ℝ := ∑ i, if p i = y i then (1:ℝ) else 0
def expected (p y : Fin n → Bool) : ℝ := (∑ i, credit (p i) (y i)) / n

theorem exact_average (p y : Fin n → Bool) (hn : 0 < (n : ℝ)) :
    expected p y = 1/10 + 4/5 * (hits p y / n) := by
  unfold expected hits
  simp only [credit_formula, Finset.sum_add_distrib, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, ← Finset.mul_sum]
  rw [add_div, mul_div_cancel_left₀ _ hn.ne', mul_div_assoc]

theorem paired_difference (p q y : Fin n → Bool) (hn : 0 < (n : ℝ)) :
    expected p y - expected q y = (4/5)*(hits p y - hits q y)/n := by
  rw [exact_average _ _ hn, exact_average _ _ hn]
  ring

end
end Transfer

#print axioms Transfer.credit_formula
#print axioms Transfer.exact_average
#print axioms Transfer.paired_difference
