module

public import ClockPaging.Offline

/-!
# Equal capacities of two against offline paging

A reserve bounds the CLOCK misses available before the comparator has
to miss again. When the tail page is outside the comparator the bound is
two plus the tail bit. With a shared tail and a private head it is one
plus the head bit. If all residents agree the bound is zero.
-/

namespace ClockPaging

private def reserve (r : List Nat) : Ring → Nat
  | [(a, b), (c, d)] =>
    if c ∈ r then
      if a ∈ r then 0 else if b then 2 else 1
    else if d then 3 else 2
  | _ => 0

private def Full (q : Ring) : Prop := ∃ (a c : Nat) (b d : Bool), q = [(a, b), (c, d)] ∧ a ≠ c

private theorem recharge {q : Ring} (hq : Full q) (r : List Nat) : reserve r q ≤ 3 := by
  obtain ⟨a, c, b, d, rfl, _⟩ := hq
  rw [reserve]
  split <;> split <;> first | decide | split <;> decide

private theorem spend {r : List Nat} {q : Ring} {y : Nat}
    (hr : r.length = 2) (hq : Full q) (hy : y ∈ r) :
    Full (clockStep 2 q y).1 ∧
      (clockStep 2 q y).2 + reserve r (clockStep 2 q y).1 ≤ reserve r q := by
  obtain ⟨a, c, b, d, rfl, hac⟩ := hq
  by_cases hya : y = a
  · subst y
    simp only [clockStep, List.map_cons, List.mem_cons, true_or, ↓reduceIte,
      Ne.symm hac, List.map_nil, Nat.zero_add]
    exact ⟨⟨a, c, true, d, rfl, hac⟩, by simp [reserve, hy]⟩
  by_cases hyc : y = c
  · subst y
    simp only [clockStep, List.map_cons, List.mem_cons, true_or, or_true, ↓reduceIte, hac,
      List.map_nil, Nat.zero_add]
    exact ⟨⟨a, c, b, true, rfl, hac⟩, by simp [reserve, hy]⟩
  have outside (hc : c ∈ r) : a ∉ r := by
    intro ha
    have nd : [y, a, c].Nodup := by simp [hya, hyc, hac]
    have : 3 ≤ r.length := nd.length_le_of_subset (by simp [hy, ha, hc])
    omega
  cases b <;> cases d <;>
    simp [clockStep, hya, hyc, reserve, hy] <;>
    constructor
  all_goals
    first
    | exact ⟨_, _, _, _, rfl, Ne.symm hyc⟩
    | exact ⟨_, _, _, _, rfl, Ne.symm hya⟩
    | by_cases hc : c ∈ r
      · simp [hc, outside hc]
      · simp [hc] <;> split <;> decide

private theorem steady {r : List Nat} {q : Ring} {j : Nat} {w : List Nat}
    (hr : r.length = 2) (hq : Full q) (h : demandCost 2 r w j) :
    (clockRun 2 q w).2 ≤ 3 * j + reserve r q := by
  induction w generalizing q r j with
  | nil => simp [clockRun]
  | cons y w ih =>
    simp only [clockRun]
    rw [demandCost] at h
    split at h
    next hy =>
      obtain ⟨hq', hc⟩ := spend hr hq hy
      have := ih hr hq' h
      omega
    next =>
      obtain ⟨i, rfl, hi⟩ := h
      rw [ite_eq_right (by omega : ¬r.length < 2)] at hi
      obtain ⟨v, hv, hrest⟩ := hi
      have hr' : (y :: r.erase v).length = 2 := by
        rw [List.length_cons, List.length_erase_of_mem hv, hr]
      obtain ⟨hq', hc⟩ := spend hr' hq List.mem_cons_self
      have ht := ih hr' hq' hrest
      have := recharge hq (y :: r.erase v)
      omega

private theorem one {a : Nat} {b : Bool} {j : Nat} {w : List Nat}
    (h : demandCost 2 [a] w j) : (clockRun 2 [(a, b)] w).2 ≤ j + 2 * (j - 1) := by
  induction w generalizing b j with
  | nil => simp [clockRun]
  | cons y w ih =>
    simp only [clockRun]
    by_cases hya : y = a
    · subst y
      rw [demandCost, ite_eq_left List.mem_cons_self] at h
      simpa [clockStep] using ih (b := true) h
    · rw [demandCost, ite_eq_right (by simp [hya] : y ∉ [a])] at h
      obtain ⟨i, rfl, hi⟩ := h
      have hq : Full [(a, b), (y, false)] := ⟨a, y, b, false, rfl, Ne.symm hya⟩
      have hs := steady (r := [y, a]) (j := i) (w := w) rfl hq hi
      simp [reserve] at hs
      simp [clockStep, hya]
      omega

/-- **Theorem 5.1** (`opt`), upper bound for two frames and clear insertion. -/
public theorem offline_upper (w : List Nat) (j : Nat) (h : demandCost 2 [] w j) :
    clockMisses 2 w ≤ j + 2 * (j - 2) := by
  cases w with
  | nil => simp [clockMisses, clockRun]
  | cons y w =>
    rw [demandCost, ite_eq_right (List.not_mem_nil)] at h
    obtain ⟨i, rfl, hi⟩ := h
    have hs := one (a := y) (b := false) (w := w) (j := i) hi
    simp [clockMisses, clockRun, clockStep]
    omega

/-- A half-period exchanges the roles of pages one and two. -/
private def rounds (a b : Nat) : Nat → List Nat
  | 0 => []
  | n + 1 => [a, b, 0, b] ++ rounds b a n

private theorem exact_rounds (n a b : Nat)
    (hab : (a = 1 ∧ b = 2) ∨ (a = 2 ∧ b = 1)) :
    (∀ x ∈ rounds a b n, x < 3) ∧ demandCost 2 [a, 0] (rounds a b n) n ∧
    (clockRun 2 [(0, false), (a, false)] (rounds a b n)).2 = 3 * n := by
  induction n generalizing a b with
  | zero => simp [rounds, demandCost, clockRun]
  | succ n ih =>
    have step : clockRun 2 [(0, false), (a, false)] [a, b, 0, b] =
        ([(0, false), (b, false)], 3) := by
      rcases hab with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> decide +kernel
    obtain ⟨hn, hc, hr⟩ := ih b a (by omega)
    rw [rounds]
    refine ⟨?_, ?_, ?_⟩
    · intro x hx
      rcases List.mem_append.mp hx with h | h
      · simp at h; omega
      exact hn x h
    · rw [List.cons_append, demandCost, ite_eq_left List.mem_cons_self,
        List.cons_append, demandCost, ite_eq_right (by simp; omega : b ∉ [a, 0])]
      refine ⟨n, rfl, a, by simp, ?_⟩
      rw [List.erase_cons_head, List.cons_append, demandCost, ite_eq_left (by simp),
        List.cons_append, demandCost, ite_eq_left List.mem_cons_self]
      exact hc
    · rw [clockRun_append]
      simp [step, hr, Nat.mul_succ, Nat.add_comm]

/-- **Theorem 5.1** (`opt`), exact attainment with three page names. -/
public theorem offline_attain (j : Nat) :
    ∃ w : List Nat, (∀ x ∈ w, x < 3) ∧ demandCost 2 [] w j ∧
      clockMisses 2 w = j + 2 * (j - 2) ∧ (∀ i, demandCost 2 [] w i → j ≤ i) := by
  match j with
  | 0 => exact ⟨[], by simp [clockMisses, clockRun, demandCost]⟩
  | 1 =>
    refine ⟨[0], by simp, ?_, rfl, ?_⟩
    · exact ⟨0, rfl, rfl⟩
    · intro i hi
      obtain ⟨a, rfl, _⟩ := hi
      omega
  | n + 2 =>
    obtain ⟨hn, hc, hr⟩ := exact_rounds n 1 2 (by decide)
    have hrun : clockMisses 2 ([0, 1] ++ rounds 1 2 n) = n + 2 + 2 * (n + 2 - 2) := by
      have fill : clockRun 2 [] [0, 1] = ([(0, false), (1, false)], 2) := by decide +kernel
      simp only [clockMisses, clockRun_append, fill, hr]
      omega
    refine ⟨[0, 1] ++ rounds 1 2 n, ?_, ?_, hrun, ?_⟩
    · intro x hx
      rcases List.mem_append.mp hx with h | h
      · simp at h; omega
      exact hn x h
    · exact ⟨n + 1, rfl, n, rfl, hc⟩
    · intro i hi
      have := offline_upper _ _ hi
      omega

/-- **Theorem 5.1** (`opt`), characterization of the ratio by its
rational upper bounds. Both caches start empty with two slots. -/
public theorem offline_ratio (a b : Nat) :
    (∀ w j, demandCost 2 [] w j → b * clockMisses 2 w ≤ a * j) ↔ 3 * b ≤ a := by
  constructor
  · intro bound
    let j := 4 * b + 2
    obtain ⟨w, _, hc, he, _⟩ := offline_attain j
    have h := bound w j hc
    rw [he] at h
    apply Nat.le_of_not_lt
    intro hlt
    have hlow := Nat.mul_le_mul_right j (show a + 1 ≤ 3 * b from hlt)
    have ht : a * j + j ≤ a * j + 4 * b := by
      rw [Nat.add_mul, Nat.one_mul] at hlow
      apply Nat.le_trans hlow
      have hej : 3 * j = j + 2 * (j - 2) + 4 := by unfold j; omega
      rw [Nat.mul_comm 3 b, Nat.mul_assoc, hej, Nat.mul_add b _ 4, Nat.mul_comm b 4]
      exact Nat.add_le_add_right h _
    unfold j at ht
    omega
  · intro h w j hc
    have := offline_upper w j hc
    calc
      b * clockMisses 2 w ≤ b * (3 * j) := Nat.mul_le_mul_left b (by omega)
      _ = 3 * b * j := by rw [← Nat.mul_assoc, Nat.mul_comm b 3]
      _ ≤ a * j := Nat.mul_le_mul_right j h

end ClockPaging
