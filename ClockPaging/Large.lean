module

public import ClockPaging.Scan

/-!
# The large ring in the pagewise CLOCK construction

At each period boundary the hand points to a marked `x`. One scan marks
all other pages, so the miss on `z` clears the ring and evicts `x`. The
next request restores `x`, and a scan restores the order and the bits.
-/

namespace ClockPaging

private def Tracks (k x : Nat) (q : Ring) (w : List Nat) (r : Ring) (n : Nat) : Prop :=
  (clockRun k q w).1 = r ∧ clockPage k x q w = n

variable {k x y n : Nat} {q r s : Ring} {w : List Nat}

private theorem hit {b : Bool} (k : Nat) (hl : x ∉ q.map Prod.fst) (hr : x ∉ r.map Prod.fst) :
    clockStep k (q ++ (x, b) :: r) x = (q ++ (x, true) :: r, 0) := by
  have skip (t : Ring) (h : x ∉ t.map Prod.fst) :
      t.map (fun a => if a.1 = x then (x, true) else a) = t := by
    refine (List.map_congr_left (g := id) ?_).trans (List.map_id t)
    intro a ha
    have hx : a.1 ≠ x := fun he => h (List.mem_map.mpr ⟨a, ha, he⟩)
    exact ite_eq_right hx
  simp [clockStep, skip q hl, skip r hr]

private theorem replace_head {p : Nat} (h : y ∉ ((p, false) :: q).map Prod.fst)
    (hk : k = q.length + 1) :
    clockStep k ((p, false) :: q) y = (q ++ [(y, false)], 1) := by
  simp [clockStep, hk, show y ≠ p ∧ y ∉ q.map Prod.fst by simpa using h]

private theorem Tracks.cons {p t : Nat} (h : clockStep k q p = (s, t))
    (hr : Tracks k x s w r n) :
    Tracks k x q (p :: w) r ((if p = x then t else 0) + n) := by
  simp [Tracks, clockRun, clockPage, h, hr.1, hr.2]

private theorem Tracks.other {t : Nat} (hy : y ≠ x) (h : clockStep k q y = (s, t))
    (hr : Tracks k x s w r n) : Tracks k x q (y :: w) r n := by
  simpa [hy] using Tracks.cons h hr

private theorem Tracks.touch (h : clockStep k q x = (s, 0)) (hr : Tracks k x s w r n) :
    Tracks k x q (x :: w) r n := by
  simpa using Tracks.cons h hr

private theorem Tracks.empty : Tracks k x q [] q 0 := ⟨rfl, rfl⟩

private theorem Tracks.append {v : List Nat} {m : Nat} (hu : Tracks k x q w s n)
    (hv : Tracks k x s v r m) : Tracks k x q (w ++ v) r (n + m) := by
  simp [Tracks, clockRun_append, clockPage_append, hu.1, hu.2, hv.1, hv.2]

private theorem scan_cons (x y : Nat) (ys : List Nat) :
    scan x (y :: ys) = x :: y :: scan x ys := by simp [scan]

private def marked (ys : List Nat) : Ring := ys.map fun y => (y, true)

private theorem mark_all (k x : Nat) (a b : List Nat) (hd : (x :: (a ++ b)).Nodup) :
    Tracks k x ((x, true) :: (marked a ++ clear b))
      (scan x b) ((x, true) :: marked (a ++ b)) 0 := by
  induction b generalizing a with
  | nil => simpa [scan, clear] using (Tracks.empty (k := k) (x := x)
      (q := (x, true) :: marked a))
  | cons y ys ih =>
    obtain ⟨hx, ha⟩ := List.nodup_cons.mp hd
    obtain ⟨_, hy, hab⟩ := List.nodup_append.mp ha
    have hy₁ : y ∉ a := fun h => hab y h y List.mem_cons_self rfl
    have hy₂ := (List.nodup_cons.mp hy).1
    simp only [List.mem_append, List.mem_cons, not_or] at hx
    rw [scan_cons]
    apply Tracks.touch (hit (q := []) (r := marked a ++ clear (y :: ys)) (b := true)
      k (by simp) (by simp [marked, clear, Function.comp_def, hx]))
    have hyx := Ne.symm hx.2.1
    apply Tracks.other hyx
      (hit (q := (x, true) :: marked a) (r := clear ys) (b := false) k
        (by simp [marked, Function.comp_def, hyx, hy₁]) (by simp [clear, Function.comp_def, hy₂]))
    simpa [marked] using ih (a ++ [y]) (by simpa using hd)

/-- During the initial scan unfilled slots precede `z`. During a period
the same slots contain the remaining pages to evict, in order. -/
private def waiting (full : Bool) (ys : List Nat) : Ring :=
  if full then clear ys else []

private theorem restore (k x z : Nat) (a b : List Nat) (full bit : Bool)
    (hd : (x :: z :: (a ++ b)).Nodup) (hb : b ≠ []) (hk : k = (a ++ b).length + 1) :
    Tracks k x (waiting full b.tail ++ (z, false) :: (x, bit) :: clear a)
      (scan x b) ((x, true) :: clear (a ++ b)) 0 := by
  induction b generalizing a bit with
  | nil => exact False.elim (hb rfl)
  | cons y ys ih =>
    obtain ⟨hx, ha⟩ := List.nodup_cons.mp hd
    obtain ⟨hz, hn⟩ := List.nodup_cons.mp ha
    obtain ⟨_, hy, hab⟩ := List.nodup_append.mp hn
    have hy₁ : y ∉ a := fun h => hab y h y List.mem_cons_self rfl
    have hy₂ := (List.nodup_cons.mp hy).1
    simp only [List.mem_append, List.mem_cons, not_or] at hx hz
    have hyx := Ne.symm hx.2.2.1
    have hyz := Ne.symm hz.2.1
    rw [scan_cons, List.tail_cons]
    have hhit := hit (x := x) (q := waiting full ys ++ [(z, false)]) (r := clear a)
      (b := bit) k (by cases full <;> simp [waiting, clear, Function.comp_def, hx])
      (by simp [clear, Function.comp_def, hx])
    rw [List.append_assoc, List.append_assoc] at hhit
    apply Tracks.touch hhit
    cases ys with
    | nil =>
      have hstep := replace_head (p := z) (q := (x, true) :: clear a) (k := k) (y := y)
        (by simp [clear, Function.comp_def, hyz, hyx, hy₁]) (by simpa [clear] using hk)
      have hw : waiting full [] = [] := by cases full <;> rfl
      rw [hw, List.nil_append]
      apply Tracks.other hyx hstep
      simpa [clear, scan] using (Tracks.empty (k := k) (x := x)
        (q := (x, true) :: clear (a ++ [y])))
    | cons t ts =>
      have hrec := ih (a ++ [y]) true (by simpa using hd) (by simp) (by simpa using hk)
      cases full with
      | false =>
        have hstep : clockStep k ((z, false) :: (x, true) :: clear a) y =
            ((z, false) :: (x, true) :: clear (a ++ [y]), 1) := by
          have hlt : a.length + 2 < k := by simp at hk; omega
          simp [clockStep, clear, Function.comp_def, hyz, hyx, hy₁, hlt]
        apply Tracks.other hyx hstep
        simpa [waiting] using hrec
      | true =>
        have hstep := replace_head (p := t) (q := clear ts ++ (z, false) :: (x, true) :: clear a)
          (k := k) (y := y) (by simp at hy₂; simp [clear, Function.comp_def, hyz, hyx, hy₁, hy₂])
          (by simp [clear] at hk ⊢; omega)
        apply Tracks.other hyx hstep
        simpa [waiting, clear] using hrec

/-- An all-marked ring clears in one turn before the head is evicted. -/
private theorem clear_turn (x z : Nat) (ys : List Nat) (hz : z ∉ x :: ys) :
    clockStep (ys.length + 1) ((x, true) :: marked ys) z = (clear ys ++ [(z, false)], 1) := by
  have hdrop : (marked ys).dropWhile Prod.snd = [] := by
    clear hz
    induction ys with
    | nil => rfl
    | cons y ys ih =>
      rw [show marked (y :: ys) = (y, true) :: marked ys from rfl, List.dropWhile_cons_of_pos rfl]
      exact ih
  have htake : (marked ys).takeWhile Prod.snd = marked ys := by
    clear hz hdrop
    induction ys with
    | nil => rfl
    | cons y ys ih =>
      rw [show marked (y :: ys) = (y, true) :: marked ys from rfl, List.takeWhile_cons_of_pos rfl,
        ih]
  have hm : z ∉ ((x, true) :: marked ys).map Prod.fst := by
    simpa [marked, Function.comp_def] using hz
  have hs : ¬ ((x, true) :: marked ys).length < ys.length + 1 := by simp [marked]
  rw [clockStep, ite_eq_right hm, ite_eq_right hs]
  simp only [List.dropWhile_cons_of_pos (by rfl : (x, true).2 = true), hdrop,
    List.takeWhile_cons_of_pos (by rfl : (x, true).2 = true), htake]
  simp [marked, clear, Function.comp_def]

/-- The large ring fills in order, then evicts `z` on the final name. -/
public theorem large_start (x z : Nat) (ys : List Nat) (hd : (x :: z :: ys).Nodup)
    (hl : 2 ≤ ys.length) :
    (clockRun (ys.length + 1) [] (start x z ys)).1 = (x, true) :: clear ys ∧
    clockPage (ys.length + 1) x [] (start x z ys) = 1 := by
  have hxz := (List.nodup_cons.mp hd).1
  simp only [List.mem_cons, not_or] at hxz
  have hstart : Tracks (ys.length + 1) x [] [z, x] [(z, false), (x, false)] 1 := by
    simp [Tracks, clockRun, clockPage, clockStep, hxz.1, Ne.symm hxz.1,
      show 1 < ys.length + 1 by omega]
  have hscan := restore (ys.length + 1) x z [] ys false false hd
    (List.length_pos_iff.mp (by omega)) rfl
  exact hstart.append hscan

/-- One period restores the large ring and costs exactly one fault on `x`. -/
public theorem large_period (x z : Nat) (ys : List Nat) (hd : (x :: z :: ys).Nodup)
    (hl : 2 ≤ ys.length) :
    (clockRun (ys.length + 1) ((x, true) :: clear ys) (period x z ys)).1 =
      (x, true) :: clear ys ∧
    clockPage (ys.length + 1) x ((x, true) :: clear ys) (period x z ys) = 1 := by
  obtain ⟨hx, hz⟩ := List.nodup_cons.mp hd
  simp only [List.mem_cons, not_or] at hx
  have hm := mark_all (ys.length + 1) x [] ys (List.nodup_cons.mpr ⟨hx.2,
    (List.nodup_cons.mp hz).2⟩)
  have hturn := clear_turn x z ys (by simp [Ne.symm hx.1, (List.nodup_cons.mp hz).1])
  have htouch := hit (x := x) (q := []) (r := marked ys) (b := true) (ys.length + 1)
    (by simp) (by simp [marked, Function.comp_def, hx.2])
  have hstep : clockStep (ys.length + 1) (clear ys ++ [(z, false)]) x =
      (clear ys.tail ++ [(z, false), (x, false)], 1) := by
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      have hh := replace_head (p := y) (q := clear ys ++ [(z, false)])
        (k := (y :: ys).length + 1) (y := x)
        (by simp at hx; simp [clear, Function.comp_def, hx]) (by simp [clear])
      simpa [clear] using hh
  have he : Tracks (ys.length + 1) x ((x, true) :: marked ys) [x, z, x]
      (clear ys.tail ++ [(z, false), (x, false)]) 1 := by
    apply Tracks.touch htouch
    apply Tracks.other (Ne.symm hx.1) hturn
    simpa using Tracks.cons (x := x) hstep Tracks.empty
  have hscan := restore (ys.length + 1) x z [] ys true false hd
    (List.length_pos_iff.mp (by omega)) rfl
  exact (hm.append he).append hscan

end ClockPaging
