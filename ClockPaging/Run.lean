module

public import ClockPaging.Defs

public section

namespace ClockPaging

theorem clockRun_append (k : Nat) (q : Ring) (u v : List Nat) :
    clockRun k q (u ++ v) =
      ((clockRun k (clockRun k q u).1 v).1, (clockRun k q u).2 +
        (clockRun k (clockRun k q u).1 v).2) := by
  induction u generalizing q with
  | nil => simp [clockRun]
  | cons p u ih => simp [clockRun, ih, Nat.add_assoc]

theorem clockPage_append (k x : Nat) (q : Ring) (u v : List Nat) :
    clockPage k x q (u ++ v) =
      clockPage k x q u + clockPage k x (clockRun k q u).1 v := by
  induction u generalizing q with
  | nil => simp [clockRun, clockPage]
  | cons p u ih => simp [clockRun, clockPage, ih, Nat.add_assoc]

end ClockPaging
