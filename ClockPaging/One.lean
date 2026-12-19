module

public import ClockPaging.Run

/-!
# Clear CLOCK against a single frame

One frame holds exactly the last request. Since a request also remains
resident in the larger cache, a hit in the small cache is a hit in both.
-/

namespace ClockPaging

private theorem keeps_request (M : Nat) (q : Ring) (p : Nat) :
    p ∈ (clockStep M q p).1.map Prod.fst := by
  unfold clockStep
  split
  · rename_i hp
    obtain ⟨u, hu, he⟩ := List.mem_map.mp hp
    exact List.mem_map.mpr ⟨_, List.mem_map.mpr ⟨u, hu, rfl⟩, by simp [he]⟩
  · split <;> simp

private theorem last_request (q : Ring) (p : Nat) (h : q.length ≤ 1) :
    ∃ b, (clockStep 1 q p).1 = [(p, b)] := by
  match q with
  | [] => exact ⟨false, rfl⟩
  | [(a, bit)] =>
    by_cases hp : p = a
    · subst a
      exact ⟨true, by simp [clockStep]⟩
    · exact ⟨false, by cases bit <;> simp [clockStep, hp]⟩
  | _ :: _ :: _ => simp at h

private theorem one_aux (M : Nat) (w : List Nat) (x : Nat) (q Q : Ring)
    (hl : q.length ≤ 1) (hs : q.map Prod.fst ⊆ Q.map Prod.fst) :
    clockPage M x Q w ≤ clockPage 1 x q w ∧
    (clockRun M Q w).2 ≤ (clockRun 1 q w).2 := by
  induction w generalizing q Q with
  | nil => exact ⟨Nat.le_refl 0, Nat.le_refl 0⟩
  | cons p w ih =>
    obtain ⟨b, hb⟩ := last_request q p hl
    have hstep : (clockStep M Q p).2 ≤ (clockStep 1 q p).2 := by
      by_cases hp : p ∈ q.map Prod.fst
      · simp [clockStep, hp, hs hp]
      · simp only [clockStep, ite_eq_right hp]
        repeat' split
        all_goals simp
    have hnext := ih (clockStep 1 q p).1 (clockStep M Q p).1
      (by simp [hb]) (by simpa [hb] using keeps_request M Q p)
    simp only [clockPage, clockRun]
    exact ⟨Nat.add_le_add (by split; exact hstep; exact Nat.le_refl _) hnext.1,
      Nat.add_le_add hstep hnext.2⟩

private theorem compare_one (M : Nat) (hM : 1 < M) (w : List Nat) (x : Nat) :
    clockPage M x [] w ≤ clockPage 1 x [] w ∧ clockMisses M w ≤ clockMisses 1 w := by
  cases w with
  | nil => exact ⟨Nat.le_refl 0, Nat.le_refl 0⟩
  | cons p w =>
    have hfill : clockStep M [] p = ([(p, false)], 1) := by
      simp [clockStep, show 0 < M by omega]
    simp only [clockPage, clockMisses, clockRun, hfill,
      show clockStep 1 [] p = ([(p, false)], 1) from rfl]
    have h := one_aux M w x [(p, false)] [(p, false)] (by simp) (by simp)
    exact ⟨Nat.add_le_add_left h.1 _, Nat.add_le_add_left h.2 _⟩

/-- **Theorem 4.1** (`pagewise`), clear CLOCK with one small frame. -/
public theorem clock_one (M : Nat) (hM : 1 < M) (w : List Nat) (x : Nat) :
    clockPage M x [] w ≤ clockPage 1 x [] w :=
  (compare_one M hM w x).1

/-- **Theorem 4.2** (`first`), impossibility of an anomaly with one small frame. -/
public theorem clock_one_total (M : Nat) (hM : 1 < M) (w : List Nat) :
    clockMisses M w ≤ clockMisses 1 w :=
  (compare_one M hM w 0).2

/-- **Theorem 4.1** (`pagewise`). One request attains equality with a positive denominator. -/
public theorem clock_one_tight (M : Nat) (hM : 1 < M) (x : Nat) :
    clockPage M x [] [x] = 1 ∧ clockPage 1 x [] [x] = 1 := by
  simp [clockPage, clockStep, show 0 < M by omega]

end ClockPaging
