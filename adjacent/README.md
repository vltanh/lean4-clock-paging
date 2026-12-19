# An improved hand bound and the adjacent equality case

Use two initially empty one-bit CLOCK rings of capacities $m<M$ on the same request word. Insertion clears the reference bit. A hit sets it. Each miss clears and passes marked slots, replaces the first clear slot and advances past it. Write $d=M-m+1$, $S=G_m$, $B=G_M$, and $A=\sup B/S$ over nonempty finite words.

**Theorem.** For $m\ge5$,

$$
d B\le (2M-d-1)S,\qquad A(m,M)\le 1+\frac{2m-3}{d}.
$$

The [separated pair construction](construction.md) gives $A(m,m+1)\ge2\lfloor m/2\rfloor-1$ for $m\ge6$. For adjacent capacities the upper theorem gives $A(m,m+1)\le m-1/2$. Equality holds at $m=5$ and the bound is **strict for every $m\ge6$**. The proof is combinatorial. In particular it provides an independent upper proof for the 5-to-6 computation. Strictness alone does not give the exact answer for the other adjacent pairs.

For adjacent capacities, a [second argument](strict.md) extends the upper inequality to all $m\ge2$ and proves that equality occurs precisely for $m=2,5$. It replaces the distribution of charges below by a count of the lifetimes of two private pages.

## 1. Account for the large hand

Treat vacant slots as distinct clear dummy pages never requested, different across the two rings. Update the small ring first. Call a small miss an admission, a miss in both rings a joint, a small miss alone a loss and a large miss alone a gain. Count each large inspection, also during fill, as one tick. At each tick the pending page is in the small ring and absent from the large ring. There are at least $d$ private pages, meaning large residents outside the small ring.

Index admissions by $i$. Let $t_i$ be the number of ticks completed just before admission $i$, and put $T_i=t_{i+1}-t_i$. We have

$$T_i+T_{i+1}\le 2M.$$

Otherwise compare the first tick after $t_i$ and the tick $2M$ later. Every slot has been visited twice in between. Each resident at the latter tick must therefore have been in the small ring at some time from the first tick onward. A page that was private throughout could neither be refreshed nor survive both visits. Making $d\ge2$ of them private requires at least two more admissions. Equivalently, if the first tick starts after some losses, there are even fewer admissions available.

Let $r$ be the position in large hand order, starting at 1. Write $c$ for a large bit, and call $M-r$ the age. It counts ticks since the last visit for any slot visited so far. Use the potential

$$P=\sum_{\rm private}\big(r+(m-1)c\big).$$

At admission $i$ the small victim, if shared, becomes private. Define its cost $b_i$ as $2M-d$ less the potential added, so a marked victim costs its age, a clear victim costs its age plus $m-1$, and an absent victim costs $2M-d$. A loss also removes a private page, releasing its former potential $R_i\ge1$. Common hits do not change the potential.

At a tick with $n$ private pages, replacement drops the potential by $n$. A pass over a private mark drops it by $n-d$, and a pass over a common mark by $n$. Thus

$$
(2M-d)S-dB=P_{\rm end}-P_{\rm start}
 +\sum b_i+\sum_{\rm losses}R_i
 +\sum_{\rm ticks}(n-d)+d\,N,
$$

where $N$ counts passes over marked common pages, called common passes below. We will pay one unit per admission from these terms.

## 2. Where to charge an admission

Use one unit of $b_i$ if positive. A loss with $b_i=0$ uses one unit of $R_i$. It remains to pay for joints with $b_i=0$.

A mark on a shared page has an **endpoint**. Follow the page until it is passed while common, or becomes private on a small eviction, whichever occurs first. Additional hits leave the endpoint unchanged. An outstanding mark at the end of a finite word is handled in Section 3. A pass supplies $d$ units and a new private page supplies $b_k$ at its admission $k$.

If the preceding admission was a loss, use a second unit of that loss's $R$ when $R\ge2$. If $R=1$, use one unit at the endpoint of the mark caused by the loss. This page was at position 1 and now has age $M-1$ until the next tick.

In the other cases admission $i$ is a zero-cost joint preceded by a joint. Its victim is the most recent large installation, marked again after installation. The last hit also marked it in the small ring, with no intervening admission. To evict a marked small page the hand must start on it and sweep the entire ring, clearing every bit. Call this a full sweep. The preceding joint's arrival, at the small tail, cannot be the victim. The most recent installation was consequently a gain.

* **Long interval.** If $T_i>M$, then $T_{i-1}\le M$. The preceding joint's arrival was still present in the large ring at $i$, since its installation was at least one tick after $t_{i-1}$. It had to be hit to allow the full sweep. It stays shared up to its next inspection during $T_i$. Charge one unit to that common pass.
* **Short interval with a costly successor.** If $T_i\le M$ and $b_{i+1}\ge2$, use a second unit of $b_{i+1}$.
* **Short interval with a cheap successor.** Suppose $T_i\le M$ and $b_{i+1}\le1$. The next victim is marked at age zero or one. Its slot must have been visited after $t_i$, since the slot of age zero at $t_i$ became private then and no intervening admission could reclaim it. The mark thus required a small hit since admission $i$. This forces a second full sweep. Also $T_i\ge2$, since a single tick would leave only the new small tail eligible at age zero. The joint arrival $x_i$ had to be hit while shared and survives this sweep. Charge one unit at its mark's endpoint if it is a common pass or a birth with $b_k\ge3$. For a birth with $b_k\le2$, use the distribution below.

For this last exception, at time $t_{i+1}$ the age of $x_i$ is at most two. Between its installation and this boundary there have been at most two ticks. All $m$ small pages have been touched since the reset at $i$, making them all large residents as well. At least $m-3$ are at ages at least three. Each of those is marked in the large ring, since it was hit after the reset and has not been inspected since. Distribute the unit equally over the endpoints of any $m-3$ of those marks. The distribution times $t_{i+1}$ are separated by at least two ticks, because the corresponding intervals are disjoint and each has length at least two.

## 3. Check the available amounts

A shared marked episode ends on its first common pass or transition to private. It can receive at most one direct charge arising from its own admission (the loss case or the short case). A common pass can also receive a long-interval charge. If it does, the episode starts with the preceding joint's arrival and ends during the long interval. No distribution can use it. The only possible intervening admission boundary is the start of that long interval, where a distribution for this very arrival would require a private endpoint instead.

Without a long charge a common pass has at least $d-1$ units left. Its episode can receive distributions at ages $3,\ldots,M-1$, for a total at most

$$
\frac{\lceil(M-3)/2\rceil}{m-3}\le d-1.
$$

The inequality follows from $M=m+d-1$, $m\ge5$ and $d\ge2$.

A birth at age $b$ that ends a marked episode pays at most one for itself, one for the preceding zero-cost joint if $b\ge2$, and one for its own earlier admission if $b\ge3$. The last restriction holds also for a loss at position 1. For $b\ge3$ there are at most $b-3$ distribution times at ages $3,\ldots,b-1$. A distribution at age $b$ itself is possible only if the birth follows a loss with no tick in between. Then it owes nothing to a preceding zero-cost joint. This covers all charges. Clear and absent victims never end marked episodes.

For a finite word an unpaid last zero-cost joint can use one extra unit. Each unresolved marked episode uses at most $d$ additional units by the common-pass count, and there are at most $m$ of them. There is no startup issue for $S<m$, when $B=S$. Otherwise the first $m$ admissions cost $2M-d$ each and can pay only for themselves. The initial potential is $M(M+1)/2$ and the final potential is at least $(d-1)d/2$. The reserve after this difference and the first $m$ payments is

$$
m(2M-d-1)-\frac{M(M+1)-(d-1)d}{2}=\frac{m(3m-5)}2.
$$

Use the remaining final potential to sharpen the endpoint allowance. For each shared slot of final age $v$, the excess over the minimal final potential includes at least $\max(0,v-m+1)$ units. Indeed, each shared slot with $r\le d-1$ displaces one of the first $d-1$ private positions to a position at least $d$, a difference of at least $d-r$. These displacements add. This pays for all distributions to that mark at ages $m$ and older. At younger ages each mark receives at most one distributed unit in total, plus at most one direct charge. Thus the remaining bill is at most $2m+1<m(3m-5)/2$. This proves the inequality with strict slack on every nonempty finite word.

## 4. What equality would force for $M=m+1$

Assume $m\ge6$. By the [finite cycle formula](../finite/clock_finite.md), equality in the supremum would require a repeatable cycle, up to renaming, because the finite bound is strict. Apply the accounting periodically, without a start or end. Every mark has an endpoint since the large hand keeps moving. Every available unit must be spent, and every tick has exactly two private pages.

There are no distributions. At a common pass without a long charge the distribution bound is strictly below one for $m\ge6$ and $d=2$. At a birth the time counts in Section 3 allow a whole unit per distribution time but each share is strictly smaller. In either case a distribution would leave slack.

Every birth now costs at most three. Each loss must have $R\le2$ and hence makes a mark at age at least $M-2$. A private endpoint would cost more than three. A common pass could receive only one unit, since this mark came from a loss. Both are impossible. Thus all admissions are joint and all births marked. Every common pass must be charged twice, by a short case and a long case on the same joint arrival. In particular it occurs in the interval of the very next admission, a zero-cost joint followed by a long interval. Each interval has at most one common pass.

A private page born at $i$ is evicted precisely at tick $t_i+2M-b_i$. In particular,

$$2M-3\le T_i+T_{i+1}\le 2M.$$

For the lower bound both births at $i,i+1$ would still be private at an earlier third admission, giving at least three private pages at the next tick. Each joint scan passes at most two private marks and one common mark. Its installation is therefore at most four ticks after $t_i$.

Consider any full sweep at $i+1$ with $T_i\le M$. The arrival $x_i$ must be hit while common. It survives the sweep and must cause a common pass, since even the earliest possible later birth at $i+2$ would have age at least $2M-7>3$ in the absence of a pass. The two charges on that pass force both $i$ and $i+1$ to be zero-cost full sweeps with $T_{i+1}>M$.

This is impossible. All $m-1$ other small residents must be touched between these sweeps. Each needs a gain. Indeed a common hit would force a common pass or a private birth. There is no common pass in the short interval. At the next sweep only the most recent gain can be evicted, and the following long interval would inspect any surviving mark. Its only possible common pass is already assigned to $x_i$. Hence $T_i\ge m$ including the joint itself, and $T_{i+1}\le M+1$. At $i+2$ the victim must again require a full sweep because its age is at most three and the previous interval was long. But $x_{i+1}$ cannot have had a gain by then. Its large installation, eviction and subsequent gain require at least $M+2$ ticks from $t_{i+1}$. A common hit instead would require another common pass, by the same age bound $2M-7$ and survival at the sweep. Such a pass could only be charged twice if $T_{i+1}\le M$.

Consequently no short interval ends with a full sweep, and there are no common passes. Every short interval has length at most three, since otherwise the next marked victim would have been hit since the last admission. The two-interval bounds force strict alternation of long and short intervals. Every long interval ends with a full sweep.

## 5. The forced order fails

Pair each admission $i$ starting a short interval with $i+1$. The second victim's last large visit was at or before $t_i$, since a later visit would require a new hit and full sweep. The two birth slots are distinct, so $b_i+b_{i+1}\ge T_i+1$. The total cost is exactly one per admission. Hence every short interval has length one and the two victims occupied the last two large positions at $t_i$.

Immediately before this pair the large hand points at a clear private page. Indeed the single tick must replace a private page to make space for the next birth. The other $m$ slots are shared. Only the last two can be marked, as any other mark would require a common pass before the next pair. In the small ring the first sweep clears all bits. The second admission evicts the second small page. Passing a surviving page would require a hit in the single-tick interval, marking it in the large ring and forcing a common pass during the following long interval.

The resulting update is the [round of Sections 5 and 6](../amplification/clock_amplification.pdf) with two victims and no marked survivors. Here is a direct description. Index the $m$ shared large positions from 1 after the private prefix. Write $X$ for the first $m-2$ of them. After the first joint the second joint starts at $X$. The hand replaces all of $X$, clears the two private marks, replaces the first joint arrival, replaces all of $X$ again and replaces the first private page. Each common eviction must be requested next among large misses, since only one small page is absent and an earlier joint would create a third private page. At the next pair the two new arrivals occupy large positions 2 and 3 and small positions $m-1,m$. An old position $j<m-2$ of $X$ moves to $j+3$ and the last goes to 1. Small positions of survivors decrease by two.

One of the progressions starting at 2 and 3 with step three reaches $m-1$ or $m$ directly, without wrapping. If the starting position is $p$ and the target is $q$, after $(q-p)/3$ updates the small position is $m+p-3-2(q-p)/3$. For $p=3$ this is at least $m/3+2$, and for $p=2$ at least $(m+1)/3$. Both exceed two for $m\ge6$. The page is now a mandatory large suffix victim but is outside the first two small positions. This contradiction proves strictness.

At $m=5$ the common suffix in small coordinates $(3,4,5,1,2)$ repeats under this very update. The [cold witness](../amplification/amplify.py) reaches it and incurs nine large misses per two small misses. Thus $A(5,6)=9/2$ follows without a state graph.

## Reproduction

Run `python3 adjacent/check.py` from the repository root. The program checks the potential identity and the charges on finite traces, including the known 5-to-6 and 6-to-7 cycles. It also checks the forced progression separately. These tests support the hand argument. They do not enumerate all traces or prove a general exact formula.
