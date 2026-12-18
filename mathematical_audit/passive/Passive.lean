import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

open Finset
namespace PassiveRisk
noncomputable section

variable {K : Type*} [Fintype K] [Nonempty K] [DecidableEq K]
variable {I J : Type*} [Fintype I] [Nonempty I] [Fintype J] [Nonempty J]

def av (g : I → ℝ) : ℝ := (∑ i, g i) / Fintype.card I

theorem av_const (c : ℝ) : av (fun _ : I => c) = c := by
  have hc : (Fintype.card I : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  simp [av, mul_div_cancel_left₀, hc]

theorem av_le {f g : I → ℝ} (h : ∀ i, f i ≤ g i) : av f ≤ av g := by
  exact div_le_div_of_nonneg_right (sum_le_sum fun i _ => h i) (Nat.cast_nonneg _)

theorem av_add (f g : I → ℝ) : av (fun i => f i + g i) = av f + av g := by
  simp only [av, sum_add_distrib, add_div]

theorem av_div (f : I → ℝ) (c : ℝ) : av (fun i => f i / c) = av f / c := by
  simp only [av, ← Finset.sum_div]
  ring

theorem commute (f : I → J → ℝ) :
    av (fun i => av (f i)) = av (fun j => av fun i => f i j) := by
  simp only [av, ← Finset.sum_div]
  rw [Finset.sum_comm]
  ring

def flipAt (k : K) (f : K → Bool) (x : K) := if x = k then !(f x) else f x

theorem flip_twice (k : K) : Function.Involutive (flipAt k) := by
  intro f
  funext x
  by_cases h : x = k <;> simp [flipAt,h]

theorem flip_avg (k : K) (g : (K → Bool) → ℝ) :
    av (fun f => g (flipAt k f)) = av g := by
  unfold av
  rw [show (∑ f, g (flipAt k f)) = ∑ f, g f from
    Equiv.sum_comp (Equiv.ofBijective (flipAt k) (flip_twice k).bijective) g]

def mix (p a b : ℝ) := p*a+(1-p)*b
def prob (f : K → Bool) (k : K) : ℝ := if f k then 9/10 else 1/10
abbrev History (K : Type*) := List (K × Bool)

-- Distribution of n iid key/response pairs. D is the probability of reporting a defect.
def audit (p : K → ℝ) : ℕ → (History K → ℝ) → ℝ
  | 0, D => D []
  | n+1, D => av fun k => mix (p k)
      (audit p n (fun h => D ((k,true)::h)))
      (audit p n (fun h => D ((k,false)::h)))

theorem inside (f : K → Bool) (n : ℕ) (D : History K → ℝ)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1) :
    0 ≤ audit (prob f) n D ∧ audit (prob f) n D ≤ 1 := by
  induction n generalizing D with
  | zero => exact ok []
  | succ n ih =>
    rw [audit]
    have h : ∀ k : K, ∀ b : Bool, 0 ≤ audit (prob f) n (fun s => D ((k,b)::s)) ∧
        audit (prob f) n (fun s => D ((k,b)::s)) ≤ 1 :=
      fun k b => ih _ (fun s => ok ((k,b)::s))
    constructor
    · rw [← av_const (I:=K) 0]
      apply av_le
      intro k
      unfold mix
      rw [prob]
      split <;> linarith [h k true, h k false]
    · rw [← av_const (I:=K) 1]
      apply av_le
      intro k
      unfold mix
      rw [prob]
      split <;> linarith [h k true, h k false]

def delta (K : Type*) [Fintype K] (n : ℕ) : ℝ := (4/5:ℝ)*n/Fintype.card K

theorem flip_cost (k : K) (n : ℕ) (f : K → Bool) (D : History K → ℝ)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1) :
    audit (prob f) n D ≤ audit (prob (flipAt k f)) n D + delta K n := by
  induction n generalizing D with
  | zero => simp [audit,delta]
  | succ n ih =>
    let e := fun x => if x = k then (4/5:ℝ) else 0
    have budget : delta K (n+1) = av (fun _ : K => delta K n) + av e := by
      rw [av_const]
      simp [av,e,delta]
      ring
    rw [audit, audit, budget, ← av_add, ← av_add]
    apply av_le
    intro x
    have ht := ih (fun s => D ((x,true)::s)) (fun s => ok _)
    have hf := ih (fun s => D ((x,false)::s)) (fun s => ok _)
    have bt := inside (flipAt k f) n (fun s => D ((x,true)::s)) (fun s => ok _)
    have bf := inside (flipAt k f) n (fun s => D ((x,false)::s)) (fun s => ok _)
    unfold mix
    rw [prob,prob]
    by_cases h : x = k
    · simp only [e,show flipAt k f x = !(f x) by simp [flipAt,h],if_pos h]
      cases f x <;> simp only [Bool.not_true,Bool.not_false, Bool.false_eq_true,if_true,if_false] <;> linarith
    · simp only [e,show flipAt k f x = f x by simp [flipAt,h],if_neg h]
      split <;> linarith

theorem one_step (k : K) (A B : (K → Bool) → ℝ) (d : ℝ)
    (ha : ∀ f, A f ≤ A (flipAt k f) + d)
    (hb : ∀ f, B f ≤ B (flipAt k f) + d) :
    (av A + av B)/2 ≤ av (fun f => mix (prob f k) (A f) (B f)) + (2/5)*d := by
  let L := fun f => mix (prob f k) (A f) (B f)
  have both : ∀ f, (A f + B f) + (A (flipAt k f) + B (flipAt k f)) ≤
      (L f + L (flipAt k f))*2 + (8/5)*d := by
    intro f
    have ha' := ha (flipAt k f)
    have hb' := hb (flipAt k f)
    rw [flip_twice k f] at ha' hb'
    change _ ≤ (mix (prob f k) _ _ + mix (prob (flipAt k f) k) _ _)*2 + _
    unfold mix
    rw [prob,prob]
    simp only [show flipAt k f k = !(f k) by simp [flipAt]]
    cases f k <;> norm_num <;> linarith [ha f,hb f]
  have h := av_le both
  simp only [av_add,flip_avg,av_const] at h
  have two : av (fun f => (L f + L (flipAt k f))*2) = av L + av L + (av L + av L) := by
    simp only [mul_two,av_add,flip_avg]
  rw [two] at h
  change _ ≤ av L + _
  linarith

def budget (K : Type*) [Fintype K] (n : ℕ) : ℝ :=
  (8/25:ℝ) * n * (n-1 : ℝ) / (2 * Fintype.card K)

theorem step_budget (n : ℕ) :
    budget K (n+1) = budget K n + (2/5)*delta K n := by
  unfold budget delta
  push_cast
  ring

theorem passive (n : ℕ) (D : History K → ℝ)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1) :
    audit (fun _ => 1/2) n D ≤
      av (fun f => audit (prob f) n D) + budget K n := by
  induction n generalizing D with
  | zero => simp [audit, av_const, budget]
  | succ n ih =>
    let T := fun (k : K) (b : Bool) (s : History K) => D ((k,b)::s)
    let L := fun k b f => audit (prob f) n (T k b)
    have h : ∀ k : K,
        mix (1/2) (audit (fun _ => 1/2) n (T k true))
          (audit (fun _ => 1/2) n (T k false)) ≤
        av (fun f => mix (prob f k) (L k true f) (L k false f)) + budget K (n+1) := by
      intro k
      have ind : ∀ b, audit (fun _ => 1/2) n (T k b) ≤ av (L k b) + budget K n :=
        fun b => ih (T k b) (fun _ => ok _)
      have hc : ∀ b f, L k b f ≤ L k b (flipAt k f) + delta K n :=
        fun b f => flip_cost k n f (T k b) (fun _ => ok _)
      have hs := one_step k (L k true) (L k false) (delta K n) (hc true) (hc false)
      rw [step_budget]
      rw [mix]
      linarith [ind true,ind false]
    have bound := av_le h
    rw [av_add, av_const, commute] at bound
    exact bound

theorem passive_cap (n : ℕ) (D : History K → ℝ)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1) (α : ℝ)
    (cap : ∀ f, audit (prob f) n D ≤ α) :
    audit (fun _ => 1/2) n D ≤ α + budget K n := by
  have h := av_le cap
  rw [av_const] at h
  exact le_trans (passive n D ok) (add_le_add_right h _)

theorem finite_cap (D : History K → ℝ) (size : Fintype.card K = 2^24)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1)
    (cap : ∀ f, audit (prob f) 512 D ≤ 1/20) :
    audit (fun _ => 1/2) 512 D ≤ 10751/204800 := by
  apply le_trans (passive_cap 512 D ok (1/20) cap)
  unfold budget
  rw [size]
  norm_num


-- Auxiliary observations such as the entire independent sign sequence.
-- The cap is averaged over J; no pointwise error guarantee given J is required.
theorem auxiliary_cap (n : ℕ) (D : J → History K → ℝ)
    (ok : ∀ j h, 0 ≤ D j h ∧ D j h ≤ 1) (α : ℝ)
    (cap : ∀ f, av (fun j => audit (prob f) n (D j)) ≤ α) :
    av (fun j => audit (fun _ => 1/2) n (D j)) ≤ α + budget K n := by
  have bound := av_le (fun j => passive n (D j) (ok j))
  rw [av_add, av_const, commute] at bound
  have h := av_le cap
  rw [av_const] at h
  exact le_trans bound (add_le_add_right h _)

theorem signed_cap (D : (Fin 512 → Bool) → History K → ℝ)
    (size : Fintype.card K = 2^24)
    (ok : ∀ j h, 0 ≤ D j h ∧ D j h ≤ 1)
    (cap : ∀ f, av (fun j => audit (prob f) 512 (D j)) ≤ 1/20) :
    av (fun j => audit (fun _ => 1/2) 512 (D j)) ≤ 10751/204800 := by
  apply le_trans (auxiliary_cap 512 D ok (1/20) cap)
  unfold budget
  rw [size]
  norm_num

#print axioms av_const
#print axioms av_le
#print axioms av_add
#print axioms av_div
#print axioms commute
#print axioms flip_twice
#print axioms flip_avg
#print axioms inside
#print axioms flip_cost
#print axioms one_step
#print axioms step_budget
#print axioms passive
#print axioms passive_cap
#print axioms finite_cap
#print axioms auxiliary_cap
#print axioms signed_cap
-- Product of signs is XOR when false codes +1. The transformation is invertible.
def recover (S R : Bool) := xor S R

theorem recover_label (S Y : Bool) : recover S (recover S Y) = Y := by
  cases S <;> cases Y <;> rfl

-- Any rule on all observed triples. The list is generated at length n.
def observed (s : Fin 512 → Bool) (h : History K) : List (K × Bool × Bool) :=
  (h.zip (List.ofFn s)).map fun z => (z.1.1,z.2,recover z.2 z.1.2)

theorem raw_cap (D : List (K × Bool × Bool) → ℝ)
    (size : Fintype.card K = 2^24)
    (ok : ∀ h, 0 ≤ D h ∧ D h ≤ 1)
    (cap : ∀ f, av (fun s => audit (prob f) 512 (fun h => D (observed s h))) ≤ 1/20) :
    av (fun s => audit (fun _ => 1/2) 512 (fun h => D (observed s h))) ≤ 10751/204800 :=
  signed_cap (fun s h => D (observed s h)) size (fun _ _ => ok _) cap

-- An exact witness: report a defect on a repeated context with differing responses.
def mismatch : History K → ℝ
  | [(k,b),(l,c)] => if k = l ∧ b ≠ c then 1 else 0
  | _ => 0

theorem mismatch_rate (p : K → ℝ) (c : ℝ)
    (localRate : ∀ k, 2 * p k * (1 - p k) = c) :
    audit p 2 mismatch = c / Fintype.card K := by
  have branch : ∀ k : K, ∀ b : Bool, audit p 1 (fun s => mismatch ((k,b)::s)) =
      (if b then 1 - p k else p k) / Fintype.card K := by
    intro k b
    rw [audit, av]
    rw [Finset.sum_eq_single k]
    · cases b <;> simp [audit, mismatch, mix]
    · intro l _ ne
      simp [audit, mismatch, mix, Ne.symm ne]
    · simp
  rw [audit, ← av_const (I:=K) (c / Fintype.card K)]
  congr 1
  funext k
  rw [branch k true, branch k false]
  simp only [if_true,Bool.false_eq_true,if_false,mix]
  rw [← localRate k]
  ring

theorem tight_two (f : K → Bool) :
    audit (fun _ => 1/2) 2 (mismatch (K:=K)) =
      audit (prob f) 2 mismatch + budget K 2 := by
  rw [mismatch_rate _ (1/2) (by intro _; norm_num)]
  rw [mismatch_rate _ (9/50) (by intro k; unfold prob; split <;> norm_num)]
  unfold budget
  push_cast
  ring

#print axioms recover_label
#print axioms raw_cap
#print axioms mismatch_rate
#print axioms tight_two
end
end PassiveRisk
