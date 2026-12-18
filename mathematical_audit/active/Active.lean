import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ActiveRisk

-- Atoms ordered by (rule flip, first error, second error), binary 000 to 111.
theorem pair_floor (a b c d e f g h δ : ℝ)
    (mass : a+b+c+d+e+f+g+h = 1)
    (hd : 0 ≤ d) (hf : 0 ≤ f) (hg : 0 ≤ g) (hh : 0 ≤ h)
    (drift : e+f+g+h ≤ δ)
    (err1 : c+d+g+h ≤ 1/10) (err2 : b+d+f+h ≤ 1/10) :
    4/5 - δ ≤ a+d+f+g := by linarith

-- Disjoint failures. Under a fair hidden orientation, each opposite
-- ordered output has weight a/2, each equal output has weight (b+c+e)/2.
theorem extreme (δ : ℝ) (lo : 0 ≤ δ) (hi : δ ≤ 4/5) :
    ∃ a b c e : ℝ, 0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ c ∧ 0 ≤ e ∧
      a+b+c+e = 1 ∧ b = 1/10 ∧ c = 1/10 ∧ e = δ ∧ a = 4/5 - δ := by
  exact ⟨4/5-δ, 1/10, 1/10, δ, by refine ⟨?_, ?_, ?_, lo, ?_, rfl, rfl, rfl, rfl⟩ <;> linarith⟩

def step (p x y : ℝ) := p*x + (1-p)*y

theorem blind (x y z w : ℝ) :
    step (4/5-3/10) ((x+y)/2) ((z+w)/2) = (x+y+z+w)/4 := by
  unfold step
  ring

-- Branches record the observed opposite/equal history.
inductive Policy where
  | stop
  | branch (p : ℝ) (yes no : Policy)

def Valid (q : ℝ) : ℕ → Policy → Prop
  | 0, .stop => True
  | n+1, .branch p l r => q ≤ p ∧ p ≤ 1 ∧ Valid q n l ∧ Valid q n r
  | _, _ => False

def risk (t : ℕ) : Policy → ℕ → ℝ
  | .stop, k => if k ≤ t then 1 else 0
  | .branch p l r, k => step p (risk t l (k+1)) (risk t r k)

def tail (t : ℕ) (q : ℝ) : ℕ → ℕ → ℝ
  | 0, k => if k ≤ t then 1 else 0
  | n+1, k => step q (tail t q n (k+1)) (tail t q n k)

theorem mono (p x y u v : ℝ) (a : 0 ≤ p) (b : p ≤ 1)
    (c : x ≤ u) (d : y ≤ v) : step p x y ≤ step p u v := by
  exact add_le_add (mul_le_mul_of_nonneg_left c a)
    (mul_le_mul_of_nonneg_left d (sub_nonneg.mpr b))

theorem decreasing (t : ℕ) (q : ℝ) (a : 0 ≤ q) (b : q ≤ 1)
    (n k : ℕ) : tail t q n (k+1) ≤ tail t q n k := by
  induction n generalizing k with
  | zero =>
    simp only [tail]
    split_ifs <;> first | norm_num; done | omega
  | succ n ih =>
    simp only [tail]
    exact mono _ _ _ _ _ a b (ih (k+1)) (ih k)

theorem adaptive_bound (t : ℕ) (q : ℝ) (a : 0 ≤ q) (b : q ≤ 1)
    (n k : ℕ) (P : Policy) (ok : Valid q n P) :
    risk t P k ≤ tail t q n k := by
  induction n generalizing k P with
  | zero => cases P <;> simp_all [Valid, risk, tail]
  | succ n ih =>
    cases P with
    | stop => simp [Valid] at ok
    | branch p l r =>
      simp only [Valid] at ok
      obtain ⟨lo, hi, hl, hr⟩ := ok
      simp only [risk, tail]
      apply le_trans (mono p _ _ _ _ (a.trans lo) hi (ih (k+1) l hl) (ih k r hr))
      unfold step
      nlinarith [mul_nonneg (sub_nonneg.mpr lo)
        (sub_nonneg.mpr (decreasing t q a b n k))]

end ActiveRisk
