module

public import Std

/-!
# FIFO and clear CLOCK on a common request word

Pages are natural numbers. Empty caches see the same finite word, with
unit slots, no bypass, and every compulsory fill charged. FIFO ignores hits.
In CLOCK a hit sets the bit. Admission clears it. The hand advances past
a replacement and does not move on hits. Ordered lists start at the hand
after filling. The offline comparison allows any demand eviction choice.

The FIFO factor is the floor of M / (M - m + 1). The single-page
CLOCK construction uses names from x through x + M. In the finite
budget formulas subtraction on natural numbers truncates at zero.
Ratio statements characterize all rational upper bounds by cross
multiplication, so no limit or division by an empty-word cost is needed.
-/

@[expose] public section

namespace ClockPaging

/-- FIFO admissions, newest first. A capacity-`k` cache holds the first `k`
entries of its log, or the entire log while filling. A hit preserves the order. -/
def fifoLog (k : Nat) (w : List Nat) : List Nat :=
  w.foldl (fun q x => if x ∈ q.take k then q else x :: q) []

/-- Occupied slots of a clear-insertion CLOCK cache, with the hand at the front
once the ring is full. A vacant slot is filled before any occupied slot is scanned. -/
abbrev Ring := List (Nat × Bool)

/-- Return the next ring and the miss indicator. Passing a marked slot clears
it and moves it to the back. If all slots were marked, a full turn leaves the
original head clear. Evicting the head then advances the hand past the new page. -/
def clockStep (k : Nat) (q : Ring) (p : Nat) : Ring × Nat :=
  if p ∈ q.map Prod.fst then
    (q.map (fun a => if a.1 = p then (p, true) else a), 0)
  else if q.length < k then (q ++ [(p, false)], 1)
  else
    let r := q.dropWhile Prod.snd ++ (q.takeWhile Prod.snd).map (fun a => (a.1, false))
    (r.tail ++ [(p, false)], 1)

/-- State and total faults on a finite request word, including any fills. -/
def clockRun (k : Nat) (q : Ring) : List Nat → Ring × Nat
  | [] => (q, 0)
  | p :: w =>
    let s := clockStep k q p
    let t := clockRun k s.1 w
    (t.1, s.2 + t.2)

/-- Faults from an empty ring of positive capacity. -/
def clockMisses (k : Nat) (w : List Nat) := (clockRun k [] w).2

/-- Faults charged to page `x` alone. Every request still acts on the ring. -/
def clockPage (k x : Nat) (q : Ring) : List Nat → Nat
  | [] => 0
  | p :: w =>
    let s := clockStep k q p
    (if p = x then s.2 else 0) + clockPage k x s.1 w

/-- A demand cache with capacity `k` can serve the word from residents
`q` at the given miss cost. Hits leave the residents unchanged. A miss
must insert the requested page, evicting a freely chosen resident if full. -/
def demandCost (k : Nat) : List Nat → List Nat → Nat → Prop
  | _, [], j => j = 0
  | q, p :: w, j =>
    if p ∈ q then demandCost k q w j
    else ∃ i, j = i + 1 ∧
      if q.length < k then demandCost k (p :: q) w i
      else ∃ y ∈ q, demandCost k (p :: q.erase y) w i

end ClockPaging

open ClockPaging

namespace ClockPagingChallenge

/-- Theorem 3.1. The FIFO coefficient bounds faults on each named page. -/
theorem fifo_pagewise (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) (x : Nat) :
    (fifoLog M w).count x ≤ (M / (M - m + 1)) * (fifoLog m w).count x := by
  sorry

/-- Fixed natural page prices preserve the FIFO bound. -/
theorem fifo_weighted (m M : Nat) (h : 0 < m) (h' : m < M)
    (w : List Nat) (p : Nat → Nat) :
    ((fifoLog M w).map p).sum ≤ (M / (M - m + 1)) * ((fifoLog m w).map p).sum := by
  sorry

/-- Theorem 3.1. The same coefficient bounds total faults. -/
theorem fifo_total (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) :
    (fifoLog M w).length ≤ (M / (M - m + 1)) * (fifoLog m w).length := by
  sorry

/-- On a finite nonempty word the total bound is strict for coefficients above one. -/
theorem fifo_strict (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat)
    (hw : w ≠ []) (hK : 1 < M / (M - m + 1)) :
    (fifoLog M w).length < (M / (M - m + 1)) * (fifoLog m w).length := by
  sorry

/-- Theorem 3.1 at capacities 3 and 4. Simultaneous approach on every page. -/
theorem fifo_three_four_pages (a b : Nat) (h : a < 2 * b) :
    ∃ w : List Nat, (∀ x ∈ w, x < 5) ∧ a * (fifoLog 3 w).length < b * (fifoLog 4 w).length ∧
      (∀ x, x < 5 → a * (fifoLog 3 w).count x < b * (fifoLog 4 w).count x) := by
  sorry

/-- Theorem 3.1 at capacities 3 and 4. Five names suffice for the supremum 2. -/
theorem fifo_three_four (a b : Nat) :
    (∀ w : List Nat, (∀ x ∈ w, x < 5) →
      b * (fifoLog 4 w).length ≤ a * (fifoLog 3 w).length) ↔ 2 * b ≤ a := by
  sorry

/-- Theorem 4.1. A single small frame bounds the large faults on any page. -/
theorem clock_one (M : Nat) (hM : 1 < M) (w : List Nat) (x : Nat) :
    clockPage M x [] w ≤ clockPage 1 x [] w := by
  sorry

/-- One request attains this bound. -/
theorem clock_one_tight (M : Nat) (hM : 1 < M) (x : Nat) :
    clockPage M x [] [x] = 1 ∧ clockPage 1 x [] [x] = 1 := by
  sorry

/-- Theorem 4.1. With at least two small frames a single page has unbounded ratio. -/
theorem clock_separation (m M : Nat) (hm : 2 ≤ m) (hM : m < M) (x t : Nat) :
    ∃ w : List Nat, w ⊆ List.range' x (M + 1) ∧
      clockPage m x [] w = 1 ∧ clockPage M x [] w = t + 1 := by
  sorry

/-- Theorem 4.2. One small frame rules out a total anomaly. -/
theorem clock_one_total (M : Nat) (hM : 1 < M) (w : List Nat) :
    clockMisses M w ≤ clockMisses 1 w := by
  sorry

/-- Theorem 4.2. A total anomaly requires more than M small faults. -/
theorem clock_first_lower (m M : Nat) (hm : 0 < m) (hM : m < M)
    (w : List Nat) (h : clockMisses m w ≤ M) :
    clockMisses M w ≤ clockMisses m w := by
  sorry

/-- Theorem 4.2. This threshold is sharp at every pair with m at least two. -/
theorem clock_first_attain (m M : Nat) (hm : 2 ≤ m) (hM : m < M) :
    ∃ w : List Nat, (∀ x ∈ w, x ≤ M) ∧
      clockMisses m w = M + 1 ∧ clockMisses M w = M + 2 := by
  sorry

/-- Section 2.3. An explicit repeating word has exact online and offline costs. -/
theorem offline_cycle (t : Nat) :
    let w := [0, 1] ++ (List.replicate t [1, 2, 0, 2, 2, 1, 0, 1]).flatten
    clockMisses 2 w = 2 + 6 * t ∧ demandCost 2 [] w (2 + 2 * t) ∧
      (∀ j, demandCost 2 [] w j → 2 + 2 * t ≤ j) := by
  sorry

/-- No additive constant rescues a factor of two against offline paging. -/
theorem offline_not_two (a : Nat) :
    ∃ w j, demandCost 2 [] w j ∧ 2 * j + a < clockMisses 2 w := by
  sorry

/-- Theorem 5.1 with two frames. Bound against any feasible demand schedule. -/
theorem offline_upper (w : List Nat) (j : Nat) (h : demandCost 2 [] w j) :
    clockMisses 2 w ≤ j + 2 * (j - 2) := by
  sorry

/-- Theorem 5.1 with two frames. A word attaining the bound at each optimal cost. -/
theorem offline_attain (j : Nat) :
    ∃ w : List Nat, (∀ x ∈ w, x < 3) ∧ demandCost 2 [] w j ∧
      clockMisses 2 w = j + 2 * (j - 2) ∧ (∀ i, demandCost 2 [] w i → j ≤ i) := by
  sorry

/-- Theorem 5.1 with two frames. The sharp coefficient against offline is three. -/
theorem offline_ratio (a b : Nat) :
    (∀ w j, demandCost 2 [] w j → b * clockMisses 2 w ≤ a * j) ↔ 3 * b ≤ a := by
  sorry

/-- Lemma 6.6 at capacities 2 and 3. Exact budgets and the sharp ratio 3/2. -/
theorem pair_exact :
    (∀ w : List Nat, clockMisses 3 w ≤ clockMisses 2 w + (clockMisses 2 w - 2) / 2) ∧
    (∀ j : Nat, ∃ w : List Nat, (∀ x ∈ w, x < 4) ∧ clockMisses 2 w = j ∧
      clockMisses 3 w = j + (j - 2) / 2) ∧
    (∀ a b : Nat, (∀ w : List Nat, (∀ x ∈ w, x < 4) →
      b * clockMisses 3 w ≤ a * clockMisses 2 w) ↔ 3 * b ≤ 2 * a) := by
  sorry

end ClockPagingChallenge
