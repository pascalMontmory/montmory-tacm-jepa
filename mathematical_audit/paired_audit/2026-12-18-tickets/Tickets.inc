
namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D : Finset I}

def multiplicity (a b : ℕ) (R : Finset I) (j i : I) :=
  a + if i = j then (b-a)*R.card else 0

theorem total_tickets {a b : ℕ} (ab : a ≤ b) {R : Finset I} {j : I}
    (mem : j ∈ R) :
    ∑ i ∈ R, multiplicity a b R j i = b * R.card := by
  simp [multiplicity, sum_add_distrib, mem]
  rw [mul_comm R.card, ← add_mul, Nat.add_sub_of_le ab]

noncomputable def tickets (a b : ℕ) (pick : List I → Finset I → I)
    (h : List I) (R : Finset I) (i : I) : ℝ :=
  (multiplicity a b R (pick h R) i : ℝ) / ((b : ℝ) * R.card)

theorem ticket_policy {a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (pick : List I → Finset I → I)
    (valid : ∀ {h R}, Safe A D h R → 0 < R.card → pick h R ∈ R) :
    Policy (tickets a b pick) ((a : ℝ) / b) A D where
  positive := by
    intro h R _ i _
    unfold tickets
    positivity
  mass := by
    intro h R s hr
    unfold tickets
    rw [← sum_div, ← Nat.cast_sum, total_tickets ab (valid s hr), Nat.cast_mul]
    exact div_self (by positivity)
  floor := by
    intro h R _ i _
    unfold tickets
    rw [div_div]
    unfold multiplicity
    exact div_le_div_of_nonneg_right (by exact_mod_cast
      (Nat.le_add_right a (if i = pick h R then (b-a)*R.card else 0))) (by positivity)

#print axioms total_tickets
#print axioms ticket_policy
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D : Finset I}

-- Any enumeration of the remainder and any history score.
noncomputable def selectIndex (fallback : I) (score : List I → ℕ)
    (order : Finset I → List I) (h : List I) (R : Finset I) : I :=
  if hn : 0 < (order R).length then
    (order R).get ⟨score h % (order R).length, Nat.mod_lt _ hn⟩
  else fallback

theorem indexed_policy {a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I) (score : List I → ℕ) (order : Finset I → List I)
    (size : ∀ R, (order R).length = R.card)
    (inside : ∀ R, ∀ i ∈ order R, i ∈ R) :
    Policy (tickets a b (selectIndex fallback score order)) ((a : ℝ) / b) A D := by
  apply ticket_policy ab pos
  intro h R _ hr
  have hn : 0 < (order R).length := by rwa [size]
  unfold selectIndex
  rw [dif_pos hn]
  exact inside R _ (List.get_mem _ _ _)

#print axioms indexed_policy
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I : Type*} [DecidableEq I] {A D R : Finset I} {h : List I}

theorem indexed_bound {a b B : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I) (score : List I → ℕ) (order : Finset I → List I)
    (size : ∀ S, (order S).length = S.card)
    (inside : ∀ S, ∀ i ∈ order S, i ∈ S)
    (init : D ⊆ A) (known : B ≤ D.card) (s : Safe A D h R) (k : ℕ) :
    let p := tickets a b (selectIndex fallback score order)
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + B ≤ R.card then budget ((a : ℝ) / b) B k R.card else 0 := by
  exact lower_bound init (indexed_policy ab pos fallback score order size inside)
    (by positivity) ((div_le_one (by positivity : (0 : ℝ) < b)).mpr (by exact_mod_cast ab))
    known s k

#print axioms indexed_bound
end WithoutReplacement
