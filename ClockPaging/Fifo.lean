module

public import ClockPaging.Defs

/-!
# FIFO misses on an individual page

A small residency begins with an admission of `x`. After the first large
miss on `x` in that residency, each further large miss on `x` requires at
least `M - m + 1` intervening small misses on other names. The proof keeps
the two lists of intervening admissions in newest-first order.
-/

namespace ClockPaging

private theorem fifoLog_append (k : Nat) (w : List Nat) (y : Nat) :
    fifoLog k (w ++ [y]) =
      if y ∈ (fifoLog k w).take k then fifoLog k w else y :: fifoLog k w := by
  simp only [fifoLog, List.foldl_append, List.foldl_cons, List.foldl_nil]
  rfl

private theorem age_lt {x m : Nat} {q : List Nat} (hx : x ∈ q.take m) :
    q.idxOf x < m := by
  have hi := List.idxOf_lt_length_of_mem hx
  rw [List.length_take] at hi
  conv => lhs; arg 2; rw [← List.take_append_drop m q]
  rw [List.idxOf_append, ite_eq_left hx]
  omega

private theorem mem_before {x m : Nat} {a q : List Nat} (hx : x ∉ a)
    (hs : x ∈ (a ++ q).take m) : x ∈ q.take m := by
  rw [List.take_append, List.mem_append] at hs
  exact List.take_subset_take_left q (Nat.sub_le _ _)
    (hs.resolve_left fun h => hx (List.take_subset m a h))

private theorem available (a q : List Nat) (m : Nat) :
    (a ++ q).take m ⊆ a ++ q.take m := by
  intro y hy
  rw [List.take_append, List.mem_append] at hy
  exact List.mem_append.mpr (hy.imp (fun h => List.take_subset m a h)
    (fun h => List.take_subset_take_left q (Nat.sub_le _ _) h))

/-- The small log at the last large miss on `x` is `s`, followed in time
by small admissions `a` and large admissions `b`. Each page in `b` must have
been available to the small run, either initially or through `a`. -/
private structure Account (x m M d K : Nat) (q Q : List Nat) : Prop where
  bound : Q.count x ≤ K * q.count x
  live : x ∈ q.take m →
    Q.count x ≤ K * (q.count x - 1) ∨
    ∃ a b s t : List Nat,
      q = a ++ s ∧ x ∉ a ∧ x ∈ s.take m ∧
      Q = b ++ x :: t ∧ x ∉ b ∧ b ⊆ a ++ s.take m ∧
      Q.count x ≤ K * (q.count x - 1) + 1 + s.idxOf x / d
  distinct : (Q.take M).Nodup

variable {x m M d K : Nat} {q Q : List Nat}

/-- The latest `M` large admissions between misses on `x` are distinct. With
`x` they use at least `M+1` names, at most `m` of which were in the small
cache at the start of the interval. -/
private theorem spacing {a b s t : List Nat} (hmM : m < M)
    (hx : x ∈ s.take m) (hxb : x ∉ b) (hsub : b ⊆ a ++ s.take m)
    (hnd : ((b ++ x :: t).take M).Nodup) (hout : x ∉ (b ++ x :: t).take M) :
    M - m + 1 ≤ a.length := by
  have hb : M ≤ b.length := by
    apply Nat.le_of_not_lt
    intro h
    rw [List.take_append, List.take_cons (by omega : 0 < M - b.length)] at hout
    exact hout (List.mem_append_right _ List.mem_cons_self)
  rw [List.take_append_of_le_length hb] at hnd
  have hnodup : (x :: b.take M).Nodup :=
    List.nodup_cons.mpr ⟨fun hn => hxb (List.take_subset M b hn), hnd⟩
  have hlen := hnodup.length_le_of_subset
    (List.cons_subset.mpr ⟨List.mem_append_right a hx, (List.take_subset M b).trans hsub⟩)
  rw [List.length_cons, List.length_take, List.length_append, List.length_take] at hlen
  omega

/-- If the next request for a small resident `x` misses in the large run,
there is room for it in the allowance of the current residency. -/
private theorem Account.next_miss (H : Account x m M d K q Q)
    (hmM : m < M) (hd : d = M - m + 1)
    (hs : x ∈ q.take m) (hb : x ∉ Q.take M) :
    Q.count x ≤ K * (q.count x - 1) + q.idxOf x / d := by
  rcases H.live hs with h | ⟨a, b, s, t, rfl, hxa, hx, rfl, hxb, hsub, hbound⟩
  · exact Nat.le_trans h (Nat.le_add_right _ _)
  have hlen := spacing hmM hx hxb hsub H.distinct hb
  have hle := Nat.div_le_div_right (c := d)
    (Nat.add_le_add_left (by omega : d ≤ a.length) (s.idxOf x))
  rw [Nat.add_div_right _ (by omega : 0 < d)] at hle
  rw [List.idxOf_append, ite_eq_right hxa]
  omega

/-- Requests on other pages extend the lists of intervening admissions. -/
private theorem Account.other (H : Account x m M d K q Q)
    {u v : List Nat} (hu : x ∉ u) (hv : x ∉ v) (hsub : v ⊆ u ++ q.take m)
    (hnd : ((v ++ Q).take M).Nodup) : Account x m M d K (u ++ q) (v ++ Q) := by
  have cu : (u ++ q).count x = q.count x := by
    rw [List.count_append, List.count_eq_zero.mpr hu, Nat.zero_add]
  have cv : (v ++ Q).count x = Q.count x := by
    rw [List.count_append, List.count_eq_zero.mpr hv, Nat.zero_add]
  refine ⟨by rw [cu, cv]; exact H.bound, ?_, hnd⟩
  intro hs
  rw [cu, cv]
  rcases H.live (mem_before hu hs) with h | ⟨a, b, s, t, rfl, hxa, hx, rfl, hxb, hab, hbound⟩
  · exact Or.inl h
  right
  refine ⟨u ++ a, v ++ b, s, t, by rw [List.append_assoc], ?_, hx,
    by rw [List.append_assoc], ?_, ?_, hbound⟩
  · simp [hu, hxa]
  · simp [hv, hxb]
  · rw [List.append_assoc]
    intro y hy
    rcases List.mem_append.mp hy with hyv | hyb
    · exact List.mem_append.mpr ((List.mem_append.mp (hsub hyv)).imp id (fun h => available a s m h))
    · exact List.mem_append_right u (hab hyb)

private theorem distinct_cons {y k : Nat} {s : List Nat} (hk : 0 < k)
    (hf : y ∉ s.take k) (hn : (s.take k).Nodup) : ((y :: s).take k).Nodup := by
  rw [List.take_cons hk]
  have hsub := List.take_sublist_take_left (l := s) (Nat.sub_le k 1)
  exact List.nodup_cons.mpr ⟨fun h => hf (hsub.subset h), hsub.nodup hn⟩

private theorem bound_residency (hmM : m < M) (hd : d = M - m + 1) (hK : K = M / d)
    (hs : x ∈ q.take m) :
    K * (q.count x - 1) + q.idxOf x / d + 1 ≤ K * q.count x := by
  have hlt := age_lt hs
  have hq := List.count_pos_iff.mpr (List.take_subset _ _ hs)
  have hle := Nat.div_le_div_right (c := d) (by omega : q.idxOf x + d ≤ M)
  rw [Nat.add_div_right _ (by omega : 0 < d)] at hle
  conv => rhs; arg 2; rw [← Nat.sub_add_cancel hq]
  rw [Nat.mul_add _ _ 1, Nat.mul_one]
  rw [Nat.add_assoc]
  exact Nat.add_le_add_left (hK.symm ▸ hle) _

private theorem Account.large_miss (hmM : m < M) (hd : d = M - m + 1) (hK : K = M / d)
    (hs : x ∈ q.take m) (hb : x ∉ Q.take M) (hn : (Q.take M).Nodup)
    (h : Q.count x ≤ K * (q.count x - 1) + q.idxOf x / d) :
    Account x m M d K q (x :: Q) := by
  refine ⟨?_, ?_, distinct_cons (by omega) hb hn⟩
  · rw [List.count_cons_self]
    exact Nat.le_trans (Nat.succ_le_succ h) (bound_residency hmM hd hK hs)
  · intro _
    right
    refine ⟨[], [], q, Q, rfl, by simp, hs, rfl, by simp, by simp, ?_⟩
    rw [List.count_cons_self]
    omega

private theorem Account.step (H : Account x m M d K q Q)
    (hm : 0 < m) (hmM : m < M) (hd : d = M - m + 1) (hK : K = M / d)
    (y : Nat) :
    Account x m M d K (if y ∈ q.take m then q else y :: q)
      (if y ∈ Q.take M then Q else y :: Q) := by
  by_cases hy : y = x
  · subst y
    by_cases hs : x ∈ q.take m
    · rw [ite_eq_left hs]
      split
      · exact H
      · rename_i hb
        exact Account.large_miss hmM hd hK hs hb H.distinct (H.next_miss hmM hd hs hb)
    · rw [ite_eq_right hs]
      have hlive : x ∈ (x :: q).take m := by rw [List.take_cons hm]; simp
      split
      · refine ⟨?_, ?_, H.distinct⟩
        · rw [List.count_cons_self, Nat.mul_succ]
          exact Nat.le_trans H.bound (Nat.le_add_right _ _)
        · intro _
          left
          rw [List.count_cons_self, Nat.add_sub_cancel]
          exact H.bound
      · rename_i hb
        apply Account.large_miss hmM hd hK hlive hb H.distinct
        rw [List.count_cons_self, Nat.add_sub_cancel]
        exact Nat.le_trans H.bound (Nat.le_add_right _ _)
  · have hn : x ∉ [y] := by simp [Ne.symm hy]
    by_cases hs : y ∈ q.take m
    · rw [ite_eq_left hs]
      split
      · exact H
      · rename_i hb
        exact H.other (u := []) (v := [y]) (by simp) hn (by simp [hs])
          (distinct_cons (by omega) hb H.distinct)
    · rw [ite_eq_right hs]
      split
      · exact H.other (u := [y]) (v := []) hn (by simp) (by simp) H.distinct
      · rename_i hb
        exact H.other (u := [y]) (v := [y]) hn hn (by simp)
          (distinct_cons (by omega) hb H.distinct)

private theorem account (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) (x : Nat) :
    Account x m M (M - m + 1) (M / (M - m + 1)) (fifoLog m w) (fifoLog M w) := by
  rw [← List.reverse_reverse w]
  induction w.reverse with
  | nil => exact ⟨by simp [fifoLog], by simp [fifoLog], by simp [fifoLog]⟩
  | cons y ys ih =>
    rw [List.reverse_cons, fifoLog_append, fifoLog_append]
    exact ih.step h h' rfl rfl y

/-- **Theorem 3.1** (`fifoall`), pagewise upper bound. -/
public theorem fifo_pagewise (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) (x : Nat) :
    (fifoLog M w).count x ≤ (M / (M - m + 1)) * (fifoLog m w).count x :=
  (account m M h h' w x).bound

private theorem price_split (p : Nat → Nat) (s : List Nat) (x : Nat) :
    (s.map p).sum = s.count x * p x + ((s.filter (· != x)).map p).sum := by
  induction s with
  | nil => simp
  | cons y s ih =>
    by_cases h : y = x
    · subst y
      simp [ih, Nat.succ_mul, Nat.add_comm, Nat.add_assoc]
    · simp [h, ih, List.count_cons_of_ne h, Nat.add_left_comm]

private theorem erase_price_page {s S : List Nat} {k : Nat} (x : Nat)
    (h : ∀ y, S.count y ≤ k * s.count y) (y : Nat) :
    (S.filter (· != x)).count y ≤ k * (s.filter (· != x)).count y := by
  by_cases he : y = x
  · subst y
    rw [List.count_eq_zero.mpr (by simp)]
    exact Nat.zero_le _
  · rw [List.count_filter (by simp [he]), List.count_filter (by simp [he])]
    exact h y

private theorem price_le (p : Nat → Nat) (q Q : List Nat) (K : Nat)
    (h : ∀ x, Q.count x ≤ K * q.count x) :
    (Q.map p).sum ≤ K * (q.map p).sum := by
  match q with
  | [] =>
    cases Q with
    | nil => simp
    | cons y ys =>
      have := h y
      simp at this
  | x :: xs =>
    have hrec := price_le p ((x :: xs).filter (· != x)) (Q.filter (· != x)) K
      (erase_price_page x h)
    rw [price_split p Q x, price_split p (x :: xs) x, Nat.mul_add, ← Nat.mul_assoc]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (h x)) hrec
termination_by q.length
decreasing_by
  simp
  have := List.length_filter_le (fun n => n != x) xs
  omega

/-- **Theorem 3.1** (`fifoall`). Fixed natural costs can be assigned independently to the pages. -/
public theorem fifo_weighted (m M : Nat) (h : 0 < m) (h' : m < M)
    (w : List Nat) (p : Nat → Nat) :
    ((fifoLog M w).map p).sum ≤ (M / (M - m + 1)) * ((fifoLog m w).map p).sum :=
  price_le p _ _ _ (fifo_pagewise m M h h' w)

private theorem unit_cost (q : List Nat) : (q.map (fun _ => 1 : Nat → Nat)).sum = q.length := by
  induction q with
  | nil => simp
  | cons _ _ ih => simp [ih, Nat.add_comm]

/-- **Theorem 3.1** (`fifoall`), upper bound for the total misses. -/
public theorem fifo_total (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat) :
    (fifoLog M w).length ≤ (M / (M - m + 1)) * (fifoLog m w).length := by
  simpa only [unit_cost] using fifo_weighted m M h h' w (fun _ => 1)

private theorem log_nonempty (m : Nat) (w : List Nat) (hw : w ≠ []) : fifoLog m w ≠ [] := by
  revert hw
  rw [← List.reverse_reverse w]
  induction w.reverse with
  | nil => simp
  | cons y ys ih =>
    intro _
    rw [List.reverse_cons, fifoLog_append]
    split
    · rename_i hmem
      exact List.ne_nil_of_mem (List.take_subset _ _ hmem)
    · simp

/-- The latest small admission opens a residency with no subsequent small
misses, hence at most one large miss on the page admitted. -/
private theorem last_charge (H : Account x m M d K (x :: q) Q) (hm : 0 < m) :
    Q.count x ≤ K * q.count x + 1 := by
  have hlive : x ∈ (x :: q).take m := by rw [List.take_cons hm]; simp
  rcases H.live hlive with h | ⟨a, b, s, t, hq, hxa, _, _, _, _, hbound⟩
  · rw [List.count_cons_self, Nat.add_sub_cancel] at h
    exact Nat.le_trans h (Nat.le_add_right _ _)
  have hage : (x :: q).idxOf x = 0 := List.idxOf_cons_self
  rw [hq, List.idxOf_append, ite_eq_right hxa] at hage
  rw [List.count_cons_self, Nat.add_sub_cancel, show s.idxOf x = 0 by omega,
    Nat.zero_div, Nat.add_zero] at hbound
  exact hbound

/-- **Theorem 3.1** (`fifoall`), strict inequality on finite nonempty words
when the factor is greater than one. -/
public theorem fifo_strict (m M : Nat) (h : 0 < m) (h' : m < M) (w : List Nat)
    (hw : w ≠ []) (hK : 1 < M / (M - m + 1)) :
    (fifoLog M w).length < (M / (M - m + 1)) * (fifoLog m w).length := by
  cases hq : fifoLog m w with
  | nil => exact False.elim (log_nonempty m w hw hq)
  | cons x q =>
    have H := account m M h h' w x
    rw [hq] at H
    have hc := last_charge H h
    have hcount : (fifoLog M w).count x < M / (M - m + 1) * (x :: q).count x := by
      rw [List.count_cons_self, Nat.mul_succ]
      omega
    have hprice := price_le (fun _ => 1) _ _ _ (erase_price_page x (fifo_pagewise m M h h' w))
    rw [hq] at hprice
    have htotal := Nat.add_lt_add_of_lt_of_le (Nat.mul_lt_mul_of_pos_right hcount
      (by decide : 0 < 1)) hprice
    rw [Nat.mul_assoc, ← Nat.mul_add, ← price_split (fun _ => 1) (fifoLog M w) x,
      ← price_split (fun _ => 1) (x :: q) x, unit_cost, unit_cost] at htotal
    exact htotal

end ClockPaging
