
namespace WithoutReplacement
open Finset
variable {I Z : Type*} [DecidableEq I] [DecidableEq Z]
variable (X Y : Finset I) (z : I → Z)

def clashes := (X ×ˢ Y).filter (fun ij => z ij.1 = z ij.2)

def mistakes (g : Z → Bool) :=
  (X.filter (fun i => g (z i) = true)).card +
  (Y.filter (fun j => g (z j) = false)).card

theorem error_floor {B : ℕ} (hard : ∀ g, B ≤ mistakes X Y z g) :
    B ≤ (clashes X Y z).card := by
  let g := fun t => decide (t ∈ Y.image z)
  have noFN : Y.filter (fun j => g (z j) = false) = ∅ := by
    apply filter_eq_empty_iff.mpr
    intro j hj
    simp [g]
    exact ⟨j,hj,rfl⟩
  specialize hard g
  rw [mistakes, noFN, card_empty, add_zero, card_filter] at hard
  rw [clashes, card_filter, sum_product]
  apply hard.trans
  apply sum_le_sum
  intro i _
  change (if g (z i) = true then 1 else 0) ≤ ∑ j ∈ Y, if z i = z j then 1 else 0
  rw [← card_filter]
  split
  · rename_i h
    obtain ⟨j,hj,eq⟩ := mem_image.mp (of_decide_eq_true h : z i ∈ Y.image z)
    exact card_pos.mpr ⟨j,mem_filter.mpr ⟨hj,eq.symm⟩⟩
  · exact Nat.zero_le _

theorem clash_cap (g : Z → Bool) :
    (clashes X Y z).card ≤ mistakes X Y z g * max X.card Y.card := by
  let U := X.filter (fun i => g (z i) = true)
  let V := Y.filter (fun j => g (z j) = false)
  have sub : clashes X Y z ⊆ (U ×ˢ Y) ∪ (X ×ˢ V) := by
    rintro ⟨i,j⟩ h
    obtain ⟨hij,eq⟩ := mem_filter.mp h
    obtain ⟨hi,hj⟩ := mem_product.mp hij
    change z i = z j at eq
    cases e : g (z i)
    · exact mem_union_right _ (mem_product.mpr ⟨hi,mem_filter.mpr ⟨hj,eq ▸ e⟩⟩)
    · exact mem_union_left _ (mem_product.mpr ⟨mem_filter.mpr ⟨hi,e⟩,hj⟩)
  apply (card_le_card sub).trans
  apply (card_union_le _ _).trans
  rw [card_product, card_product, mistakes, add_mul, Nat.mul_comm X.card]
  exact Nat.add_le_add (Nat.mul_le_mul_left _ (le_max_right _ _))
    (Nat.mul_le_mul_left _ (le_max_left _ _))

theorem semantic_bound {B a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I × I) (score : List (I × I) → ℕ)
    (order : Finset (I × I) → List (I × I))
    (size : ∀ S, (order S).length = S.card)
    (inside : ∀ S, ∀ i ∈ order S, i ∈ S)
    (hard : ∀ g, B ≤ mistakes X Y z g) (k : ℕ) :
    let p := tickets a b (selectIndex fallback score order)
    let n := X.card * Y.card
    0 ≤ residual p (clashes X Y z) k [] (X ×ˢ Y) ∧
    residual p (clashes X Y z) k [] (X ×ˢ Y) ≤
      if k + B ≤ n then budget ((a : ℝ) / b) B k n else 0 := by
  simpa only [card_product] using
    indexed_bound ab pos fallback score order size inside
      (show clashes X Y z ⊆ X ×ˢ Y from filter_subset _ _)
      (error_floor X Y z hard) Safe.start k

#print axioms error_floor
#print axioms clash_cap
#print axioms semantic_bound
end WithoutReplacement
