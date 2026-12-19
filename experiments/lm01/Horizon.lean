-- Common denominator 40. a and b are integer loss or gradient coordinates.
-- The two weighted outputs are 20*a/p and 20*b/q, where p+q=40.
theorem corrected (a b p q : Int) :
    p * (20*a*q) + q * (20*b*p) = 20*(a+b)*(p*q) := by
  simp only [Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]

-- With a=b=1, equal unweighted outputs have zero variance.
-- For persistence, the corrected second moment is 400/351 > 1.
theorem secondMoment : 27 * (20*13)^2 + 13 * (20*27)^2 =
    40 * 400 * (351 : Nat) ∧ 400 > 351 := by decide
#print axioms corrected
#print axioms secondMoment
