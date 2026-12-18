import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace SemanticAudit

abbrev Table := Bool → Bool × Bool

def response (z s : Bool) := (s, xor z s)

theorem action (z s : Bool) : (response z s).1 = s := rfl

theorem flip (z : Bool) :
    (response z false).2 ≠ (response z true).2 := by cases z <;> decide

-- D may contain a randomized adaptive algorithm querying the entire table.
theorem equal_audit (D : Table → ℝ) :
    (D (response false) + D (response true))/2 =
    (D (response (xor false false)) + D (response (xor false true)) +
     D (response (xor true false)) + D (response (xor true true)))/4 := by
  change _ = (D (response false) + D (response true) +
    D (response true) + D (response false))/4
  ring

-- p is the probability that a predictor outputs true.
noncomputable def hit (b : Bool) (p : ℝ) := if b then (9*p + (1-p))/10 else (9*(1-p)+p)/10

noncomputable def score (g : Bool → Bool → Bool) (D : Table → ℝ) :=
  (hit false (D (response (g false false))) + hit false (D (response (g false true))) +
   hit true (D (response (g true false))) + hit true (D (response (g true true))))/4

theorem masked (D : Table → ℝ) : score xor D = 1/2 := by
  simp [score, hit]
  ring

def plain (b _ : Bool) := b

theorem useful_cap (D : Table → ℝ) (low : ∀ t, 0 ≤ D t)
    (high : ∀ t, D t ≤ 1) : score plain D ≤ 9/10 := by
  simp only [score, plain, hit, Bool.false_eq_true, if_false, if_true]
  linarith [low (response false), high (response true)]

def readBit (t : Table) : ℝ := if (t false).2 then 1 else 0

theorem useful_attained : score plain readBit = 9/10 := by
  norm_num [score, plain, readBit, response, hit]

-- Reset B to false and query again, with the same hidden key.
theorem reset_decode (b k : Bool) :
    xor (response (xor b k) false).2 (response (xor false k) false).2 = b := by
  cases b <;> cases k <;> rfl

-- No estimate based on a table can have mean absolute error below
-- 1/5 in both worlds, even when supplied their two optimal accuracies.
noncomputable def mae (D : Table → ℝ) (target : ℝ) :=
  (|D (response false) - target| + |D (response true) - target|)/2

theorem estimation_limit (D : Table → ℝ) :
    1/5 ≤ mae D (9/10) ∨ 1/5 ≤ mae D (1/2) := by
  have bound (x : ℝ) : 2/5 ≤ |x - 9/10| + |x - 1/2| := by
    linarith [neg_le_abs (x - 9/10), le_abs_self (x - 1/2)]
  unfold mae
  by_contra h
  push_neg at h
  linarith [bound (D (response false)), bound (D (response true))]

theorem estimation_tight :
    mae (fun _ => 7/10) (9/10) = 1/5 ∧ mae (fun _ => 7/10) (1/2) = 1/5 := by
  norm_num [mae]

end SemanticAudit
