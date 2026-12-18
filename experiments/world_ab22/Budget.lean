import Lean

namespace TimedBudget

-- One boolean per remaining examination. The requested decision can come
-- from any history-dependent rule. Force a purchase at the deadline.
def bought : Nat → List Bool → Nat
  | _, [] => 0
  | 0, _ :: _ => 0
  | m+1, ask :: rest =>
    if ask = true ∨ m+1 = rest.length+1 then
      1 + bought m rest
    else
      bought (m+1) rest

theorem exact_budget (events : List Bool) (remaining : Nat)
    (feasible : remaining ≤ events.length) :
    bought remaining events = remaining := by
  induction events generalizing remaining with
  | nil => simp at feasible; simp [bought, feasible]
  | cons a rest ih =>
    simp only [List.length_cons] at feasible
    cases remaining with
    | zero => rfl
    | succ m =>
      rw [bought]
      split
      · rw [ih m (by omega)]
        omega
      · rename_i h
        exact ih (m+1) (by omega)

theorem pilot (events : List Bool) (h : events.length = 8) :
    16 + 16 * bought 3 events = 64 := by
  rw [exact_budget events 3 (by omega)]

def exposures (a b c : Nat) :=
  16 * (300 + (300-a) + (300-b) + (300-c))

theorem reduction (a b c : Nat) (ha : a ≤ 300) (hb : b ≤ 300) (hc : c ≤ 300) :
    exposures a b c + 16*(a+b+c) = 19200 := by
  unfold exposures
  omega

theorem even : exposures 75 150 225 = 12000 := by decide

end TimedBudget

#print axioms TimedBudget.exact_budget
#print axioms TimedBudget.pilot
#print axioms TimedBudget.reduction
#print axioms TimedBudget.even
