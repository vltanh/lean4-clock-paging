module

public import ClockPaging.Run

@[expose] public section

namespace ClockPaging

/-- A sequence of clear slots, starting at the hand. -/
def clear (ys : List Nat) : Ring := ys.map fun y => (y, false)

/-- Visit every other name in order, touching the distinguished page before each. -/
def scan (x : Nat) (ys : List Nat) := ys.flatMap fun y => [x, y]

def start (x z : Nat) (ys : List Nat) := [z, x] ++ scan x ys

def period (x z : Nat) (ys : List Nat) := scan x ys ++ [x, z, x] ++ scan x ys

end ClockPaging
