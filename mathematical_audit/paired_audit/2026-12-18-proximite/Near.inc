namespace WithoutReplacement
open Finset
variable {I Z : Type*} [DecidableEq I] [MetricSpace Z]
variable (X Y : Finset I) (z : I → Z) (m : ℝ)

noncomputable def nearPairs := (X ×ˢ Y).filter (fun ij => dist (z ij.1) (z ij.2) < m + m)

def UnitSlope (f : Z → ℝ) := ∀ x y, f x ≤ f y + dist x y

noncomputable def negBad (f : Z → ℝ) := X.filter (fun i => -m < f (z i))
noncomputable def posBad (f : Z → ℝ) := Y.filter (fun j => f (z j) < m)

def Covers (U V : Finset I) :=
  ∀ i ∈ X, ∀ j ∈ Y, dist (z i) (z j) < m + m → i ∈ U ∨ j ∈ V

theorem necessary (f : Z → ℝ) (hf : UnitSlope f) :
    Covers X Y z m (negBad X z m f) (posBad Y z m f) := by
  intro i hi j hj h
  simp only [negBad, posBad, mem_filter, hi, hj, true_and]
  by_contra! h'
  have t := hf (z j) (z i)
  rw [dist_comm] at t
  linarith

theorem cones (S : Finset I) :
    ∃ f : Z → ℝ, UnitSlope f ∧ (∀ j ∈ S, m ≤ f (z j)) ∧
      ∀ x, (∀ j ∈ S, m + m ≤ dist x (z j)) → f x ≤ -m := by
  induction S using Finset.induction_on with
  | empty =>
    exact ⟨fun _ => -m, fun x y => le_add_of_nonneg_right dist_nonneg,
      by simp, fun _ _ => le_rfl⟩
  | @insert j S _ ih =>
    obtain ⟨g,hg,hp,hn⟩ := ih
    refine ⟨fun x => max (g x) (m - dist x (z j)), ?_, ?_, ?_⟩
    · intro x y
      apply max_le
      · exact (hg x y).trans (add_le_add_right (le_max_left _ _) _)
      · have d := dist_triangle (z j) x y
        rw [dist_comm (z j) y, dist_comm (z j) x] at d
        linarith [le_max_right (g y) (m - dist y (z j))]
    · intro i hi
      rcases mem_insert.mp hi with rfl | h
      · simp
      · exact (hp i h).trans (le_max_left _ _)
    · intro x h
      apply max_le
      · exact hn x (fun i hi => h i (mem_insert_of_mem hi))
      · linarith [h j (mem_insert_self _ _)]

theorem sufficient (U V : Finset I) (h : Covers X Y z m U V) :
    ∃ f : Z → ℝ, UnitSlope f ∧ negBad X z m f ⊆ U ∧ posBad Y z m f ⊆ V := by
  obtain ⟨f,hf,hp,hn⟩ := cones z m (Y \ V)
  refine ⟨f,hf,?_,?_⟩
  · intro i hi
    obtain ⟨hx,he⟩ := mem_filter.mp hi
    by_contra hu
    apply (not_lt_of_ge (hn (z i) ?_)) he
    intro j hj
    obtain ⟨hy,hv⟩ := mem_sdiff.mp hj
    exact le_of_not_gt (fun hd => hv ((h i hx j hy hd).resolve_left hu))
  · intro j hj
    obtain ⟨hy,he⟩ := mem_filter.mp hj
    by_contra hv
    exact (not_lt_of_ge (hp j (mem_sdiff.mpr ⟨hy,hv⟩))) he

theorem margin_cap (f : Z → ℝ) (hf : UnitSlope f) :
    (nearPairs X Y z m).card ≤
      ((negBad X z m f).card + (posBad Y z m f).card) * max X.card Y.card := by
  let U := negBad X z m f
  let V := posBad Y z m f
  have sub : nearPairs X Y z m ⊆ (U ×ˢ Y) ∪ (X ×ˢ V) := by
    rintro ⟨i,j⟩ h
    obtain ⟨hij,hd⟩ := mem_filter.mp h
    obtain ⟨hi,hj⟩ := mem_product.mp hij
    rcases necessary X Y z m f hf i hi j hj hd with hu | hv
    · exact mem_union_left _ (mem_product.mpr ⟨hu,hj⟩)
    · exact mem_union_right _ (mem_product.mpr ⟨hi,hv⟩)
  apply (card_le_card sub).trans
  apply (card_union_le _ _).trans
  rw [card_product, card_product, add_mul, Nat.mul_comm X.card]
  exact Nat.add_le_add (Nat.mul_le_mul_left _ (le_max_right _ _))
    (Nat.mul_le_mul_left _ (le_max_left _ _))

theorem margin_floor {B : ℕ}
    (hard : ∀ f, UnitSlope f → B ≤ (negBad X z m f).card + (posBad Y z m f).card) :
    B ≤ (nearPairs X Y z m).card := by
  let U := (nearPairs X Y z m).image Prod.fst
  have cover : Covers X Y z m U ∅ := by
    intro i hi j hj hd
    exact Or.inl (mem_image.mpr ⟨(i,j),mem_filter.mpr ⟨mem_product.mpr ⟨hi,hj⟩,hd⟩,rfl⟩)
  obtain ⟨f,hf,hu,hv⟩ := sufficient X Y z m U ∅ cover
  have t := (hard f hf).trans (Nat.add_le_add (card_le_card hu) (card_le_card hv))
  rw [card_empty, add_zero] at t
  exact t.trans card_image_le

theorem margin_bound {B a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I × I) (score : List (I × I) → ℕ)
    (order : Finset (I × I) → List (I × I))
    (size : ∀ S, (order S).length = S.card)
    (inside : ∀ S, ∀ i ∈ order S, i ∈ S)
    (hard : ∀ f, UnitSlope f → B ≤ (negBad X z m f).card + (posBad Y z m f).card)
    {h : List (I × I)} {R : Finset (I × I)}
    (safe : Safe (X ×ˢ Y) (nearPairs X Y z m) h R) (k : ℕ) :
    let p := tickets a b (selectIndex fallback score order)
    let D := nearPairs X Y z m
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + B ≤ R.card then budget ((a : ℝ) / b) B k R.card else 0 := by
  exact indexed_bound ab pos fallback score order size inside
    (show nearPairs X Y z m ⊆ X ×ˢ Y from filter_subset _ _)
    (margin_floor X Y z m hard) safe k

#print axioms necessary
#print axioms cones
#print axioms sufficient
#print axioms margin_cap
#print axioms margin_floor
#print axioms margin_bound
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I Z : Type*} [DecidableEq I] [MetricSpace Z]

theorem margin_iff_cover (X Y : Finset I) (z : I → Z) (m : ℝ) (r : ℕ) :
    (∃ f, UnitSlope f ∧ (negBad X z m f).card + (posBad Y z m f).card ≤ r) ↔
    (∃ U V, Covers X Y z m U V ∧ U.card + V.card ≤ r) := by
  constructor
  · rintro ⟨f,hf,hr⟩
    exact ⟨_,_,necessary X Y z m f hf,hr⟩
  · rintro ⟨U,V,h,hr⟩
    obtain ⟨f,hf,hu,hv⟩ := sufficient X Y z m U V h
    exact ⟨f,hf,(Nat.add_le_add (card_le_card hu) (card_le_card hv)).trans hr⟩

#print axioms margin_iff_cover
end WithoutReplacement
