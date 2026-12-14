import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Tactic.Linarith

/- The auxiliary scalar v in the local spectrum test.
   Put d = b - a, u = the next difference, g = 1 - 2*a, H = (1-a)*b - a.
   For strictness one can use a slightly larger value of H. -/
namespace LocalCut

theorem eliminate {b c d u g H : ℝ} (hb : b < 1)
    (hc : 0 ≤ c) (hc1 : c ≤ 1) (hdb : d ≤ b) (hdu : d ≤ u)
    (hu : u ≤ 1 - b) (hs : g ≤ 0 → 1 ≤ 2*b) (hh : H ≤ g*b) :
    (∃ v : ℝ, d ≤ v ∧ v ≤ u ∧ v ≤ b ∧ b ≤ c*(1-v) ∧ H ≤ g*v) ↔
      (b ≤ c*(1-d) ∧ H ≤ g*u ∧ c*H ≤ g*(c-b)) := by
  constructor
  · rintro ⟨v, hdv, hvu, hvb, hcv, hgv⟩
    refine ⟨hcv.trans (mul_le_mul_of_nonneg_left (by linarith) hc), ?_⟩
    by_cases hg : 0 ≤ g
    · constructor
      · exact hgv.trans (mul_le_mul_of_nonneg_left hvu hg)
      · linarith [mul_le_mul_of_nonneg_left hgv hc, mul_le_mul_of_nonneg_left hcv hg]
    · have hng : g ≤ 0 := le_of_not_ge hg
      have hbig := hs hng
      constructor
      · exact hh.trans (mul_le_mul_of_nonpos_left (by linarith) hng)
      · have hk : c*(1-b) ≤ b := by
          linarith [mul_le_mul_of_nonneg_right hc1 (show 0 ≤ 1-b by linarith)]
        linarith [mul_le_mul_of_nonpos_left hk hng, mul_le_mul_of_nonneg_left hh hc]
  · rintro ⟨hcd, hgu, hcg⟩
    by_cases h : H ≤ g*d
    · exact ⟨d, le_rfl, hdu, hdb, hcd, h⟩
    · have hg : 0 < g := by
        by_contra hn
        exact h (hh.trans (mul_le_mul_of_nonpos_left hdb (le_of_not_gt hn)))
      refine ⟨H/g, (le_div_iff₀ hg).2 (by linarith),
        (div_le_iff₀ hg).2 (by linarith), (div_le_iff₀ hg).2 (by linarith), ?_, ?_⟩
      · have he : H/g*g = H := div_mul_cancel₀ _ (ne_of_gt hg)
        apply (mul_le_mul_iff_left₀ hg).mp
        linarith [congrArg (fun x : ℝ => c*x) he]
      · exact le_of_eq (by rw [mul_div_cancel₀ _ (ne_of_gt hg)])

#print axioms eliminate
end LocalCut
