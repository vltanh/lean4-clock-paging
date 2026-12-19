module

public import Std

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
