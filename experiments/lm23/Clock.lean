import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

namespace LM23

-- Only a single crossing step is charged beyond the common CPU budget.
theorem crossing (start finish budget : ℝ)
    (before : start < budget) (after : budget ≤ finish) :
    0 ≤ finish - budget ∧ finish - budget < finish - start := by
  constructor <;> linarith

-- Both completed runs lie in the same allowed time interval.
theorem pair_gap (a b budget tol : ℝ)
    (ha : budget ≤ a) (ha' : a - budget ≤ tol)
    (hb : budget ≤ b) (hb' : b - budget ≤ tol) :
    -tol ≤ a-b ∧ a-b ≤ tol := by
  constructor <;> linarith

-- Exact loss accounting for a variant completing k steps and a baseline completing n.
theorem cost_split (base control : ℕ → ℝ) (n k : ℕ) :
    base n - control k = (base k - control k) - (base k - base n) := by
  linarith

#print axioms crossing
#print axioms pair_gap
#print axioms cost_split
end LM23
