module

public import ClockPaging.Large
public import ClockPaging.Small

/-!
# Separation on one page

The name `x` has one small fault throughout. Between successive period
boundaries the larger hand clears a fully marked ring, evicts `x`, and
returns to the boundary state with an additional fault on `x`.
-/

namespace ClockPaging

private def word (x z : Nat) (ys : List Nat) : Nat → List Nat
  | 0 => start x z ys
  | t + 1 => word x z ys t ++ period x z ys

private theorem word_names (x z : Nat) (ys : List Nat) (t : Nat) :
    word x z ys t ⊆ x :: z :: ys := by
  have hs : scan x ys ⊆ x :: z :: ys := by
    intro y hy
    obtain ⟨a, ha, h⟩ := List.mem_flatMap.mp hy
    simp at h
    rcases h with rfl | rfl <;> simp [ha]
  induction t with
  | zero =>
    intro y hy
    simp only [word, start, List.mem_append] at hy
    exact hy.elim (by simp; grind) (fun h => hs h)
  | succ t ih =>
    intro y hy
    simp only [word, period, List.mem_append] at hy
    rcases hy with h | ((h | h) | h)
    · exact ih h
    · exact hs h
    · simp at h; grind
    · exact hs h

private theorem word_faults (m x z : Nat) (ys : List Nat) (t : Nat)
    (hm : 2 ≤ m) (hl : m ≤ ys.length) (hd : (x :: z :: ys).Nodup) :
    Protected m x ys (clockRun m [] (word x z ys t)).1 ∧
    clockPage m x [] (word x z ys t) = 1 ∧
    (clockRun (ys.length + 1) [] (word x z ys t)).1 = (x, true) :: clear ys ∧
    clockPage (ys.length + 1) x [] (word x z ys t) = t + 1 := by
  induction t with
  | zero =>
    obtain ⟨hq, hs⟩ := small_start hm hl hd
    exact ⟨hq, hs, large_start x z ys hd (Nat.le_trans hm hl)⟩
  | succ t ih =>
    obtain ⟨hq, hs, hr, hb⟩ := ih
    obtain ⟨h₁, e₁⟩ := small_period hm hl hd hq
    obtain ⟨h₂, e₂⟩ := large_period x z ys hd (Nat.le_trans hm hl)
    simp only [word, clockRun_append, clockPage_append, hr, hs, hb, e₁, e₂, Nat.add_zero]
    exact ⟨h₁, trivial, h₂, trivial⟩

/-- **Theorem 4.1** (`pagewise`), unbounded case for clear CLOCK.
For every distinguished name there is a word on at most `M + 1` names
with one small fault on it and exactly `t + 1` large faults on it. -/
public theorem clock_separation (m M : Nat) (hm : 2 ≤ m) (hM : m < M) (x t : Nat) :
    ∃ w : List Nat, w ⊆ List.range' x (M + 1) ∧
      clockPage m x [] w = 1 ∧ clockPage M x [] w = t + 1 := by
  let ys := List.range' (x + 2) (M - 1)
  have hr : List.range' x (M + 1) = x :: (x + 1) :: ys := by
    rw [show M + 1 = (M - 1) + 1 + 1 by omega]
    rfl
  have hl : ys.length + 1 = M := by simp [ys]; omega
  have hd : (x :: (x + 1) :: ys).Nodup := hr ▸ List.nodup_range'
  have h := word_faults m x (x + 1) ys t hm (by omega) hd
  exact ⟨word x (x + 1) ys t, hr.symm ▸ word_names x (x + 1) ys t, h.2.1, hl ▸ h.2.2.2⟩

end ClockPaging
