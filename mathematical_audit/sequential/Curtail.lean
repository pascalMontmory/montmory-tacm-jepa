import Lean

namespace Curtail

def inside (l h x : Nat) : Prop := l ≤ x ∧ x ≤ h

def certain (l h c r : Nat) : Prop :=
  (l ≤ c ∧ c+r ≤ h) ∨ c+r < l ∨ h < c

-- c agreements so far, r unobserved bits, j future agreements.
theorem sound (l h c r j : Nat) (stop : certain l h c r) (hj : j ≤ r) :
    inside l h (c+j) ↔ inside l h c := by
  unfold certain at stop
  unfold inside
  omega

theorem necessary (l h c r : Nat) (order : l ≤ h)
    (same : ∀ j ≤ r, inside l h (c+j) ↔ inside l h c) :
    certain l h c r := by
  have left := same (l-c)
  have last := same r (Nat.le_refl r)
  unfold inside at left last
  unfold certain
  omega

instance (l h c r : Nat) : Decidable (certain l h c r) := by
  unfold certain
  infer_instance

def run (l h c : Nat) : List Bool → Nat
  | [] => c
  | x :: xs => if certain l h c (xs.length+1) then c
               else run l h (c + x.toNat) xs

def total : List Bool → Nat
  | [] => 0
  | x :: xs => x.toNat + total xs

theorem feasible (xs : List Bool) : total xs ≤ xs.length := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => cases x <;> simp [total] <;> omega

theorem identical (l h c : Nat) (xs : List Bool) :
    inside l h (run l h c xs) ↔ inside l h (c + total xs) := by
  induction xs generalizing c with
  | nil => simp [run, total]
  | cons x xs ih =>
    rw [run]
    split
    · rename_i stop
      exact (sound _ _ _ _ _ stop (feasible (x :: xs))).symm
    · rw [ih, total, Nat.add_assoc]

end Curtail
