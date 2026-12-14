import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.BigOperators.Group.List.Lemmas
import Mathlib.Tactic.Linarith

/- Finite comparison for the joint uniform spectrum manuscript, Lemma 3.
   B lists the fixed entries, a is the moving entry. Order is immaterial.
   Time is their total. At a switch the moving value can only drop. -/

noncomputable section
namespace Reinsert

inductive Trace : List ℝ → ℝ → List ℝ → ℝ → Prop where
  | grow (B : List ℝ) {a b : ℝ} (h : a ≤ b) : Trace B a B b
  | switch (B : List ℝ) {a b : ℝ} (h : b ≤ a) : Trace (b :: B) a (a :: B) b
  | reorder {B D : List ℝ} (a : ℝ) (h : B.Perm D) : Trace B a D a
  | chain {B C D : List ℝ} {a b c : ℝ} (left : Trace B a C b)
      (right : Trace C b D c) : Trace B a D c

def excess (B : List ℝ) (s : ℝ) : ℝ := (B.map (fun v => max (v - s) 0)).sum

/-- The excess above s after insertion into B at total mass q. -/
def test (B : List ℝ) (q s : ℝ) : ℝ :=
  excess B s + max (q - B.sum - s) 0

private theorem exchange (a b u s : ℝ) (h : b ≤ a) (hu : a + b ≤ u) :
    max (a - s) 0 + max (u - a - s) 0 ≤
    max (b - s) 0 + max (u - b - s) 0 := by
  simp only [max_def]
  split_ifs <;> linarith

private theorem reverseExchange (a b u s : ℝ) (h : b ≤ a) (hu : u ≤ a + b) :
    max (b - s) 0 + max (u - b - s) 0 ≤
    max (a - s) 0 + max (u - a - s) 0 := by
  simp only [max_def]
  split_ifs <;> linarith

theorem bounds {B D : List ℝ} {a b : ℝ} (h : Trace B a D b) :
    B.sum + a ≤ D.sum + b ∧
    (∀ q s : ℝ, D.sum + b ≤ q → test D q s ≤ test B q s) ∧
    (∀ q s : ℝ, q ≤ B.sum + a → test B q s ≤ test D q s) := by
  induction h with
  | grow B h =>
    exact ⟨add_le_add_right h _, fun _ _ _ => le_rfl, fun _ _ _ => le_rfl⟩
  | @switch B a b h =>
    refine ⟨?_, ?_, ?_⟩
    · simp only [List.sum_cons]
      linarith
    · intro q s hq
      simp only [List.sum_cons] at hq
      simp only [test, excess, List.map_cons, List.sum_cons]
      rw [show q - (a + B.sum) = q - B.sum - a by linarith,
          show q - (b + B.sum) = q - B.sum - b by linarith]
      linarith [exchange a b (q - B.sum) s h (by linarith)]
    · intro q s hq
      simp only [List.sum_cons] at hq
      simp only [test, excess, List.map_cons, List.sum_cons]
      rw [show q - (a + B.sum) = q - B.sum - a by linarith,
          show q - (b + B.sum) = q - B.sum - b by linarith]
      linarith [reverseExchange a b (q - B.sum) s h (by linarith)]
  | @reorder B D a h =>
    have he (s : ℝ) : excess B s = excess D s := (h.map _).sum_eq
    simp only [test, he, h.sum_eq, le_refl, implies_true, and_self]
  | chain _ _ ih₁ ih₂ =>
    exact ⟨ih₁.1.trans ih₂.1,
      fun q s hq => (ih₂.2.1 q s hq).trans (ih₁.2.1 q s (ih₂.1.trans hq)),
      fun q s hq => (ih₁.2.2 q s hq).trans (ih₂.2.2 q s (hq.trans ih₁.1))⟩

/-- Forward and backward comparison at the actual endpoint times. -/
theorem comparison {B D : List ℝ} {a b : ℝ} (h : Trace B a D b) (s : ℝ) :
    excess (b :: D) s ≤ excess ((D.sum + b - B.sum) :: B) s ∧
    excess (a :: B) s ≤ excess ((B.sum + a - D.sum) :: D) s := by
  have hf := (bounds h).2.1 (D.sum + b) s le_rfl
  have hr := (bounds h).2.2 (B.sum + a) s le_rfl
  simp only [test, excess, List.map_cons, List.sum_cons, add_sub_cancel_left] at hf hr ⊢
  constructor <;> linarith

#print axioms comparison
end Reinsert
