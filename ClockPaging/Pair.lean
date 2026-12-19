module

public import ClockPaging.Run

/-!
# Exact clear CLOCK budgets at capacities two and three

Lemma 6.1 allows us to replace actual page names by labels, starting at one
in order of first appearance across the small ring and then the large ring.
Label zero stands for a request outside the current union. The transition
certificate lists a reserve `p` at each vertex and a triple `(x, j, ρ)`
for each possible request. Vertex `j` is the successor, and the entry at
offset `i - 1` in `ρ` gives the old label of its page `i`.

For step costs `m` and `n` in the small and large ring, the reserve obeys
`2 * n + p' ≤ 3 * m + p` and `min 2 (p + m) ≤ p'`. Starting at zero, it
retains a unit for each compulsory small miss up to two. Telescoping gives
the finite upper bound including the cost of filling.

`python3 scripts/clock_pair.py --emit` computes the table by breadth-first
search and backward relaxation. Lean checks the inequalities and the
transitions directly against `clockStep`. The theorem `step` lifts them to
injective assignments of actual page names on the current support.
-/

@[expose] public section

namespace ClockPaging
namespace Pair

private structure Row where
  small : Ring
  large : Ring
  reserve : Nat
  edges : List (Nat × Nat × List Nat)
  deriving Inhabited

private def names (s : Row) := s.small.map Prod.fst ++ s.large.map Prod.fst

private def rename (f : Nat → Nat) (q : Ring) : Ring := q.map fun u => (f u.1, u.2)

private def table : Array Row := #[
  ⟨[], [], 0,
    [(0, 1, [0])]⟩,
  ⟨[(1, false)], [(1, false)], 1,
    [(0, 3, [1, 0]), (1, 2, [1])]⟩,
  ⟨[(1, true)], [(1, true)], 1,
    [(0, 4, [1, 0]), (1, 2, [1])]⟩,
  ⟨[(1, false), (2, false)], [(1, false), (2, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 4, [1, 2]), (2, 5, [1, 2])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (2, false)], 2,
    [(0, 8, [1, 0, 2]), (1, 4, [1, 2]), (2, 7, [1, 2])]⟩,
  ⟨[(1, false), (2, true)], [(1, false), (2, true)], 2,
    [(0, 9, [2, 0, 1]), (1, 7, [1, 2]), (2, 5, [1, 2])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (1, false), (2, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 9, [1, 2, 3]), (2, 10, [1, 2, 3]), (3, 11, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(1, true), (2, true)], 2,
    [(0, 12, [2, 0, 1]), (1, 7, [1, 2]), (2, 7, [1, 2])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (3, false), (2, false)], 2,
    [(0, 16, [2, 0, 1]), (1, 13, [1, 2, 3]), (2, 14, [1, 2, 3]), (3, 15, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (1, true), (2, false)], 2,
    [(0, 8, [1, 0, 2]), (1, 9, [1, 2, 3]), (2, 17, [1, 2, 3]), (3, 18, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (1, false), (2, true)], 2,
    [(0, 9, [2, 0, 1]), (1, 17, [1, 2, 3]), (2, 10, [1, 2, 3]), (3, 19, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (3, false), (1, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 19, [1, 2, 3]), (2, 20, [1, 2, 3]), (3, 21, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, true), (1, true), (2, false)], 3,
    [(0, 25, [2, 0, 3, 1]), (1, 22, [1, 2, 3]), (2, 23, [1, 2, 3]), (3, 24, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (3, false), (2, false)], 2,
    [(0, 6, [1, 0, 2]), (1, 13, [1, 2, 3]), (2, 26, [1, 2, 3]), (3, 21, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(1, true), (3, false), (2, true)], 2,
    [(0, 13, [2, 0, 1]), (1, 26, [1, 2, 3]), (2, 14, [1, 2, 3]), (3, 27, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, true), (2, true), (1, false)], 2,
    [(0, 6, [2, 0, 3]), (1, 27, [1, 2, 3]), (2, 28, [1, 2, 3]), (3, 18, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, false), (3, false), (2, false)], 2,
    [(0, 6, [2, 0, 3]), (1, 13, [1, 2, 3]), (2, 29, [1, 2, 3]), (3, 30, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (1, true), (2, true)], 2,
    [(0, 12, [2, 0, 1]), (1, 17, [1, 2, 3]), (2, 17, [1, 2, 3]), (3, 31, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (1, true), (3, false)], 2,
    [(0, 16, [2, 0, 1]), (1, 32, [1, 2, 3]), (2, 33, [1, 2, 3]), (3, 34, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(2, true), (3, false), (1, true)], 2,
    [(0, 8, [1, 0, 2]), (1, 19, [1, 2, 3]), (2, 35, [1, 2, 3]), (3, 36, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (3, false), (1, false)], 2,
    [(0, 38, [2, 0, 1]), (1, 35, [1, 2, 3]), (2, 20, [1, 2, 3]), (3, 37, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (2, true), (3, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 37, [1, 2, 3]), (2, 39, [1, 2, 3]), (3, 40, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, true), (1, true), (2, false)], 2,
    [(0, 6, [1, 0, 3]), (1, 22, [1, 2, 3]), (2, 41, [1, 2, 3]), (3, 18, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, true), (1, true), (2, true)], 2,
    [(0, 38, [2, 0, 1]), (1, 41, [1, 2, 3]), (2, 23, [1, 2, 3]), (3, 42, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (3, true), (1, false)], 3,
    [(0, 16, [2, 0, 3]), (1, 42, [1, 2, 3]), (2, 43, [1, 2, 3]), (3, 21, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (4, false), (2, false)], 4,
    [(0, 6, [2, 0, 4]), (1, 44, [1, 2, 4]), (2, 45, [1, 2, 3, 4]), (3, 11, [2, 3, 4]), (4, 30, [2, 4, 3])]⟩,
  ⟨[(1, true), (2, true)], [(1, true), (3, false), (2, true)], 2,
    [(0, 8, [2, 0, 1]), (1, 26, [1, 2, 3]), (2, 26, [1, 2, 3]), (3, 36, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, true), (2, true), (1, true)], 2,
    [(0, 6, [1, 0, 2]), (1, 27, [1, 2, 3]), (2, 46, [1, 2, 3]), (3, 31, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, true), (2, true), (1, false)], 2,
    [(0, 38, [2, 0, 3]), (1, 46, [1, 2, 3]), (2, 28, [1, 2, 3]), (3, 32, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(1, false), (3, false), (2, true)], 2,
    [(0, 9, [2, 0, 3]), (1, 26, [1, 2, 3]), (2, 29, [1, 2, 3]), (3, 47, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (2, true), (1, false)], 2,
    [(0, 8, [2, 0, 1]), (1, 47, [1, 2, 3]), (2, 48, [1, 2, 3]), (3, 18, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (3, true), (1, true)], 3,
    [(0, 25, [2, 0, 3, 1]), (1, 42, [1, 2, 3]), (2, 49, [1, 2, 3]), (3, 50, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(2, true), (1, true), (3, false)], 2,
    [(0, 6, [1, 0, 2]), (1, 32, [1, 2, 3]), (2, 51, [1, 2, 3]), (3, 40, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (1, true), (3, false)], 2,
    [(0, 53, [2, 0, 1]), (1, 51, [1, 2, 3]), (2, 33, [1, 2, 3]), (3, 52, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (3, true), (2, true)], 3,
    [(0, 6, [2, 0, 3]), (1, 52, [1, 2, 3]), (2, 54, [1, 2, 3]), (3, 36, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(2, true), (3, false), (1, true)], 2,
    [(0, 55, [2, 0, 1]), (1, 35, [1, 2, 3]), (2, 35, [1, 2, 3]), (3, 50, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, true), (2, true), (1, true)], 2,
    [(0, 16, [2, 0, 1]), (1, 27, [1, 2, 3]), (2, 56, [1, 2, 3]), (3, 57, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (2, true), (3, false)], 2,
    [(0, 16, [1, 0, 2]), (1, 37, [1, 2, 3]), (2, 58, [1, 2, 3]), (3, 34, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (1, false), (2, false)], 2,
    [(0, 16, [1, 0, 2]), (1, 9, [1, 2, 3]), (2, 59, [1, 2, 3]), (3, 60, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(1, true), (2, true), (3, false)], 2,
    [(0, 38, [2, 0, 1]), (1, 58, [1, 2, 3]), (2, 39, [1, 2, 3]), (3, 61, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, true), (1, true), (2, true)], 2,
    [(0, 6, [2, 0, 1]), (1, 61, [1, 2, 3]), (2, 23, [1, 2, 3]), (3, 31, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, true), (1, true), (2, true)], 2,
    [(0, 6, [2, 0, 1]), (1, 41, [1, 2, 3]), (2, 41, [1, 2, 3]), (3, 31, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(2, true), (3, true), (1, true)], 3,
    [(0, 6, [1, 0, 3]), (1, 42, [1, 2, 3]), (2, 62, [1, 2, 3]), (3, 36, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (3, true), (1, false)], 3,
    [(0, 53, [2, 0, 3]), (1, 62, [1, 2, 3]), (2, 43, [1, 2, 3]), (3, 37, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (2, false), (1, false)], 2,
    [(0, 6, [1, 0, 2]), (1, 63, [1, 2, 3]), (2, 64, [1, 2, 3]), (3, 11, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (4, false), (2, true)], 4,
    [(0, 9, [2, 0, 4]), (1, 64, [1, 2, 4]), (2, 45, [1, 2, 3, 4]), (3, 19, [2, 3, 4]), (4, 47, [2, 4, 3])]⟩,
  ⟨[(1, true), (2, true)], [(3, true), (2, true), (1, true)], 2,
    [(0, 16, [2, 0, 1]), (1, 46, [1, 2, 3]), (2, 46, [1, 2, 3]), (3, 57, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (2, true), (1, true)], 2,
    [(0, 12, [1, 0, 2]), (1, 47, [1, 2, 3]), (2, 65, [1, 2, 3]), (3, 31, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (2, true), (1, false)], 2,
    [(0, 13, [2, 0, 1]), (1, 65, [1, 2, 3]), (2, 48, [1, 2, 3]), (3, 32, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (3, true), (1, true)], 3,
    [(0, 67, [2, 0, 3, 1]), (1, 62, [1, 2, 3]), (2, 49, [1, 2, 3]), (3, 66, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (2, true), (3, true)], 3,
    [(0, 16, [2, 0, 3]), (1, 66, [1, 2, 3]), (2, 68, [1, 2, 3]), (3, 40, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(2, true), (1, true), (3, false)], 2,
    [(0, 16, [2, 0, 1]), (1, 51, [1, 2, 3]), (2, 51, [1, 2, 3]), (3, 34, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (3, true), (2, true)], 3,
    [(0, 25, [1, 0, 3, 2]), (1, 52, [1, 2, 3]), (2, 69, [1, 2, 3]), (3, 50, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, false)], [(1, false), (3, false), (2, false)], 3,
    [(0, 25, [1, 0, 3, 2]), (1, 13, [1, 2, 3]), (2, 70, [1, 2, 3]), (3, 71, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(1, true), (3, true), (2, true)], 2,
    [(0, 38, [2, 0, 3]), (1, 69, [1, 2, 3]), (2, 54, [1, 2, 3]), (3, 27, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, true), (1, false), (2, false)], 2,
    [(0, 16, [2, 0, 3]), (1, 22, [1, 2, 3]), (2, 72, [1, 2, 3]), (3, 11, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(3, true), (2, true), (1, true)], 2,
    [(0, 53, [2, 0, 1]), (1, 46, [1, 2, 3]), (2, 56, [1, 2, 3]), (3, 73, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (1, true), (3, true)], 3,
    [(0, 25, [2, 0, 1, 3]), (1, 73, [1, 2, 3]), (2, 74, [1, 2, 3]), (3, 34, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(1, true), (2, true), (3, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 58, [1, 2, 3]), (2, 58, [1, 2, 3]), (3, 40, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (1, false), (2, true)], 2,
    [(0, 76, [2, 0, 1]), (1, 17, [1, 2, 3]), (2, 59, [1, 2, 3]), (3, 75, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (1, false), (3, false)], 2,
    [(0, 6, [2, 0, 3]), (1, 32, [1, 2, 3]), (2, 77, [1, 2, 3]), (3, 78, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, true), (1, true), (2, true)], 2,
    [(0, 16, [1, 0, 2]), (1, 61, [1, 2, 3]), (2, 41, [1, 2, 3]), (3, 57, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, true)], [(2, true), (3, true), (1, true)], 3,
    [(0, 25, [2, 0, 3, 1]), (1, 62, [1, 2, 3]), (2, 62, [1, 2, 3]), (3, 50, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (2, false), (1, true)], 2,
    [(0, 76, [1, 0, 2]), (1, 63, [1, 2, 3]), (2, 65, [1, 2, 3]), (3, 75, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (2, true), (1, false)], 2,
    [(0, 8, [2, 0, 1]), (1, 65, [1, 2, 3]), (2, 64, [1, 2, 3]), (3, 18, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (2, true), (1, true)], 2,
    [(0, 79, [2, 0, 1]), (1, 65, [1, 2, 3]), (2, 65, [1, 2, 3]), (3, 57, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (2, true), (3, true)], 3,
    [(0, 25, [1, 0, 2, 3]), (1, 66, [1, 2, 3]), (2, 80, [1, 2, 3]), (3, 34, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (4, false), (2, false)], 4,
    [(0, 25, [1, 0, 4, 2]), (1, 44, [1, 2, 4]), (2, 81, [1, 2, 3, 4]), (3, 82, [1, 3, 4, 2]), (4, 83, [1, 4, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(1, true), (2, true), (3, true)], 2,
    [(0, 53, [2, 0, 3]), (1, 80, [1, 2, 3]), (2, 68, [1, 2, 3]), (3, 61, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(1, true), (3, true), (2, true)], 2,
    [(0, 6, [2, 0, 3]), (1, 69, [1, 2, 3]), (2, 69, [1, 2, 3]), (3, 36, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(1, false), (3, false), (2, true)], 2,
    [(0, 76, [2, 0, 3]), (1, 26, [1, 2, 3]), (2, 70, [1, 2, 3]), (3, 84, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, false), (2, true), (3, false)], 2,
    [(0, 8, [2, 0, 3]), (1, 37, [1, 2, 3]), (2, 85, [1, 2, 3]), (3, 86, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(3, true), (1, false), (2, true)], 2,
    [(0, 13, [2, 0, 3]), (1, 41, [1, 2, 3]), (2, 72, [1, 2, 3]), (3, 19, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(2, true), (1, true), (3, true)], 3,
    [(0, 16, [1, 0, 3]), (1, 73, [1, 2, 3]), (2, 87, [1, 2, 3]), (3, 40, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (1, true), (3, true)], 3,
    [(0, 67, [2, 0, 1, 3]), (1, 87, [1, 2, 3]), (2, 74, [1, 2, 3]), (3, 52, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (3, false), (1, true)], 2,
    [(0, 55, [2, 0, 1]), (1, 19, [1, 2, 3]), (2, 88, [1, 2, 3]), (3, 50, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (1, true), (2, false)], 2,
    [(0, 55, [2, 0, 1]), (1, 9, [1, 2, 3]), (2, 89, [1, 2, 3]), (3, 24, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (1, false), (3, false)], 2,
    [(0, 38, [2, 0, 3]), (1, 51, [1, 2, 3]), (2, 77, [1, 2, 3]), (3, 90, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (3, false), (2, true)], 2,
    [(0, 8, [2, 0, 1]), (1, 90, [1, 2, 3]), (2, 14, [1, 2, 3]), (3, 36, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, true), (3, true), (2, false)], 3,
    [(0, 25, [2, 0, 1, 3]), (1, 91, [1, 2, 3]), (2, 54, [1, 2, 3]), (3, 15, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(1, true), (2, true), (3, true)], 2,
    [(0, 16, [2, 0, 3]), (1, 80, [1, 2, 3]), (2, 80, [1, 2, 3]), (3, 40, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (4, false), (2, true)], 4,
    [(0, 76, [2, 0, 4]), (1, 64, [1, 2, 4]), (2, 81, [1, 2, 3, 4]), (3, 75, [2, 3, 4]), (4, 84, [2, 4, 3])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (3, false), (4, false)], 4,
    [(0, 6, [2, 0, 4]), (1, 44, [1, 2, 4]), (2, 92, [1, 2, 3, 4]), (3, 21, [2, 3, 4]), (4, 78, [2, 4, 3])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (2, true), (4, false)], 4,
    [(0, 8, [2, 0, 4]), (1, 93, [1, 2, 4]), (2, 94, [1, 2, 3, 4]), (3, 18, [2, 3, 4]), (4, 86, [2, 4, 3])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (2, true), (1, true)], 2,
    [(0, 79, [2, 0, 1]), (1, 47, [1, 2, 3]), (2, 95, [1, 2, 3]), (3, 57, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(1, false), (2, true), (3, false)], 2,
    [(0, 13, [2, 0, 3]), (1, 58, [1, 2, 3]), (2, 85, [1, 2, 3]), (3, 96, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(3, false), (1, true), (2, true)], 2,
    [(0, 12, [2, 0, 1]), (1, 96, [1, 2, 3]), (2, 89, [1, 2, 3]), (3, 31, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(2, true), (1, true), (3, true)], 3,
    [(0, 25, [2, 0, 1, 3]), (1, 87, [1, 2, 3]), (2, 87, [1, 2, 3]), (3, 34, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (3, false), (1, true)], 2,
    [(0, 97, [2, 0, 1]), (1, 35, [1, 2, 3]), (2, 88, [1, 2, 3]), (3, 66, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (1, true), (2, true)], 2,
    [(0, 22, [2, 0, 1]), (1, 17, [1, 2, 3]), (2, 89, [1, 2, 3]), (3, 42, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (3, false), (2, true)], 2,
    [(0, 55, [1, 0, 2]), (1, 90, [1, 2, 3]), (2, 26, [1, 2, 3]), (3, 50, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, false)], [(1, true), (3, true), (2, false)], 2,
    [(0, 16, [1, 0, 3]), (1, 91, [1, 2, 3]), (2, 69, [1, 2, 3]), (3, 21, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (3, false), (4, false)], 4,
    [(0, 38, [2, 0, 4]), (1, 98, [1, 2, 4]), (2, 92, [1, 2, 3, 4]), (3, 37, [2, 3, 4]), (4, 90, [2, 4, 3])]⟩,
  ⟨[(1, true), (2, false)], [(2, true), (3, false), (1, false)], 2,
    [(0, 16, [1, 0, 2]), (1, 19, [1, 2, 3]), (2, 99, [1, 2, 3]), (3, 15, [1, 3, 2])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (2, true), (4, false)], 4,
    [(0, 13, [2, 0, 4]), (1, 99, [1, 2, 4]), (2, 94, [1, 2, 3, 4]), (3, 32, [2, 3, 4]), (4, 96, [2, 4, 3])]⟩,
  ⟨[(1, false), (2, true)], [(3, false), (2, true), (1, true)], 2,
    [(0, 91, [2, 0, 1]), (1, 65, [1, 2, 3]), (2, 95, [1, 2, 3]), (3, 73, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, false)], [(3, false), (1, true), (2, true)], 2,
    [(0, 79, [1, 0, 2]), (1, 96, [1, 2, 3]), (2, 17, [1, 2, 3]), (3, 57, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, false)], [(3, true), (1, false), (2, false)], 3,
    [(0, 25, [1, 0, 2, 3]), (1, 22, [1, 2, 3]), (2, 100, [1, 2, 3]), (3, 60, [1, 3, 2])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (2, false), (1, false)], 2,
    [(0, 16, [2, 0, 1]), (1, 101, [1, 2, 3]), (2, 64, [1, 2, 3]), (3, 60, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(2, true), (3, false), (1, false)], 2,
    [(0, 6, [2, 0, 1]), (1, 35, [1, 2, 3]), (2, 99, [1, 2, 3]), (3, 21, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, true), (1, false), (2, true)], 2,
    [(0, 8, [2, 0, 3]), (1, 41, [1, 2, 3]), (2, 100, [1, 2, 3]), (3, 75, [2, 3, 1])]⟩,
  ⟨[(1, true), (2, true)], [(3, false), (2, false), (1, true)], 2,
    [(0, 103, [2, 0, 1]), (1, 101, [1, 2, 3]), (2, 65, [1, 2, 3]), (3, 102, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(2, true), (1, false), (3, true)], 3,
    [(0, 55, [2, 0, 3]), (1, 73, [1, 2, 3]), (2, 104, [1, 2, 3]), (3, 78, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, false)], [(1, false), (3, true), (2, false)], 2,
    [(0, 55, [2, 0, 3]), (1, 91, [1, 2, 3]), (2, 105, [1, 2, 3]), (3, 30, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(2, true), (1, false), (3, true)], 3,
    [(0, 97, [2, 0, 3]), (1, 87, [1, 2, 3]), (2, 104, [1, 2, 3]), (3, 90, [2, 3, 1])]⟩,
  ⟨[(1, false), (2, true)], [(1, false), (3, true), (2, true)], 2,
    [(0, 22, [2, 0, 3]), (1, 69, [1, 2, 3]), (2, 105, [1, 2, 3]), (3, 47, [2, 3, 1])]⟩
]

private def row (i : Nat) : Row := table[i]?.getD default

private def label (ρ : List Nat) (i : Nat) : Nat := (ρ[i - 1]?).getD 0

private def verifies (s : Row) (x : Nat) (t : Row) (ρ : List Nat) : Bool :=
  let a := clockStep 2 s.small x
  let b := clockStep 3 s.large x
  let f := label ρ
  (rename f t.small == a.1) && (rename f t.large == b.1) &&
    decide (2 * b.2 + t.reserve ≤ 3 * a.2 + s.reserve) &&
    decide (min 2 (s.reserve + a.2) ≤ t.reserve) &&
    (names t).all fun i =>
      (x :: names s).contains (f i) &&
        (names t).all fun j => (f i != f j) || (i == j)

private def valid (s : Row) : Bool :=
  !(names s).contains 0 &&
    (0 :: names s).all fun x =>
      s.edges.any fun e =>
        (e.1 == x) && decide (e.2.1 < table.size) &&
          verifies s x (row e.2.1) e.2.2

set_option maxHeartbeats 4000000 in
set_option maxRecDepth 10000 in
private theorem checked : (List.range table.size).all (fun i => valid (row i)) = true := by
  decide +kernel

private def Separate (f : Nat → Nat) (xs : List Nat) : Prop :=
  ∀ i ∈ xs, ∀ j ∈ xs, f i = f j → i = j

private theorem rename_eq {f g : Nat → Nat} {q : Ring}
    (h : ∀ i ∈ q.map Prod.fst, f i = g i) : rename f q = rename g q :=
  List.map_congr_left fun u hu =>
    congrArg (fun n => (n, u.2)) (h u.1 (List.mem_map.mpr ⟨u, hu, rfl⟩))

private theorem rename_step (k x : Nat) (q : Ring) (f : Nat → Nat)
    (h : ∀ i ∈ q.map Prod.fst, f i = f x → i = x) :
    clockStep k (rename f q) (f x) =
      (rename f (clockStep k q x).1, (clockStep k q x).2) := by
  have mem : f x ∈ (rename f q).map Prod.fst ↔ x ∈ q.map Prod.fst := by
    constructor
    · intro hx
      obtain ⟨p, hp, hpx⟩ := List.mem_map.mp hx
      obtain ⟨u, hu, rfl⟩ := List.mem_map.mp hp
      exact List.mem_map.mpr ⟨u, hu, h u.1 (List.mem_map.mpr ⟨u, hu, rfl⟩) hpx⟩
    · intro hx
      obtain ⟨p, hp, rfl⟩ := List.mem_map.mp hx
      exact List.mem_map.mpr ⟨_, List.mem_map.mpr ⟨p, hp, rfl⟩, rfl⟩
  simp only [clockStep, mem]
  split
  · simp only [rename, List.map_map, Prod.mk.injEq, and_true]
    apply List.map_congr_left
    intro p hp
    have hp' : f p.1 = f x ↔ p.1 = x :=
      ⟨h _ (List.mem_map.mpr ⟨p, hp, rfl⟩), congrArg f⟩
    by_cases eq : p.1 = x <;> simp [hp', eq]
  · simp only [rename, List.length_map]
    split
    · simp [List.map_append]
    · simp only [List.map_append, List.map_tail, List.dropWhile_map,
        List.takeWhile_map, List.map_map, List.map_cons, List.map_nil]
      rfl

/-- A request outside the current union receives label zero. -/
private theorem extend {xs : List Nat} (fresh : 0 ∉ xs) (f : Nat → Nat)
    (h : Separate f xs) (p : Nat) :
    ∃ x ∈ 0 :: xs, ∃ g : Nat → Nat,
      (∀ i ∈ xs, g i = f i) ∧ g x = p ∧ Separate g (x :: xs) := by
  by_cases old : p ∈ xs.map f
  · obtain ⟨x, hx, rfl⟩ := List.mem_map.mp old
    refine ⟨x, List.mem_cons_of_mem _ hx, f, fun _ _ => rfl, rfl, ?_⟩
    have sub : ∀ i ∈ x :: xs, i ∈ xs := by
      intro i hi
      rcases List.mem_cons.mp hi with rfl | hi
      · exact hx
      · exact hi
    exact fun i hi j hj => h i (sub i hi) j (sub j hj)
  · let g := fun i => if i = 0 then p else f i
    have agree : ∀ i ∈ xs, g i = f i := by
      intro i hi
      have hn : i ≠ 0 := fun hi0 => fresh (hi0 ▸ hi)
      simp [g, hn]
    refine ⟨0, List.mem_cons_self, g, agree, rfl, ?_⟩
    intro i hi j hj eq
    rcases List.mem_cons.mp hi with rfl | hi <;> rcases List.mem_cons.mp hj with rfl | hj
    · rfl
    · rw [agree _ hj] at eq
      exact False.elim (old (List.mem_map.mpr ⟨_, hj, eq.symm⟩))
    · rw [agree _ hi] at eq
      exact False.elim (old (List.mem_map.mpr ⟨_, hi, eq⟩))
    · rw [agree _ hi, agree _ hj] at eq
      exact h i hi j hj eq

private def Represents (q r : Ring) (p : Nat) : Prop :=
  ∃ i : Nat, i < table.size ∧ ∃ f : Nat → Nat, Separate f (names (row i)) ∧
    q = rename f (row i).small ∧ r = rename f (row i).large ∧ p = (row i).reserve

private theorem step {q r : Ring} {p : Nat} (h : Represents q r p) (y : Nat) :
    ∃ p', Represents (clockStep 2 q y).1 (clockStep 3 r y).1 p' ∧
      2 * (clockStep 3 r y).2 + p' ≤ 3 * (clockStep 2 q y).2 + p ∧
      min 2 (p + (clockStep 2 q y).2) ≤ p' := by
  obtain ⟨i, hi, f, hf, rfl, rfl, rfl⟩ := h
  have vi := List.all_eq_true.mp checked i (List.mem_range.mpr hi)
  simp only [valid, Bool.and_eq_true, Bool.not_eq_true', List.all_eq_true,
    List.any_eq_true, beq_iff_eq, decide_eq_true_eq] at vi
  have fresh : 0 ∉ names (row i) := by
    intro h
    have c := List.contains_iff_mem.mpr h
    rw [vi.1] at c
    contradiction
  obtain ⟨x, hx, g, hg, rfl, sep⟩ := extend fresh f hf y
  obtain ⟨⟨z, j, ρ⟩, _, ⟨⟨hz, hj⟩, hv⟩⟩ := vi.2 x hx
  change z = x at hz
  subst z
  have sm : ∀ i' ∈ (row i).small.map Prod.fst, i' ∈ names (row i) :=
    fun _ hi' => List.mem_append.mpr (.inl hi')
  have lg : ∀ i' ∈ (row i).large.map Prod.fst, i' ∈ names (row i) :=
    fun _ hi' => List.mem_append.mpr (.inr hi')
  have refl : ∀ a ∈ names (row i), g a = g x → a = x :=
    fun a ha => sep a (List.mem_cons_of_mem _ ha) x List.mem_cons_self
  rw [← rename_eq (q := (row i).small) (fun a ha => hg a (sm a ha)),
      ← rename_eq (q := (row i).large) (fun a ha => hg a (lg a ha)),
      rename_step _ _ _ _ (fun a ha => refl a (sm a ha)),
      rename_step _ _ _ _ (fun a ha => refl a (lg a ha))]
  simp only [verifies, Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq,
    List.all_eq_true, List.contains_iff_mem, Bool.or_eq_true, bne_iff_ne] at hv
  obtain ⟨⟨⟨⟨hq, hr⟩, hc⟩, hm⟩, he⟩ := hv
  refine ⟨(row j).reserve, ⟨j, hj, g ∘ label ρ, ?_, ?_, ?_, rfl⟩, hc, hm⟩
  · intro a ha b hb eq
    exact ((he a ha).2 b hb).resolve_left (not_not_intro
      (sep _ (he a ha).1 _ (he b hb).1 eq))
  · rw [← hq]
    simp [rename, List.map_map, Function.comp_def]
  · rw [← hr]
    simp [rename, List.map_map, Function.comp_def]

private theorem path (w : List Nat) {q r : Ring} {p : Nat} (h : Represents q r p) :
    2 * (clockRun 3 r w).2 + min 2 (p + (clockRun 2 q w).2) ≤
      3 * (clockRun 2 q w).2 + p := by
  induction w generalizing q r p with
  | nil => simp [clockRun]; omega
  | cons y w ih =>
    obtain ⟨p', h', hc, hm⟩ := step h y
    have := ih h'
    simp only [clockRun]
    omega

private theorem empty : Represents [] [] 0 := by
  refine ⟨0, by decide, id, ?_, rfl, rfl, rfl⟩
  exact fun _ _ _ _ h => h

/-- The initial requests fill both rings and realize the first gain. -/
private def stem := [0, 1, 0, 1, 2, 3, 2]

private def small : Ring := [(2, true), (3, false)]
private def large : Ring := [(1, false), (3, false), (2, false)]

/-- Successive rounds permute the page names. The period returns to the original names. -/
private def period := [2, 3, 0, 1, 0, 0, 1, 3, 2, 3, 3, 2, 1, 0, 1, 1, 0, 2, 3, 2]

private def warm : Nat → List Nat
  | 0 => stem
  | n + 1 => warm n ++ period

private def four (w : List Nat) : Prop := ∀ x ∈ w, x < 4

private theorem runPrefix (n : Nat) :
    four (warm n) ∧ clockRun 2 [] (warm n) = (small, 4 + 8 * n) ∧
      clockRun 3 [] (warm n) = (large, 5 + 12 * n) := by
  induction n with
  | zero => unfold four; decide +kernel
  | succ n ih =>
    have good : four period := by unfold four; decide
    have s : clockRun 2 small period = (small, 8) := by decide +kernel
    have l : clockRun 3 large period = (large, 12) := by decide +kernel
    refine ⟨?_, ?_⟩
    · intro x hx
      exact (List.mem_append.mp hx).elim (ih.1 x) (good x)
    · simp only [warm, clockRun_append, ih.2.1, ih.2.2, s, l, Prod.mk.injEq, true_and]
      omega

/-- Each round costs two small misses and three large misses. Its first
three requests cost one in each ring, allowing an odd remainder. -/
private def finish (r : Fin 8) : List Nat := period.take (5 * (r.val / 2) + 3 * (r.val % 2))

private theorem runFinish : ∀ r : Fin 8,
    four (finish r) ∧ (clockRun 2 small (finish r)).2 = r.val ∧
      (clockRun 3 large (finish r)).2 = r.val + r.val / 2 := by
  unfold four
  decide +kernel

end Pair

open Pair

/-- **Lemma 6.6** (`two`), upper bound at three large frames. The paired queue
potential accounts for the compulsory initial misses. -/
theorem pair_upper (w : List Nat) :
    clockMisses 3 w ≤ clockMisses 2 w + (clockMisses 2 w - 2) / 2 := by
  unfold clockMisses
  have := path w empty
  omega

/-- **Lemma 6.6** (`two`), attainment at three large frames by the repeated
round of Lemma 6.5, truncated according to the small miss budget. -/
theorem pair_attain (j : Nat) :
    ∃ w : List Nat, (∀ x ∈ w, x < 4) ∧ clockMisses 2 w = j ∧
      clockMisses 3 w = j + (j - 2) / 2 := by
  by_cases h : j < 4
  · have cases : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by omega
    refine ⟨List.range j, ?_⟩
    rcases cases with rfl | rfl | rfl | rfl <;> decide +kernel
  let n := (j - 4) / 8
  let r : Fin 8 := ⟨(j - 4) % 8, by omega⟩
  have hsum : j = 4 + 8 * n + r.val := by unfold n r; simp; omega
  obtain ⟨hp, hs, hl⟩ := runPrefix n
  obtain ⟨hf, hs', hl'⟩ := runFinish r
  refine ⟨warm n ++ finish r, ?_, ?_⟩
  · intro x hx
    exact (List.mem_append.mp hx).elim (hp x) (hf x)
  · simp only [clockMisses, clockRun_append, hs, hl, hs', hl']
    omega

/-- **Lemma 6.6** (`two`) for capacities two and three. The exact finite
envelope holds on arbitrary words. Four names suffice for each budget
and for the supremum, expressed by testing rational upper bounds. -/
theorem pair_exact :
    (∀ w : List Nat, clockMisses 3 w ≤ clockMisses 2 w + (clockMisses 2 w - 2) / 2) ∧
    (∀ j : Nat, ∃ w : List Nat, (∀ x ∈ w, x < 4) ∧ clockMisses 2 w = j ∧
      clockMisses 3 w = j + (j - 2) / 2) ∧
    (∀ a b : Nat, (∀ w : List Nat, (∀ x ∈ w, x < 4) →
      b * clockMisses 3 w ≤ a * clockMisses 2 w) ↔ 3 * b ≤ 2 * a) := by
  refine ⟨pair_upper, pair_attain, ?_⟩
  intro a b
  constructor
  · intro bound
    obtain ⟨w, hw, hs, hl⟩ := pair_attain (2 * (b + 1))
    have h := bound w hw
    rw [hs, hl, show (2 * (b + 1) - 2) / 2 = b by omega] at h
    by_cases done : 3 * b ≤ 2 * a
    · exact done
    have key := Nat.mul_le_mul_right (b + 1) (show 2 * a + 1 ≤ 3 * b by omega)
    have hk : 2 * a * (b + 1) + (b + 1) ≤ 2 * a * (b + 1) + b := by
      rw [Nat.add_mul, Nat.one_mul] at key
      apply Nat.le_trans key
      rw [Nat.mul_comm 3 b, Nat.mul_assoc,
        show 3 * (b + 1) = 2 * (b + 1) + b + 1 by omega, Nat.mul_add, Nat.mul_one,
        Nat.mul_comm 2 a, Nat.mul_assoc]
      exact Nat.add_le_add_right h _
    omega
  · intro h w _
    have hu := pair_upper w
    have hp : 2 * clockMisses 3 w ≤ 3 * clockMisses 2 w := by omega
    apply Nat.le_of_mul_le_mul_left _ (by decide : 0 < 2)
    calc
      2 * (b * clockMisses 3 w) = b * (2 * clockMisses 3 w) := Nat.mul_left_comm ..
      _ ≤ b * (3 * clockMisses 2 w) := Nat.mul_le_mul_left b hp
      _ = 3 * b * clockMisses 2 w := by rw [Nat.mul_left_comm, Nat.mul_assoc]
      _ ≤ 2 * a * clockMisses 2 w := Nat.mul_le_mul_right _ h
      _ = 2 * (a * clockMisses 2 w) := Nat.mul_assoc ..

end ClockPaging
