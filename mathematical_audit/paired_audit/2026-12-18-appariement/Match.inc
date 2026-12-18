namespace WithoutReplacement
open Finset
variable {I Z : Type*} [DecidableEq I] [MetricSpace Z]
variable (X Y : Finset I) (w : I → Z) (r : I → ℝ) (m : ℝ)

noncomputable def certified := (X ×ˢ Y).filter
  (fun p => r p.1 + dist (w p.1) (w p.2) + r p.2 < m + m)

theorem sound_edges (z : I → Z) (err : ∀ i, dist (z i) (w i) ≤ r i) :
    certified X Y w r m ⊆ nearPairs X Y z m := by
  rintro ⟨i,j⟩ hp
  obtain ⟨h,d⟩ := mem_filter.mp hp
  refine mem_filter.mpr ⟨h,?_⟩
  change r i + dist (w i) (w j) + r j < m + m at d
  change dist (z i) (z j) < m + m
  have e := err j
  rw [dist_comm] at e
  linarith [err i, dist_triangle (z i) (w i) (w j), dist_triangle (z i) (w j) (z j)]

theorem matching_floor (M : Finset (I × I)) (sub : M ⊆ certified X Y w r m)
    (left : Set.InjOn Prod.fst (M : Set (I × I))) (right : Set.InjOn Prod.snd (M : Set (I × I)))
    (z : I → Z) (err : ∀ i, dist (z i) (w i) ≤ r i)
    (f : Z → ℝ) (hf : UnitSlope f) :
    M.card ≤ (negBad X z m f).card + (posBad Y z m f).card := by
  classical
  let U := negBad X z m f
  let V := posBad Y z m f
  let g : I × I → Sum I I := fun p =>
    if p.1 ∈ U then Sum.inl p.1 else Sum.inr p.2
  have maps : Set.MapsTo g (M : Set (I × I)) ↑(U.disjSum V) := by
    intro p hp
    obtain ⟨h,d⟩ := mem_filter.mp (sound_edges X Y w r m z err (sub hp))
    obtain ⟨hi,hj⟩ := mem_product.mp h
    have t : p.1 ∈ U ∨ p.2 ∈ V := necessary X Y z m f hf _ hi _ hj d
    by_cases e : p.1 ∈ U
    · simp [g,e]
    · simp [g,e,t.resolve_left e]
  have inj : Set.InjOn g (M : Set (I × I)) := by
    intro p hp q hq eq
    dsimp only [g] at eq
    split_ifs at eq with a b b
    · exact left hp hq (Sum.inl.inj eq)
    · exact right hp hq (Sum.inr.inj eq)
  have c := card_le_card_of_inj_on (s := M) (t := U.disjSum V) g (fun _ hp => maps hp) inj
  rw [card_disjSum] at c
  exact c

#print axioms sound_edges
#print axioms matching_floor
end WithoutReplacement

namespace WithoutReplacement
open Finset
variable {I Z : Type*} [DecidableEq I] [MetricSpace Z]

theorem observable_bound (X Y : Finset I) (w : I → Z) (r : I → ℝ) (m : ℝ)
    (M : Finset (I × I)) (sub : M ⊆ certified X Y w r m)
    {a b : ℕ} (ab : a ≤ b) (pos : 0 < b)
    (fallback : I × I) (score : List (I × I) → ℕ)
    (order : Finset (I × I) → List (I × I))
    (size : ∀ S, (order S).length = S.card)
    (inside : ∀ S, ∀ i ∈ order S, i ∈ S)
    {h : List (I × I)} {R : Finset (I × I)}
    (safe : Safe (X ×ˢ Y) (certified X Y w r m) h R) (k : ℕ) :
    let p := tickets a b (selectIndex fallback score order)
    let D := certified X Y w r m
    0 ≤ residual p D k h R ∧ residual p D k h R ≤
      if k + M.card ≤ R.card then budget ((a : ℝ) / b) M.card k R.card else 0 := by
  exact indexed_bound ab pos fallback score order size inside
    (show certified X Y w r m ⊆ X ×ˢ Y from filter_subset _ _)
    (card_le_card sub) safe k

#print axioms observable_bound
end WithoutReplacement

namespace WithoutReplacement
-- Lengths in half-units. Left observations 0 and 4, right observation 2.
theorem hidden_conflict (x y t : ℝ)
    (hx : |x| ≤ 1) (hy : |y - 4| ≤ 1) (ht : |t - 2| ≤ 1) :
    dist x t < 4 ∨ dist y t < 4 := by
  rw [Real.dist_eq, Real.dist_eq, abs_lt, abs_lt]
  obtain ⟨xl,xu⟩ := abs_le.mp hx
  obtain ⟨yl,yu⟩ := abs_le.mp hy
  obtain ⟨tl,tu⟩ := abs_le.mp ht
  rcases le_total t 2 with h | h
  · left
    constructor <;> linarith
  · right
    constructor <;> linarith

#print axioms hidden_conflict
end WithoutReplacement
