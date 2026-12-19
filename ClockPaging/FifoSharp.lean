module

public import ClockPaging.Fifo

/-!
# The five-page FIFO schedule

For capacities three and four, the marks are at positions `0, 2, 4, 6, 8`
in a double scan of pages zero through four. The preparatory rotations
of Lemma 3.3 yield the queues `[4, 1, 3]` and `[1, 2, 3, 4]`, oldest first.
-/

namespace ClockPaging

private def prepare : List Nat :=
  [1, 2, 3, 4, 0, 1, 3, 4, 0, 2, 1, 4, 0, 3, 2, 1, 0, 3, 2, 4, 1, 3]

private def doubleScan : List Nat := [0, 1, 2, 3, 4, 0, 1, 2, 3, 4]

private def trace : Nat → List Nat
  | 0 => prepare
  | t + 1 => trace t ++ doubleScan

private def update (k : Nat) (q : List Nat) (x : Nat) :=
  if x ∈ q.take k then q else x :: q

/-- Admissions older than a full queue cannot influence future hits. -/
private theorem ignoreTail (k : Nat) (q extra w : List Nat) (h : k ≤ q.length) :
    w.foldl (update k) (q ++ extra) = w.foldl (update k) q ++ extra := by
  induction w generalizing q with
  | nil => rfl
  | cons x xs ih =>
    rw [List.foldl_cons, List.foldl_cons]
    have eq : update k (q ++ extra) x = update k q x ++ extra := by
      simp [update, List.take_append_of_le_length h]
      split <;> rfl
    rw [eq]
    apply ih
    unfold update
    split <;> simp [h] <;> omega

private theorem step_small (w : List Nat) (h : (fifoLog 3 w).take 3 = [3, 1, 4]) :
    fifoLog 3 (w ++ doubleScan) = [3, 1, 4, 2, 0] ++ fifoLog 3 w := by
  have hs : doubleScan.foldl (update 3) [3, 1, 4] = [3, 1, 4, 2, 0] ++ [3, 1, 4] :=
    by decide +kernel
  have he := List.take_append_drop 3 (fifoLog 3 w)
  rw [h] at he
  rw [show fifoLog 3 (w ++ doubleScan) = doubleScan.foldl (update 3) (fifoLog 3 w)
    by unfold fifoLog; rw [List.foldl_append]; rfl]
  rw [← he, ignoreTail 3 _ _ _ (by decide), hs, List.append_assoc]

private theorem step_large (w : List Nat) (h : (fifoLog 4 w).take 4 = [4, 3, 2, 1]) :
    fifoLog 4 (w ++ doubleScan) = [4, 3, 2, 1, 0, 4, 3, 2, 1, 0] ++ fifoLog 4 w := by
  have hs : doubleScan.foldl (update 4) [4, 3, 2, 1] =
      [4, 3, 2, 1, 0, 4, 3, 2, 1, 0] ++ [4, 3, 2, 1] := by decide +kernel
  have he := List.take_append_drop 4 (fifoLog 4 w)
  rw [h] at he
  rw [show fifoLog 4 (w ++ doubleScan) = doubleScan.foldl (update 4) (fifoLog 4 w)
    by unfold fifoLog; rw [List.foldl_append]; rfl]
  rw [← he, ignoreTail 4 _ _ _ (by decide), hs, List.append_assoc]

private theorem returns (t : Nat) :
    (fifoLog 3 (trace t)).take 3 = [3, 1, 4] ∧ (fifoLog 4 (trace t)).take 4 = [4, 3, 2, 1] := by
  induction t with
  | zero => decide +kernel
  | succ t ih =>
    rw [trace, step_small _ ih.1, step_large _ ih.2]
    exact ⟨rfl, rfl⟩

private theorem costs (t : Nat) :
    (∀ x ∈ trace t, x < 5) ∧ (fifoLog 3 (trace t)).length = 22 + 5 * t ∧
      (fifoLog 4 (trace t)).length = 9 + 10 * t ∧
      (∀ x, x < 5 → (fifoLog 3 (trace t)).count x ≤ 5 + t ∧
        2 * t ≤ (fifoLog 4 (trace t)).count x) := by
  induction t with
  | zero =>
    have initial : ∀ x : Fin 5, (fifoLog 3 (trace 0)).count x.val ≤ 5 := by decide +kernel
    exact ⟨by decide +kernel, by decide +kernel, by decide +kernel, fun x hx =>
      ⟨initial ⟨x, hx⟩, Nat.zero_le _⟩⟩
  | succ t ih =>
    rw [trace, step_small _ (returns t).1, step_large _ (returns t).2]
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro x hx
      have bound : ∀ y ∈ doubleScan, y < 5 := by decide
      exact (List.mem_append.mp hx).elim (ih.1 x) (bound x)
    · rw [List.length_append, ih.2.1]
      simp; omega
    · rw [List.length_append, ih.2.2.1]
      simp; omega
    · intro x hx
      have small : ∀ y : Fin 5, [3, 1, 4, 2, 0].count y.val = 1 := by decide
      have large : ∀ y : Fin 5, [4, 3, 2, 1, 0, 4, 3, 2, 1, 0].count y.val = 2 := by decide
      rw [List.count_append, List.count_append, small ⟨x, hx⟩, large ⟨x, hx⟩]
      have := ih.2.2.2 x hx
      omega

private theorem overcome (a b t : Nat) (h : a < 2 * b) (ht : 22 * a < t)
    (u v : Nat) (hs : u ≤ 22 + t) (hl : 2 * t ≤ v) : a * u < b * v := by
  calc
    a * u ≤ a * (22 + t) := Nat.mul_le_mul_left a hs
    _ < (a + 1) * t := by rw [Nat.mul_add, Nat.mul_comm a 22, Nat.add_mul, Nat.one_mul]; omega
    _ ≤ 2 * b * t := Nat.mul_le_mul_right t h
    _ = b * (2 * t) := by rw [Nat.mul_comm 2 b, Nat.mul_assoc]
    _ ≤ b * v := Nat.mul_le_mul_left b hl

/-- **Theorem 3.1** (`fifoall`), simultaneous approximation at capacities
three and four. A common word exceeds any target ratio less than two,
both in total and on each of its five names. -/
public theorem fifo_three_four_pages (a b : Nat) (h : a < 2 * b) :
    ∃ w : List Nat, (∀ x ∈ w, x < 5) ∧ a * (fifoLog 3 w).length < b * (fifoLog 4 w).length ∧
      (∀ x, x < 5 → a * (fifoLog 3 w).count x < b * (fifoLog 4 w).count x) := by
  let t := 22 * a + 1
  obtain ⟨hn, hs, hl, hp⟩ := costs t
  refine ⟨trace t, hn, ?_, ?_⟩
  · exact overcome a b (5 * t) h (by unfold t; omega) _ _ (by omega) (by omega)
  · intro x hx
    obtain ⟨hu, hv⟩ := hp x hx
    exact overcome a b t h (by unfold t; omega) _ _ (by omega) hv

/-- **Theorem 3.1** (`fifoall`), the exact ratio at capacities three and
four on five names, expressed through its rational upper bounds. -/
public theorem fifo_three_four (a b : Nat) :
    (∀ w : List Nat, (∀ x ∈ w, x < 5) →
      b * (fifoLog 4 w).length ≤ a * (fifoLog 3 w).length) ↔ 2 * b ≤ a := by
  constructor
  · intro bound
    apply Nat.le_of_not_lt
    intro h
    obtain ⟨w, hw, hlt, _⟩ := fifo_three_four_pages a b h
    exact Nat.not_lt_of_ge (bound w hw) hlt
  · intro h w _
    have hu : (fifoLog 4 w).length ≤ 2 * (fifoLog 3 w).length :=
      fifo_total 3 4 (by decide) (by decide) w
    calc
      b * (fifoLog 4 w).length ≤ b * (2 * (fifoLog 3 w).length) := Nat.mul_le_mul_left b hu
      _ = 2 * b * (fifoLog 3 w).length := by rw [← Nat.mul_assoc, Nat.mul_comm b 2]
      _ ≤ a * (fifoLog 3 w).length := Nat.mul_le_mul_right _ h

end ClockPaging
