import PRNG.LawOperations
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real

open PRNG.FiniteLaw
open scoped BigOperators
noncomputable section
namespace LM10

abbrev Vec (A : Type) := A → ℝ
abbrev Mat (A B : Type) := B → A → ℝ
abbrev D := Fin 576
abbrev F := Fin 1536
abbrev Vocab := Fin 49152
abbrev KV := Fin 3
abbrev Head := KV × Fin 3
abbrev Channel := Fin 32 × Bool
abbrev State := ℕ → Vec D

def dot {A : Type} [Fintype A] (x y : Vec A) : ℝ := ∑ i, x i * y i

def linear {A B : Type} [Fintype A] (w : Mat A B) (x : Vec A) : Vec B :=
  fun i => dot (w i) x

def rms (w x : Vec D) : Vec D :=
  fun i => w i * x i / Real.sqrt (dot x x / 576 + 1/100000)

def silu (x : ℝ) : ℝ := x / (1 + Real.exp (-x))

def angle (t : ℕ) (j : Fin 32) : ℝ :=
  (t : ℝ) / Real.rpow 100000 ((j.val : ℝ)/32)

-- False denotes the first half, True the second half.
def rope (t : ℕ) (x : Vec Channel) : Vec Channel :=
  fun c => let a := angle t c.1
           x c * Real.cos a +
             (if c.2 then x (c.1,false) else -x (c.1,true)) * Real.sin a

def softmax {A : Type} [Fintype A] (first : A) (s : Vec A) : Law A where
  mass i := Real.exp (s i) / ∑ j, Real.exp (s j)
  nonneg i := div_nonneg (Real.exp_pos _).le
    (Finset.sum_nonneg fun j _ => (Real.exp_pos _).le)
  total := by
    rw [← Finset.sum_div]
    exact div_self (Finset.sum_pos (fun j _ => Real.exp_pos (s j))
      ⟨first, Finset.mem_univ _⟩).ne'

structure Block where
  pre : Vec D
  post : Vec D
  query : Head → Mat D Channel
  key : KV → Mat D Channel
  value : KV → Mat D Channel
  output : Mat (Head × Channel) D
  gate : Mat D F
  up : Mat D F
  down : Mat F D

def weights (w : Block) (src : State) (x : Vec D) (t : ℕ) (h : Head) :
    Law (Fin (t+1)) :=
  let q := rope t (linear (w.query h) (rms w.pre x))
  softmax ⟨0, Nat.zero_lt_succ t⟩ fun j =>
    dot q (rope j.val (linear (w.key h.1) (rms w.pre (src j.val)))) / 8

def attend (w : Block) (src : State) (x : Vec D) (t : ℕ) : Vec (Head × Channel) :=
  fun hc => expectation (weights w src x t hc.1) fun j =>
    linear (w.value hc.1.1) (rms w.pre (src j.val)) hc.2

def ffn (w : Block) (u : Vec D) : Vec D :=
  linear w.down fun i => silu (linear w.gate u i) * linear w.up u i

def row (w : Block) (src : State) (x : Vec D) (t : ℕ) : Vec D :=
  let r := x + linear w.output (attend w src x t)
  r + ffn w (rms w.post r)

def block (w : Block) (src : State) : State :=
  fun t => row w src (src t) t

structure Decoder where
  embedding : Vocab → Vec D
  layers : Fin 30 → Block
  finalNorm : Vec D

def trunk (m : Decoder) (tokens : ℕ → Vocab) : State :=
  (List.finRange 30).foldl (fun x i => block (m.layers i) x)
    (fun t => m.embedding (tokens t))

def logits (m : Decoder) (x : Vec D) : Vec Vocab :=
  linear m.embedding (rms m.finalNorm x)

def predict (m : Decoder) (tokens : ℕ → Vocab) (t : ℕ) : Law Vocab :=
  softmax 0 (logits m (trunk m tokens t))

def nll (m : Decoder) (tokens : ℕ → Vocab) (t : ℕ) : ℝ :=
  -Real.log ((predict m tokens t).mass (tokens (t+1)))

-- Gather queries and residuals; do not gather the K/V sources.
def selected {A : Type} (w : Block) (src : State) (pos : A → ℕ) : A → Vec D :=
  fun i => row w src ((src ∘ pos) i) (pos i)

theorem selected_exact {A : Type} (w : Block) (src : State) (pos : A → ℕ) :
    selected w src pos = block w src ∘ pos := rfl

theorem selected_loss {A T : Type} [Fintype A] [Fintype T]
    (μ : Law A) (idx : A → T) (pos : T → ℕ) (w : Block) (src : State)
    (loss : T → Vec D → ℝ) :
    expectation μ (fun i => loss (idx i) (selected w src (pos ∘ idx) i)) =
    expectation (PRNG.FiniteLaw.map μ idx) (fun j => loss j (block w src (pos j))) := by
  rw [expectation_map]
  rfl

theorem value_stability {A : Type} [Fintype A] (p q : Law A)
    (v : Vec A) (a b : ℝ) (lo : ∀ i, a ≤ v i) (hi : ∀ i, v i ≤ b) :
    |expectation p v - expectation q v| ≤ (b-a)*tv p q :=
  expectation_tv_bound p q v a b lo hi

theorem visible_positive (w : Block) (src : State) (x : Vec D)
    (t : ℕ) (h : Head) (j : Fin (t+1)) : 0 < (weights w src x t h).mass j := by
  unfold weights softmax
  exact div_pos (Real.exp_pos _) (Finset.sum_pos (fun _ _ => Real.exp_pos _)
    ⟨j, Finset.mem_univ _⟩)

theorem drop_prefix_counterexample :
    ((1:ℝ)*0 + 1*2)/(1+1) ≠ 2 := by norm_num

#print axioms selected_exact
#print axioms selected_loss
#print axioms value_stability
#print axioms visible_positive
#print axioms drop_prefix_counterexample
end LM10

namespace LM10
open PRNG.FiniteLaw

-- Equal prefixes suffice even if every subsequent input is changed.
theorem row_causal (w : Block) (s r : State) (t : ℕ)
    (same : ∀ j ≤ t, s j = r j) : block w s t = block w r t := by
  have att : attend w s (s t) t = attend w r (r t) t := by
    funext hc
    have q : weights w s (s t) t hc.1 = weights w r (r t) t hc.1 := by
      unfold weights
      rw [same t le_rfl]
      apply congrArg (softmax (A := Fin (t+1)) ⟨0, Nat.zero_lt_succ t⟩)
      funext j
      rw [same j.val (Nat.le_of_lt_succ j.isLt)]
    unfold attend
    rw [q]
    apply congrArg (expectation (weights w r (r t) t hc.1))
    funext j
    rw [same j.val (Nat.le_of_lt_succ j.isLt)]
  unfold block row
  rw [att, same t le_rfl]

theorem stack_causal (m : Decoder) (layers : List (Fin 30)) (t : ℕ)
    (s r : State) (same : ∀ j ≤ t, s j = r j) :
    ∀ j ≤ t, layers.foldl (fun x i => block (m.layers i) x) s j =
             layers.foldl (fun x i => block (m.layers i) x) r j := by
  induction layers generalizing s r with
  | nil => exact same
  | cons i _rest ih =>
    apply ih
    intro j hj
    exact row_causal _ _ _ j (fun k hk => same k (hk.trans hj))

theorem predict_causal (m : Decoder) (u v : ℕ → Vocab) (t : ℕ)
    (same : ∀ j ≤ t, u j = v j) : predict m u t = predict m v t := by
  have eq : trunk m u t = trunk m v t :=
    stack_causal m (List.finRange 30) t _ _
      (fun j hj => congrArg m.embedding (same j hj)) t le_rfl
  unfold predict
  rw [eq]

#print axioms row_causal
#print axioms stack_causal
#print axioms predict_causal
end LM10

namespace LM10
open PRNG.FiniteLaw

-- A certificate for pruning at fixed values, one output coordinate.
-- The input decomposition is a hypothesis, not a cheap mass estimator.
theorem drop_bound {A : Type} [Fintype A] (full keep lost : Law A)
    (v : Vec A) (a b δ : ℝ) (hd : 0 ≤ δ)
    (mix : ∀ i, full.mass i = (1-δ)*keep.mass i + δ*lost.mass i)
    (lo : ∀ i, a ≤ v i) (hi : ∀ i, v i ≤ b) :
    |expectation full v - expectation keep v| ≤ δ*(b-a) := by
  have eq : expectation full v - expectation keep v =
      δ*(expectation lost v - expectation keep v) := by
    unfold expectation
    simp only [mix, add_mul, mul_assoc, Finset.sum_add_distrib, ← Finset.mul_sum]
    ring
  have hab : 0 ≤ b-a := by
    have low := expectation_mono keep (fun _ => a) v lo
    have high := expectation_mono keep v (fun _ => b) hi
    rw [expectation_const] at low high
    exact sub_nonneg.mpr (low.trans high)
  rw [eq, abs_mul, abs_of_nonneg hd]
  apply mul_le_mul_of_nonneg_left _ hd
  exact (value_stability lost keep v a b lo hi).trans
    (mul_le_of_le_one_right hab (tv_le_one lost keep))

#print axioms drop_bound
end LM10
