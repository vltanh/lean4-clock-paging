module

public import ClockPaging.Fifo
public import ClockPaging.FifoSharp
public import ClockPaging.One
public import ClockPaging.Separation
public import ClockPaging.First
public import ClockPaging.Offline
public import ClockPaging.OfflineBound
public import ClockPaging.Pair

public section

open ClockPaging

namespace ClockPagingChallenge

theorem fifo_pagewise (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) (x : Nat) :
    (fifoLog M w).count x ≤ (M / (M - m + 1)) * (fifoLog m w).count x :=
  ClockPaging.fifo_pagewise m M h h' w x

theorem fifo_weighted (m M : Nat) (h : 0 < m) (h' : m < M)
    (w : List Nat) (p : Nat → Nat) :
    ((fifoLog M w).map p).sum ≤ (M / (M - m + 1)) * ((fifoLog m w).map p).sum :=
  ClockPaging.fifo_weighted m M h h' w p

theorem fifo_total (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) :
    (fifoLog M w).length ≤ (M / (M - m + 1)) * (fifoLog m w).length :=
  ClockPaging.fifo_total m M h h' w

theorem fifo_strict (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat)
    (hw : w ≠ []) (hK : 1 < M / (M - m + 1)) :
    (fifoLog M w).length < (M / (M - m + 1)) * (fifoLog m w).length :=
  ClockPaging.fifo_strict m M h h' w hw hK

theorem fifo_three_four_pages (a b : Nat) (h : a < 2 * b) :
    ∃ w : List Nat, (∀ x ∈ w, x < 5) ∧ a * (fifoLog 3 w).length < b * (fifoLog 4 w).length ∧
      (∀ x, x < 5 → a * (fifoLog 3 w).count x < b * (fifoLog 4 w).count x) :=
  ClockPaging.fifo_three_four_pages a b h

theorem fifo_three_four (a b : Nat) :
    (∀ w : List Nat, (∀ x ∈ w, x < 5) →
      b * (fifoLog 4 w).length ≤ a * (fifoLog 3 w).length) ↔ 2 * b ≤ a :=
  ClockPaging.fifo_three_four a b

theorem clock_one (M : Nat) (hM : 1 < M) (w : List Nat) (x : Nat) :
    clockPage M x [] w ≤ clockPage 1 x [] w :=
  ClockPaging.clock_one M hM w x

theorem clock_one_tight (M : Nat) (hM : 1 < M) (x : Nat) :
    clockPage M x [] [x] = 1 ∧ clockPage 1 x [] [x] = 1 :=
  ClockPaging.clock_one_tight M hM x

theorem clock_separation (m M : Nat) (hm : 2 ≤ m) (hM : m < M) (x t : Nat) :
    ∃ w : List Nat, w ⊆ List.range' x (M + 1) ∧
      clockPage m x [] w = 1 ∧ clockPage M x [] w = t + 1 :=
  ClockPaging.clock_separation m M hm hM x t

theorem clock_one_total (M : Nat) (hM : 1 < M) (w : List Nat) :
    clockMisses M w ≤ clockMisses 1 w :=
  ClockPaging.clock_one_total M hM w

theorem clock_first_lower (m M : Nat) (hm : 0 < m) (hM : m < M)
    (w : List Nat) (h : clockMisses m w ≤ M) :
    clockMisses M w ≤ clockMisses m w :=
  ClockPaging.clock_first_lower m M hm hM w h

theorem clock_first_attain (m M : Nat) (hm : 2 ≤ m) (hM : m < M) :
    ∃ w : List Nat, (∀ x ∈ w, x ≤ M) ∧
      clockMisses m w = M + 1 ∧ clockMisses M w = M + 2 :=
  ClockPaging.clock_first_attain m M hm hM

theorem offline_cycle (t : Nat) :
    let w := [0, 1] ++ (List.replicate t [1, 2, 0, 2, 2, 1, 0, 1]).flatten
    clockMisses 2 w = 2 + 6 * t ∧ demandCost 2 [] w (2 + 2 * t) ∧
      (∀ j, demandCost 2 [] w j → 2 + 2 * t ≤ j) :=
  ClockPaging.offline_cycle t

theorem offline_not_two (a : Nat) :
    ∃ w j, demandCost 2 [] w j ∧ 2 * j + a < clockMisses 2 w :=
  ClockPaging.offline_not_two a

theorem offline_upper (w : List Nat) (j : Nat) (h : demandCost 2 [] w j) :
    clockMisses 2 w ≤ j + 2 * (j - 2) :=
  ClockPaging.offline_upper w j h

theorem offline_attain (j : Nat) :
    ∃ w : List Nat, (∀ x ∈ w, x < 3) ∧ demandCost 2 [] w j ∧
      clockMisses 2 w = j + 2 * (j - 2) ∧ (∀ i, demandCost 2 [] w i → j ≤ i) :=
  ClockPaging.offline_attain j

theorem offline_ratio (a b : Nat) :
    (∀ w j, demandCost 2 [] w j → b * clockMisses 2 w ≤ a * j) ↔ 3 * b ≤ a :=
  ClockPaging.offline_ratio a b

theorem pair_exact :
    (∀ w : List Nat, clockMisses 3 w ≤ clockMisses 2 w + (clockMisses 2 w - 2) / 2) ∧
    (∀ j : Nat, ∃ w : List Nat, (∀ x ∈ w, x < 4) ∧ clockMisses 2 w = j ∧
      clockMisses 3 w = j + (j - 2) / 2) ∧
    (∀ a b : Nat, (∀ w : List Nat, (∀ x ∈ w, x < 4) →
      b * clockMisses 3 w ≤ a * clockMisses 2 w) ↔ 3 * b ≤ 2 * a) :=
  ClockPaging.pair_exact

end ClockPagingChallenge
