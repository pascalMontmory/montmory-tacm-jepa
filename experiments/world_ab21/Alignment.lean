import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace AnchorAlignment

-- p,q are group sizes. P,N sum the positive and nonpositive dot products.
theorem improvement_numerator (p q P N : ℝ) :
    (7*P+N)*(p+q) - (P+N)*(7*p+q) = 6*(q*P-p*N) := by ring

theorem weak_improvement (p q P N : ℝ) (hp : 0 ≤ p) (hq : 0 ≤ q)
    (ht : 0 < p+q) (hP : 0 ≤ P) (hN : N ≤ 0) :
    (P+N)/(p+q) ≤ (7*P+N)/(7*p+q) := by
  apply (div_le_div_iff ht (show 0 < 7*p+q by linarith)).mpr
  linarith [improvement_numerator p q P N, mul_nonneg hq hP,
    mul_nonpos_of_nonneg_of_nonpos hp hN]

theorem strict_improvement (p q P N : ℝ) (hp : 0 < p) (hq : 0 < q)
    (hP : 0 < P) (hN : N ≤ 0) :
    (P+N)/(p+q) < (7*P+N)/(7*p+q) := by
  apply (div_lt_div_iff (add_pos hp hq) (show 0 < 7*p+q by linarith)).mpr
  linarith [improvement_numerator p q P N, mul_pos hq hP,
    mul_nonpos_of_nonneg_of_nonpos hp.le hN]

theorem still_negative :
    ((1:ℝ)-8)/(1+1) < (7*1-8)/(7*1+1) ∧ ((7:ℝ)*1-8)/(7*1+1) < 0 := by
  norm_num

end AnchorAlignment

#print axioms AnchorAlignment.improvement_numerator
#print axioms AnchorAlignment.weak_improvement
#print axioms AnchorAlignment.strict_improvement
#print axioms AnchorAlignment.still_negative
