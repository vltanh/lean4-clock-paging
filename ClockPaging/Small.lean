module

public import ClockPaging.Scan

public section

namespace ClockPaging

/- The other slots form a suffix of the stream with x removed. Its length
is strictly less than the small capacity, even while filling. -/
def Protected (m x : Nat) (past : List Nat) (q : Ring) : Prop :=
  ∃ (u v : List Nat) (b : Bool), q = clear u ++ (x, b) :: clear v ∧
    (u ++ v) <:+ past ∧ (u ++ v).length < m

variable {m x z y : Nat} {q : Ring} {us vs ys : List Nat}

private theorem trim (h : Protected m x (us ++ vs) q) (hn : m ≤ vs.length + 1) :
    Protected m x vs q := by
  obtain ⟨u, v, b, hq, hs, hl⟩ := h
  exact ⟨u, v, b, hq, List.suffix_of_suffix_length_le hs (List.suffix_append _ _) (by omega), hl⟩

private theorem mark_clear (xs : List Nat) (hx : x ∉ xs) :
    (clear xs).map (fun a => if a.1 = x then (x, true) else a) = clear xs := by
  simp only [clear, List.map_map]
  apply List.map_congr_left
  intro a ha
  have hn : a ≠ x := by rintro rfl; contradiction
  simp [Function.comp, hn]

private theorem mark (h : Protected m x ys q) (hx : x ∉ ys) :
    Protected m x ys (clockStep m q x).1 ∧ (clockStep m q x).2 = 0 := by
  obtain ⟨u, v, b, rfl, hs, hl⟩ := h
  have hn : x ∉ u ++ v := fun h => hx (hs.subset h)
  simp at hn
  simp only [clockStep, List.map_append, List.map_cons, List.mem_append, List.mem_cons,
    true_or, or_true, ↓reduceIte, mark_clear u hn.1, mark_clear v hn.2]
  exact ⟨⟨u, v, true, rfl, hs, hl⟩, trivial⟩

private theorem extend {as bs : List Nat} (hs : as <:+ bs) (y : Nat) :
    (as ++ [y]) <:+ bs ++ [y] := by
  obtain ⟨t, rfl⟩ := hs
  exact ⟨t, by simp⟩

private theorem pair (hm : 2 ≤ m) (h : Protected m x ys q)
    (hx : x ∉ ys) (hy : y ∉ ys) (he : y ≠ x) :
    Protected m x (ys ++ [y]) (clockRun m q [x, y]).1 ∧ clockPage m x q [x, y] = 0 := by
  obtain ⟨u, v, b, rfl, hs, hl⟩ := h
  have hn : x ∉ u ++ v := fun h => hx (hs.subset h)
  have ht : y ∉ u ++ v := fun h => hy (hs.subset h)
  simp at hn ht
  have test : clockStep m (clear u ++ (x, b) :: clear v) x =
      (clear u ++ (x, true) :: clear v, 0) := by
    simp [clockStep, mark_clear u hn.1, mark_clear v hn.2]
  have miss : y ∉ (clear u ++ (x, true) :: clear v).map Prod.fst := by
    simp [clear, Function.comp_def, ht, he]
  simp only [clockRun, clockPage, test, he, ↓reduceIte, Nat.zero_add, and_true]
  rw [clockStep, ite_eq_right miss]
  split
  next hf =>
    refine ⟨u, v ++ [y], true, ?_, ?_, ?_⟩
    · simp [clear]
    · simpa using extend hs y
    · simp [clear] at hf
      simp; omega
  next hf =>
    simp [clear] at hf
    simp at hl
    cases u with
    | cons a u =>
      refine ⟨u, v ++ [y], true, ?_, ?_, ?_⟩
      · simp [clear]
      · simpa using extend ((List.suffix_cons a (u ++ v)).trans hs) y
      · simp at hl ⊢; omega
    | nil =>
      cases v with
      | nil => simp at hf; omega
      | cons a v =>
        refine ⟨v, [y], false, ?_, ?_, ?_⟩
        · simp [clear]
        · exact extend ((List.suffix_cons a v).trans hs) y
        · simp at hl ⊢; omega

/-- Each request to a name other than `x` is outside the suffix that fits
beside `x`. The hit on `x` lets the hand pass it if necessary. -/
private theorem rotate (hm : 2 ≤ m) (h : Protected m x (ys ++ vs) q)
    (hn : m ≤ (ys ++ vs).length) (hd : (ys ++ vs).Nodup) (hx : x ∉ ys ++ vs) :
    Protected m x (vs ++ ys) (clockRun m q (scan x ys)).1 ∧
    clockPage m x q (scan x ys) = 0 := by
  induction ys generalizing q vs with
  | nil => simpa [scan, clockRun, clockPage] using h
  | cons y ys ih =>
    simp only [List.cons_append, List.nodup_cons] at hd
    simp only [List.cons_append, List.mem_cons, not_or] at hx
    simp only [List.cons_append, List.length_cons] at hn
    have h' := trim (us := [y]) (vs := ys ++ vs) h hn
    obtain ⟨h₁, e₁⟩ := pair hm h' hx.2 hd.1 (Ne.symm hx.1)
    rw [List.append_assoc] at h₁
    have d : (ys ++ (vs ++ [y])).Nodup := by
      rw [← List.append_assoc, List.nodup_append]
      exact ⟨hd.2, by simp, by intro a ha b hb; simp at hb; subst b; exact fun e => hd.1 (e ▸ ha)⟩
    have e : x ∉ ys ++ (vs ++ [y]) := by
      rw [← List.append_assoc]
      simp only [List.mem_append, List.mem_singleton, not_or] at hx ⊢
      exact ⟨hx.2, hx.1⟩
    have l : m ≤ (ys ++ (vs ++ [y])).length := by simp at hn ⊢; omega
    have step := ih h₁ l d e
    change Protected _ _ _ (clockRun m q ([x, y] ++ scan x ys)).1 ∧
      clockPage m x q ([x, y] ++ scan x ys) = 0
    simpa only [clockRun_append, clockPage_append, e₁, Nat.zero_add, List.append_assoc,
      List.singleton_append] using step

private theorem sweep (hm : 2 ≤ m) (h : Protected m x (ys ++ [z]) q)
    (hl : m ≤ ys.length + 1) (hd : (x :: z :: ys).Nodup) :
    Protected m x ys (clockRun m q (scan x ys)).1 ∧ clockPage m x q (scan x ys) = 0 := by
  have h₁ : (ys ++ [z]).Nodup := by
    simp only [List.nodup_cons] at hd
    rw [List.nodup_append]
    exact ⟨hd.2.2, by simp, by intro a ha b hb; simp at hb; subst b; exact fun e => hd.2.1 (e ▸ ha)⟩
  have h₂ : x ∉ ys ++ [z] := by simp at hd ⊢; exact ⟨hd.1.2, hd.1.1⟩
  obtain ⟨hq, he⟩ := rotate hm h (by simpa using hl) h₁ h₂
  exact ⟨trim hq hl, he⟩

theorem small_start (hm : 2 ≤ m) (hl : m ≤ ys.length) (hd : (x :: z :: ys).Nodup) :
    Protected m x ys (clockRun m [] (start x z ys)).1 ∧ clockPage m x [] (start x z ys) = 1 := by
  have hx := (List.nodup_cons.mp hd).1
  have ne : x ≠ z := by intro e; simp [e] at hx
  have h0 : (clockRun m [] [z, x]).1 = [(z, false), (x, false)] ∧
      clockPage m x [] [z, x] = 1 := by
    have h' : 0 < m := by omega
    have h'' : 1 < m := hm
    simp [clockRun, clockPage, clockStep, h', h'', ne, Ne.symm ne]
  have h : Protected m x (ys ++ [z]) [(z, false), (x, false)] :=
    ⟨[z], [], false, rfl, List.suffix_append ys [z], hm⟩
  simp only [start, clockRun_append, clockPage_append, h0.1, h0.2, Nat.add_eq_left]
  exact sweep hm h (by omega) hd

theorem small_period (hm : 2 ≤ m) (hl : m ≤ ys.length) (hd : (x :: z :: ys).Nodup)
    (h : Protected m x ys q) :
    Protected m x ys (clockRun m q (period x z ys)).1 ∧ clockPage m x q (period x z ys) = 0 := by
  have hx := (List.nodup_cons.mp hd).1
  simp only [List.mem_cons, not_or] at hx
  obtain ⟨hne, hxs⟩ := hx
  obtain ⟨hz, hd'⟩ := List.nodup_cons.mp (List.nodup_cons.mp hd).2
  obtain ⟨h₁, e₁⟩ := rotate (vs := []) (ys := ys) (x := x) (q := q) hm (by simpa using h)
    (by simpa using hl) (by simpa using hd') (by simpa using hxs)
  simp only [List.nil_append] at h₁
  obtain ⟨h₂, e₂⟩ := pair hm h₁ hxs hz (Ne.symm hne)
  obtain ⟨h₃, e₃⟩ := mark h₂ (by simp [hne, hxs])
  obtain ⟨h₄, e₄⟩ := sweep hm h₃ (by omega) hd
  change Protected _ _ _ (clockRun m q ((scan x ys ++ ([x, z] ++ [x])) ++ scan x ys)).1 ∧
    clockPage m x q ((scan x ys ++ ([x, z] ++ [x])) ++ scan x ys) = 0
  simp only [clockRun_append, clockPage_append, e₁, e₂, Nat.zero_add]
  simp only [clockRun] at e₃ e₄
  exact ⟨h₄, by simp only [clockPage, clockRun, ↓reduceIte, e₃, e₄, Nat.zero_add]⟩

end ClockPaging
