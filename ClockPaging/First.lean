module

public import ClockPaging.Run

/-!
# First anomaly for clear CLOCK

Before filling, every large fault is compulsory. Tracking the small
residents inside the large ring suffices to prove that the large ring
cannot replace a page within a budget of `M` small faults.

For sharpness, double every request from zero through `M - 2` and then
mark all small residents. The next page, `M - 1`, arrives in a vacancy at
the large capacity. At the small capacity its arrival clears every
surviving slot. Requesting `M` evicts `M - 1` only in the large ring.
-/

namespace ClockPaging
namespace First

private abbrev pages (q : Ring) := q.map Prod.fst

private def raised (p : Nat) (q : Ring) := q.map fun a =>
  if a.1 = p then (p, true) else a

private theorem same (p : Nat) (q : Ring) : pages (raised p q) = pages q := by
  simp only [pages, raised, List.map_map]
  apply List.map_congr_left
  intro a _
  by_cases h : a.1 = p <;> simp [h]

private theorem hit {k x : Nat} {q : Ring} (hx : x ∈ pages q) :
    clockStep k q x = (raised x q, 0) := by
  rw [clockStep, ite_eq_left hx]
  rfl

private theorem miss {k x : Nat} {q : Ring} (hx : x ∉ pages q) :
    (clockStep k q x).2 = 1 := by
  rw [clockStep, ite_eq_right hx]
  split <;> rfl

private theorem fill {k x : Nat} {q : Ring} (hx : x ∉ pages q) (hk : q.length < k) :
    clockStep k q x = (q ++ [(x, false)], 1) := by
  rw [clockStep, ite_eq_right hx, ite_eq_left hk]

/-- The only possible addition to the resident set is the current request. -/
private theorem contents (k x : Nat) (q : Ring) :
    pages (clockStep k q x).1 ⊆ x :: pages q := by
  by_cases hx : x ∈ pages q
  · rw [hit hx, same]
    exact List.subset_cons_of_subset x (List.Subset.refl _)
  rw [clockStep, ite_eq_right hx]
  have add (r : Ring) (h : pages r ⊆ pages q) :
      pages (r ++ [(x, false)]) ⊆ x :: pages q := by
    simp only [pages, List.map_append, List.map_cons, List.map_nil, List.append_subset]
    exact ⟨List.subset_cons_of_subset x h, by simp⟩
  split
  · exact add q (List.Subset.refl _)
  · apply add
    intro y hy
    obtain ⟨a, ha, rfl⟩ := List.mem_map.mp hy
    rcases List.mem_append.mp (List.mem_of_mem_tail ha) with hd | ht
    · exact List.mem_map_of_mem (List.dropWhile_subset _ hd)
    · obtain ⟨b, hb, rfl⟩ := List.mem_map.mp ht
      exact List.mem_map.mpr ⟨b, List.takeWhile_subset _ hb, rfl⟩

private theorem budget (m M : Nat) (q Q : Ring) (w : List Nat)
    (hs : pages q ⊆ pages Q) (h : Q.length + (clockRun m q w).2 ≤ M) :
    (clockRun M Q w).2 ≤ (clockRun m q w).2 := by
  induction w generalizing q Q with
  | nil => exact Nat.le_refl _
  | cons p w ih =>
    simp only [clockRun] at h ⊢
    by_cases hp : p ∈ pages Q
    · rw [hit hp]
      have sub : pages (clockStep m q p).1 ⊆ pages (raised p Q) := by
        rw [same]
        exact (contents m p q).trans (List.cons_subset.mpr ⟨hp, hs⟩)
      have ht := ih _ _ sub (by simp only [raised, List.length_map]; omega)
      exact Nat.add_le_add (Nat.zero_le _) ht
    · have hm := miss (k := m) (q := q) (x := p) (fun hq => hp (hs hq))
      rw [fill hp (by omega : Q.length < M), hm]
      have sub : pages (clockStep m q p).1 ⊆ pages (Q ++ [(p, false)]) := by
        apply (contents m p q).trans
        rw [List.cons_subset]
        refine ⟨by simp [pages], ?_⟩
        simp only [pages, List.map_append]
        exact List.subset_append_of_subset_left _ hs
      have ht := ih _ _ sub (by simp; omega)
      exact Nat.add_le_add_left ht _

private def marked (xs : List Nat) : Ring := xs.map fun x => (x, true)

private def flag (q : Ring) (w : List Nat) : Ring :=
  q.map fun a => if a.1 ∈ w then (a.1, true) else a

private theorem hits (k : Nat) (q : Ring) (w : List Nat) (h : w ⊆ pages q) :
    clockRun k q w = (flag q w, 0) := by
  induction w generalizing q with
  | nil => simp [clockRun, flag]
  | cons p w ih =>
    obtain ⟨hp, hw⟩ := List.cons_subset.mp h
    have ht : w ⊆ pages (raised p q) := by rwa [same]
    simp only [clockRun, hit hp, ih _ ht, Nat.zero_add, Prod.mk.injEq, and_true]
    simp only [flag, raised, List.map_map]
    apply List.map_congr_left
    intro a _
    by_cases e : a.1 = p <;> simp [e]

private theorem flags (k : Nat) (q : Ring) :
    clockRun k q (pages q) = (marked (pages q), 0) := by
  rw [hits k q _ (List.Subset.refl _)]
  simp only [flag, marked, pages, List.map_map, Prod.mk.injEq, and_true]
  apply List.map_congr_left
  intro a ha
  simp [show a.1 ∈ q.map Prod.fst from List.mem_map_of_mem ha]

private theorem stable (k : Nat) (xs w : List Nat) (h : w ⊆ xs) :
    clockRun k (marked xs) w = (marked xs, 0) := by
  have hs : pages (marked xs) = xs := by simp [pages, marked, Function.comp_def]
  rw [hits _ _ _ (by rwa [hs])]
  simp [flag, marked, Function.comp_def]

private theorem miss_size (k p : Nat) (q : Ring) (hk : 0 < k) (hl : q.length ≤ k)
    (hp : p ∉ pages q) :
    (clockStep k q p).1.length = min (q.length + 1) k ∧
      p ∈ pages (clockStep k q p).1 := by
  rw [clockStep, ite_eq_right hp]
  split
  · simp only [List.length_append, List.length_cons, List.length_nil]
    exact ⟨by omega, by simp [pages]⟩
  · have he := congrArg List.length (List.takeWhile_append_dropWhile (p := Prod.snd) (l := q))
    simp only [List.length_append] at he
    refine ⟨?_, by simp [pages]⟩
    simp only [List.length_append, List.length_tail, List.length_map, List.length_cons,
      List.length_nil]
    omega

private def doubles : Nat → List Nat
  | 0 => []
  | n + 1 => doubles n ++ [n, n]

private theorem prep (m M : Nat) (hm : 0 < m) (n : Nat) (h : n ≤ M) :
    let a := clockRun m [] (doubles n)
    doubles n ⊆ List.range n ∧ pages a.1 ⊆ List.range n ∧
    a.1.length = min n m ∧ a.2 = n ∧
    clockRun M [] (doubles n) = (marked (List.range n), n) := by
  induction n with
  | zero => simp [doubles, clockRun, marked, pages]
  | succ n ih =>
    obtain ⟨hw, hq, hl, hc, hr⟩ := ih (by omega)
    let q := (clockRun m [] (doubles n)).1
    have hn : n ∉ pages q := fun he => Nat.lt_irrefl _ (List.mem_range.mp (hq he))
    obtain ⟨he, hp⟩ := miss_size m n q hm (by dsimp [q]; omega) hn
    have hs : clockStep M (marked (List.range n)) n =
        (marked (List.range n) ++ [(n, false)], 1) :=
      fill (by simp [pages, marked, Function.comp_def]) (by simp [marked]; omega)
    have hh : clockStep M (marked (List.range n) ++ [(n, false)]) n =
        (marked (List.range n.succ), 0) := by
      rw [hit (by simp [pages])]
      have preserve : raised n (marked (List.range n)) = marked (List.range n) := by
        simp only [raised, marked, List.map_map]
        apply List.map_congr_left
        intro a ha
        have ha' : a ≠ n := Nat.ne_of_lt (List.mem_range.mp ha)
        simp [ha']
      rw [List.range_succ]
      simp only [raised, List.map_append, List.map_cons, List.map_nil, ↓reduceIte,
        Prod.mk.injEq, and_true]
      simpa only [raised, marked, List.map_append, List.map_cons, List.map_nil] using
        congrArg (fun l => l ++ [(n, true)]) preserve
    have ht : clockStep m (clockStep m q n).1 n = (raised n (clockStep m q n).1, 0) :=
      hit hp
    dsimp [q] at he ht hn
    simp only [doubles, clockRun_append, clockRun, ht, same, miss hn, hc, hr, hs, hh,
      Nat.add_zero, List.range_succ]
    refine ⟨List.append_subset.mpr ⟨List.subset_append_of_subset_left _ hw, ?_⟩,
      ?_, ?_, trivial, trivial⟩
    · simp
    · apply (contents m n _).trans
      exact List.cons_subset.mpr ⟨by simp, List.subset_append_of_subset_left _ hq⟩
    · simp only [raised, List.length_map, he]
      omega

private theorem all_marked (xs : List Nat) : ∀ u ∈ marked xs, Prod.snd u = true := by
  intro u hu
  obtain ⟨_, _, rfl⟩ := List.mem_map.mp hu
  rfl

private def faded (xs : List Nat) : Ring := xs.map fun y => (y, false)

private theorem sweep (k p : Nat) (xs : List Nat) (hk : k = xs.length)
    (hp : p ∉ xs) :
    clockStep k (marked xs) p = (faded xs.tail ++ [(p, false)], 1) := by
  have hn : p ∉ (marked xs).map Prod.fst := by simpa [marked, Function.comp_def] using hp
  have hl : ¬(marked xs).length < k := by simp [marked, hk]
  have hd := List.dropWhile_append_of_pos (l₂ := []) (all_marked xs)
  have ht := List.takeWhile_append_of_pos (l₂ := []) (all_marked xs)
  simp at hd ht
  rw [clockStep, ite_eq_right hn, ite_eq_right hl]
  simp only [hd, ht, List.nil_append]
  simp only [faded, marked, List.map_map, List.map_tail]
  rfl

private theorem small_finish (m n : Nat) (xs : List Nat) (hl : xs.length = m)
    (hm : 2 ≤ m) (hs : xs ⊆ List.range n) :
    (clockRun m (marked xs) [n, n + 1, n]).2 = 2 := by
  have hp : n ∉ xs := fun h => Nat.lt_irrefl _ (List.mem_range.mp (hs h))
  rw [clockRun, sweep _ _ _ hl.symm hp]
  match xs with
  | [] => simp at hl; omega
  | [_] => simp at hl; omega
  | a :: b :: ys =>
    have hn : n + 1 ∉ pages (faded (b :: ys) ++ [(n, false)]) := by
      have h : n + 1 ∉ b :: ys := by
        intro h
        have := List.mem_range.mp (hs (List.mem_cons_of_mem a h))
        omega
      simpa [pages, faded, Function.comp_def] using h
    have hd : clockStep m (faded (b :: ys) ++ [(n, false)]) (n + 1) =
        (faded ys ++ [(n, false), (n + 1, false)], 1) := by
      have hk : ¬(faded (b :: ys) ++ [(n, false)]).length < m := by
        simp [faded] at hl ⊢; omega
      rw [clockStep, ite_eq_right hn, ite_eq_right hk]
      simp [faded]
    have hh : n ∈ pages (faded ys ++ [(n, false), (n + 1, false)]) := by simp [pages]
    simp only [List.tail_cons, clockRun, hd, hit hh]

private theorem large_finish (n : Nat) :
    (clockRun (n + 1) (marked (List.range n)) [n, n + 1, n]).2 = 3 := by
  let r := marked (List.range n)
  have hf : clockStep (n + 1) r n = (r ++ [(n, false)], 1) :=
    fill (by simp [r, pages, marked, Function.comp_def]) (by simp [r, marked])
  have hr : clockStep (n + 1) (r ++ [(n, false)]) (n + 1) =
      (faded (List.range n) ++ [(n + 1, false)], 1) := by
    have hp : n + 1 ∉ (r ++ [(n, false)]).map Prod.fst := by
      simp [r, marked, Function.comp_def]
    have hk : ¬(r ++ [(n, false)]).length < n + 1 := by simp [r, marked]
    rw [clockStep, ite_eq_right hp, ite_eq_right hk]
    simp only [r, List.dropWhile_append_of_pos (all_marked _),
      List.takeWhile_append_of_pos (all_marked _)]
    simp [faded, marked, Function.comp_def]
  have hn : n ∉ pages (faded (List.range n) ++ [(n + 1, false)]) := by
    simp [pages, faded, Function.comp_def]
  dsimp [r] at hf hr
  simp only [clockRun, hf, hr, miss hn]

end First

open First

/-- **Theorem 4.2** (`first`), necessary budget for clear CLOCK. -/
public theorem clock_first_lower (m M : Nat) (hm : 0 < m) (hM : m < M)
    (w : List Nat) (h : clockMisses m w ≤ M) :
    clockMisses M w ≤ clockMisses m w := by
  match w with
  | [] => exact Nat.le_refl _
  | p :: w =>
    have hm' : clockStep m [] p = ([(p, false)], 1) := fill (by simp [pages]) hm
    have hM' : clockStep M [] p = ([(p, false)], 1) := fill (by simp [pages]) (Nat.lt_trans hm hM)
    simp only [clockMisses, clockRun, hm', hM'] at h ⊢
    exact Nat.add_le_add_left (budget m M [(p, false)] _ w (List.Subset.refl _) h) _

/-- **Theorem 4.2** (`first`), clear CLOCK witness on `M + 1` names. -/
public theorem clock_first_attain (m M : Nat) (hm : 2 ≤ m) (hM : m < M) :
    ∃ w : List Nat, (∀ x ∈ w, x ≤ M) ∧
      clockMisses m w = M + 1 ∧ clockMisses M w = M + 2 := by
  cases M with
  | zero => omega
  | succ n =>
    let q := (clockRun m [] (doubles n)).1
    let xs := pages q
    obtain ⟨hw, hs, hl, hc, hr⟩ := prep m (n + 1) (by omega) n (by omega)
    have hlen : xs.length = m := by simp [xs, pages, q, hl]; omega
    have hsm := small_finish m n xs hlen hm hs
    have ht := stable (n + 1) (List.range n) xs hs
    refine ⟨doubles n ++ (xs ++ [n, n + 1, n]), ?_, ?_⟩
    · intro x hx
      rcases List.mem_append.mp hx with h | h
      · have := List.mem_range.mp (hw h)
        omega
      rcases List.mem_append.mp h with h | h
      · have := List.mem_range.mp (hs h)
        omega
      simp at h
      omega
    · have hf : clockRun m q xs = (marked xs, 0) := flags m q
      dsimp [q] at hf
      simp only [clockMisses, clockRun_append, hc, hr, hf, ht, hsm, large_finish]
      exact ⟨trivial, trivial⟩

end ClockPaging
