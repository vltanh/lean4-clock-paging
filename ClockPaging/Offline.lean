module

public import ClockPaging.Run

/-!
# Comparison with a clairvoyant demand cache

In the periodic word of Section 2.3, the offline cache can keep page
zero throughout. Each of the subwords `[1, 2, 0]` and `[2, 2, 1, 0, 1]`
needs a miss even with the best initial choice of residents.
-/

namespace ClockPaging

private def block : List Nat := [1, 2, 0, 2, 2, 1, 0, 1]

private theorem online (t : Nat) :
    clockMisses 2 ([0, 1] ++ (List.replicate t block).flatten) = 2 + 6 * t := by
  let q : Ring := [(0, false), (1, false)]
  have fill : clockRun 2 [] [0, 1] = (q, 2) := by decide +kernel
  have step : clockRun 2 q block = (q, 6) := by decide +kernel
  have run : (clockRun 2 q (List.replicate t block).flatten).2 = 6 * t := by
    induction t with
    | zero => rfl
    | succ t ih =>
      rw [List.replicate_succ, List.flatten_cons, clockRun_append]
      simp [step, ih, Nat.mul_succ, Nat.add_comm]
  simp only [clockMisses, clockRun_append, fill, run]

private theorem protect_zero (t : Nat) :
    demandCost 2 [1, 0] (List.replicate t block).flatten (2 * t) := by
  induction t with
  | zero => simp [demandCost]
  | succ t ih =>
    rw [List.replicate_succ, List.flatten_cons, Nat.mul_succ]
    refine ⟨2 * t + 1, rfl, 1, by simp, ?_⟩
    refine ⟨2 * t, rfl, 2, by simp, ?_⟩
    exact ih

/-- An interval charged no misses uses only the residents at its start. -/
private theorem cut {q u v : List Nat} {k j : Nat} (hq : q.length ≤ k)
    (h : demandCost k q (u ++ v) j) :
    ∃ r i, r.length ≤ k ∧ demandCost k r v i ∧ i ≤ j ∧ (i = j → u ⊆ q) := by
  induction u generalizing q j with
  | nil => exact ⟨q, j, hq, h, Nat.le_refl _, by simp⟩
  | cons p u ih =>
    rw [List.cons_append, demandCost] at h
    split at h
    next hp =>
      obtain ⟨r, i, hr, hv, hi, he⟩ := ih hq h
      exact ⟨r, i, hr, hv, hi, fun e => List.cons_subset.mpr ⟨hp, he e⟩⟩
    next =>
      obtain ⟨l, rfl, hl⟩ := h
      have next_cost : ∃ s : List Nat, s.length ≤ k ∧ demandCost k s (u ++ v) l := by
        split at hl
        next hf => exact ⟨p :: q, by simp; omega, hl⟩
        next =>
          obtain ⟨y, hy, hs⟩ := hl
          have pos := List.length_pos_iff.mpr (List.ne_nil_of_mem hy)
          exact ⟨_, by rw [List.length_cons, List.length_erase_of_mem hy]; omega, hs⟩
      obtain ⟨s, hs, hc⟩ := next_cost
      obtain ⟨r, i, hr, hv, hi, _⟩ := ih hs hc
      exact ⟨r, i, hr, hv, by omega, fun e => False.elim (by omega)⟩

private theorem compulsory {q u v : List Nat} {j : Nat} (hq : q.length ≤ 2)
    (hu : [0, 1, 2] ⊆ u) (h : demandCost 2 q (u ++ v) j) :
    ∃ r i, r.length ≤ 2 ∧ demandCost 2 r v i ∧ i < j := by
  obtain ⟨r, i, hr, hv, hi, he⟩ := cut hq h
  refine ⟨r, i, hr, hv, Nat.lt_of_le_of_ne hi ?_⟩
  intro e
  have hnd : [0, 1, 2].Nodup := by decide
  have : 3 ≤ q.length := hnd.length_le_of_subset (hu.trans (he e))
  omega

private theorem minimum {q : List Nat} {j : Nat} (t : Nat) (hq : q.length ≤ 2)
    (h : demandCost 2 q (List.replicate t block).flatten j) : 2 * t ≤ j := by
  induction t generalizing q j with
  | zero => simp
  | succ t ih =>
    rw [List.replicate_succ, List.flatten_cons,
      show block = [1, 2, 0] ++ [2, 2, 1, 0, 1] from rfl, List.append_assoc] at h
    obtain ⟨r, i, hr, hv, hi⟩ := compulsory hq (by decide) h
    obtain ⟨s, l, hs, hw, hl⟩ := compulsory hr (by decide) hv
    have := ih hs hw
    omega

/-- **Section 2.3.** Clear CLOCK and the offline minimum on the same word. -/
public theorem offline_cycle (t : Nat) :
    let w := [0, 1] ++ (List.replicate t [1, 2, 0, 2, 2, 1, 0, 1]).flatten
    clockMisses 2 w = 2 + 6 * t ∧ demandCost 2 [] w (2 + 2 * t) ∧
      (∀ j, demandCost 2 [] w j → 2 + 2 * t ≤ j) := by
  refine ⟨online t, ?_, ?_⟩
  · simp [demandCost]
    exact ⟨2 * t + 1, by omega, 2 * t, rfl, protect_zero t⟩
  · intro j hj
    simp [demandCost] at hj
    obtain ⟨a, rfl, b, rfl, hb⟩ := hj
    have := minimum t (q := [1, 0]) (by decide) hb
    omega

/-- **Section 2.3.** A factor of two fails for clear CLOCK even with an arbitrary
nonnegative additive constant. -/
public theorem offline_not_two (a : Nat) :
    ∃ w j, demandCost 2 [] w j ∧ 2 * j + a < clockMisses 2 w := by
  obtain ⟨hc, h, _⟩ := offline_cycle (a + 2)
  exact ⟨_, _, h, by rw [hc]; omega⟩

end ClockPaging
