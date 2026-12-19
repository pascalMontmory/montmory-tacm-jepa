import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Tactic.Ring

namespace LM14

-- With fixed attention masses, varying the representative by t moves
-- two outputs by a*t and b*t. u and v are the upstream derivatives.
theorem shared_pullback (a b u v x y : ℝ) :
    HasDerivAt (fun t : ℝ => u * (x+a*t) + v * (y+b*t)) (u*a+v*b) 0 := by
  have ha := ((hasDerivAt_id' (0:ℝ)).const_mul a).const_add x
  have hb := ((hasDerivAt_id' (0:ℝ)).const_mul b).const_add y
  simpa using (ha.const_mul u).add (hb.const_mul v)

-- If only the first value changes in dense attention, the second is fixed.
theorem dense_pullback (a u v x y : ℝ) :
    HasDerivAt (fun t : ℝ => u * (x+a*t) + v*y) (u*a) 0 := by
  simpa using shared_pullback a 0 u v x y

-- Same outputs at t=0 do not force equal derivatives.
theorem gap (a b u v : ℝ) :
    (u*a+v*b) - u*a = v*b := by ring

#print axioms shared_pullback
#print axioms dense_pullback
#print axioms gap
end LM14
