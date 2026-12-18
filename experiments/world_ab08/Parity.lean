import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring

namespace ABParity
-- Average of stu times a function over the eight equiprobable signs.
noncomputable def parity (f : ℝ → ℝ → ℝ → ℝ) : ℝ :=
  (f 1 1 1 - f 1 1 (-1) - f 1 (-1) 1 + f 1 (-1) (-1)
   - f (-1) 1 1 + f (-1) 1 (-1) + f (-1) (-1) 1 - f (-1) (-1) (-1))/8

noncomputable def axis (a b c d s t u : ℝ) := a*s + b*t + c*u + d

theorem first_zero (a b c d : ℝ) : parity (axis a b c d) = 0 := by
  unfold parity axis
  ring

theorem second_zero (a b c d e f g h : ℝ) :
    parity (fun s t u => axis a b c d s t u * axis e f g h s t u) = 0 := by
  unfold parity axis
  ring

theorem third (a b c d : ℝ) :
    parity (fun s t u => (axis a b c d s t u)^3) = 6*a*b*c := by
  unfold parity axis
  ring

theorem fourth_obstruction (a b c d m : ℝ) :
    (parity (fun s t u => (axis a b c (m+d) s t u)^3) -
     parity (fun s t u => (axis a b c (m-d) s t u)^3))/2 = 0 := by
  rw [third,third]
  ring

#print axioms first_zero
#print axioms second_zero
#print axioms third
#print axioms fourth_obstruction
end ABParity
