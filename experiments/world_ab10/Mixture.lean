import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

open Finset
namespace PassiveAB

variable {K : Type*} [DecidableEq K] [Fintype K]

def toggle (k : K) (f : K → Bool) (x : K) := if x = k then !(f x) else f x

theorem twice (k : K) : Function.Involutive (toggle k) := by
  intro f
  funext x
  by_cases h : x = k <;> simp [toggle,h]

-- Each distinct key has a likelihood w for the observed sign.
-- Averaging the two hidden orientations gives a fair sign.
theorem fresh (w : K → Bool → ℝ) (hw : ∀ i, w i true + w i false = 1)
    (k : K) (s : Finset K) (absent : k ∉ s) :
    (∑ f : K → Bool, w k (f k) * ∏ i ∈ s, w i (f i)) =
    (∑ f : K → Bool, ∏ i ∈ s, w i (f i)) / 2 := by
  let L := fun f : K → Bool => w k (f k) * ∏ i ∈ s, w i (f i)
  have he : (∑ f, L (toggle k f)) = ∑ f, L f :=
    Equiv.sum_comp (Equiv.ofBijective (toggle k) (twice k).bijective) L
  have pair : ∀ f, L f + L (toggle k f) = ∏ i ∈ s, w i (f i) := by
    intro f
    have same : (∏ i ∈ s, w i (toggle k f i)) = ∏ i ∈ s, w i (f i) := by
      apply Finset.prod_congr rfl
      intro i hi
      have ne : i ≠ k := fun h => absent (h ▸ hi)
      simp [toggle, ne]
    dsimp [L]
    rw [same, ← add_mul]
    have h : w k (f k) + w k (toggle k f k) = 1 := by
      simp only [toggle, if_true]
      cases f k <;> simp only [Bool.not_false, Bool.not_true] <;> linarith [hw k]
    rw [h, one_mul]
  have eq := Finset.sum_congr (s₁ := Finset.univ) rfl (fun f _ => pair f)
  rw [Finset.sum_add_distrib,he] at eq
  change (∑ f, L f) = _
  linarith

theorem mixture (w : K → Bool → ℝ) (hw : ∀ i, w i true + w i false = 1)
    (s : Finset K) :
    (∑ f : K → Bool, ∏ i ∈ s, w i (f i)) =
    (Fintype.card (K → Bool) : ℝ) * (1/2:ℝ)^s.card := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert k s absent ih =>
    simp only [Finset.prod_insert absent, Finset.card_insert_of_not_mem absent]
    rw [fresh w hw k s absent, ih, pow_succ]
    ring

#print axioms fresh
#print axioms mixture
end PassiveAB
