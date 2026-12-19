# Fast bounds on CLOCK miss amplification

**An exact closed form is optional.** An efficient exact algorithm would also settle the computational question. For arbitrary capacities we give a certified approximation. For fixed capacities with a known recurrence we can answer exact miss-budget queries with one division and a table lookup.

## A uniform guarantee for arbitrary capacities

Both caches start empty and process the same requests for unit pages. A hit sets a bit. On a miss fill a vacancy, or clear and pass marked slots until a clear slot can be replaced. Insert with bit zero and advance. Every slot is eligible. Write $G_k(w)$ for the number of misses in the ring with $k$ slots. For $1\leq m<M$, put

$$d=M-m+1,\qquad A(m,M)=\sup_{w\ne\emptyset}G_M(w)/G_m(w).$$

**Theorem.** Section 1 gives rational numbers $L,U$ computed with a constant number of arithmetic operations, including integer division, such that

$$L\leq A(m,M)\leq U,\qquad U\leq 2L,\qquad U-L\leq 3+1/d.$$

The arithmetic midpoint has absolute error at most $1.5+1/(2d)\leq 1.75$ in the amplification factor. For relative error the harmonic midpoint is preferable. The endpoint errors are equal in magnitude, and they bound the error at every interior value.

$$\widehat A=\frac{2LU}{L+U},\qquad \frac{|\widehat A-A|}{A}\leq\frac{U-L}{U+L}\leq\frac{1}{3}.$$

## What this means in practice

For 1,024 versus 1,025 slots the interval is $[1021.5,1024]$. The midpoint has error at most $1.25$. The harmonic estimate has relative error at most $5/4091$, about $0.1223\%$. At 128 versus 256 slots the interval is $[256/129,383/129]$, so the relative guarantee is weaker, about $19.9\%$.

For a limit on worst-case amplification, compare the limit with the two endpoints. An upper endpoint at or below the limit certifies compliance. A lower endpoint strictly above the limit certifies a violation on some finite word. A limit inside the interval may require more work.

These results concern an adversarial miss ratio for idealized one-bit CLOCK. They do not estimate the performance of a Linux workload. The proof is a research draft. Publication priority has not been established.

---

# 1   Computing the interval

Use $U=1+2(m-1)/d$. For $m=1,2$ we can return the exact value $M/d$ directly. The following general bounds work without any table of computed cases.

**When the extra capacity is small.** If $m\geq3(d+1)$, put $a=(d+1)\lfloor m/(d+1)\rfloor$ and use $L=(2a-3)/d$.

**Intermediate case with one protected slot.** If $2d+2\leq m<3d$ and $3d-m$ is odd, use the formula below, with the single exception $m=8,d=3$ where we use $L=4$.

$$L=\frac{M-1}{d+c},\qquad c=0\ \mathrm{for\ even\ }d,\qquad c=\frac{2}{m-2}\ \mathrm{for\ odd\ }d.$$

**Every other case.** Use $L=M/d$. This includes all $m\leq d$, all $d<m<2d$ and the three capacities $3d,3d+1,3d+2$.

## Proof of the error guarantees

The accompanying earlier note clock_amplification.pdf proves the upper bound in Section 1 and the first lower bound in Sections 5–8. The first interval has width $1+(2(m-a)+1)/d\leq3+1/d$, and $L\geq6+3/d$ exceeds its width. For the last case $U=2L-1$ and $U-L=(m-1)/d\leq3+1/d$. The bound for $m\leq d$ comes from Section 6 of clock_bounds.pdf. Sections 2–5 below prove the other lower bounds.

For the intermediate formula, write $\delta=(M-1)c/(d+c)$. Then

$$d(U-L)=m+\delta,\qquad d(2L-U)=d-2-2\delta.$$

Here $\delta\leq1$. For odd $d$ this is $2(m+d-2)\leq d(m-2)+2$, which follows from $m\geq2d+2$ and $d\geq3$. Thus the width is at most 3 and $2L\geq U$ for $d\geq4$. With $d=2$ the intermediate range is empty. For $d=3$ its only pair has $m=8$ and the special interval is $[4,17/3]$.

The integer operands have $O(\log M)$ bits. A constant operation count means bounded work on machine words of adequate size. With arbitrary precision, the bit cost is polynomial in the input length.

---

# 2   A round with prescribed victim positions

Let $a>d$ be the active small capacity and $a+d-1$ the active large capacity. We will use $a=m$ or $m-1$. Work with positions numbered from 1 at each hand. The large ring starts with $d-1$ clear private pages followed by all $a$ small pages in a specified order $F$. Here $F$ lists their current small positions. Mark all common pages in both rings.

Any such pair of orders can be prepared from empty using one spare name. Section 8 of clock_amplification.pdf proves this by rotating the small queue and swapping neighbors while keeping the large membership fixed. Preparation is finite and its contribution vanishes in the limiting ratio.

## One round

Let $J=(j_1,\ldots,j_d)$ be the last $d$ entries of $F$ sorted increasingly, with $j_1=1$ and $j_d=t$. Request the unique page absent from the large ring in a universe of $a+d$ names. Recompute that page after every request. The first small replacement clears the ring and evicts its head. Now touch each old page in positions $1,\ldots,t$ outside $J$. Make the next $d-1$ requests to the successive absent pages.

These $d$ joint misses evict exactly $J$ in small order. Denote their arrivals by $V_1,\ldots,V_d$. The first $d-1$ large victims are private. At the last joint miss the large ring passes all $a$ old marked pages and evicts $V_1$. Keep requesting each missing page until the first old page in $J$ is evicted. This costs $a-1$ more large misses, all small hits. The new private prefix is clear. The common suffix now begins with

$$V_d,V_1,V_2,\ldots,V_{d-1}$$

followed by the old common suffix without its last $d$ entries. All common bits can be restored by hits. The round costs $d$ small and $a+d-1$ large misses.

## A test for repetition

Write $a=qd+r$ with $0\leq r<d$. In the common suffix, concatenate earlier batches in the displayed order, newest first, and retain the first $a$ entries. A page from arrival index $i$ survives for exactly $q$ rounds, plus one if $r>0$ and either $i=d$ or $i<r$.

In small order, a page inserted at $j_i$ is at $j_i-ht$ modulo $a$ after $h$ rounds, including its insertion round. Use residues $1,\ldots,a$. It must first return to $J$ at precisely the lifetime just specified. This test determines the required permutation.

---

# 3   Explicit choices for the small hand

To see why the test suffices, assign the successive small positions to the entries of the earlier batches from Section 2. The paths of the rotation from one visit to $J$ through the next partition the cycles meeting $J$, counting the end and omitting the start. The prescribed lengths sum to $a$, so every position occurs once. This gives a permutation $F$ whose final $d$ positions are exactly the victims. One round shifts every surviving page by $-t$ and inserts the new batch in its prescribed positions, restoring $F$.

## The schedules

**Remainder zero or one.** Take $J=(1,\ldots,d)$. Subtracting $d$ gives return time $q$ for all positions when $r=0$. For $r=1$ only the final position takes $q+1$ steps.

**One full batch.** For $2\leq r<d$ use the odd positions $1,3,\ldots,2r-1$, followed by $2r,2r+1,\ldots,a-1$. The rotation adds 1. The first $r-1$ gaps and the wraparound gap are 2, and all others are 1.

**Two full batches.** For positive $r$ with $d-r$ even, use both lists in increasing order.

$$1+3i\quad(0\leq i<r),\qquad 3r+1+4i,\ 3r+2+4i\quad(0\leq i<(d-r)/2).$$

Here $t=a-2$, so the rotation adds 2. From each of the first $r-1$ entries the first return is six positions later. From the last singleton it is four positions later at $3r+2$. Each paired entry returns four positions later except the final entry. In the last pair the first entry wraps to 1. The last entry visits $a$, then 2, then 4. These are exactly the prescribed times.

**Three full batches.** For $r=2$ take $J=(1,d+3,d+4,\ldots,2d+1)$. Here $d\geq3$. The rotation adds $d+1$ modulo $3d+2$. The first entry visits $d+2,2d+3,2,d+3$. The last visits $a,d+1,2d+2,1$. Each intermediate entry $x$ visits $x+d+1,x-d,x+1$, first returning on step three.

For every other intermediate pair in Section 1, take $a=m-1$. Then the two-batch remainder $r=a-2d$ is positive and $d-r$ is even. Use the paired schedule even for $r=1$ so that the rotation adds 2. The next section handles the extra slot.

---

# 4   Keeping one additional page resident

The two-batch schedule for $a=m-1$ ends its small scan at $t=a-2$. Add a protected common page to both rings. Place it immediately after the first active small slot, and between the large private prefix and the common suffix. Use the same preparation of both orders. Touch the protected page before every ordinary request, including every large miss.

Every ordinary large search reaches a clear active slot within one turn. On the last joint search even a fully marked common suffix is followed by clear $V_1$. The large hand therefore always passes the protected page on reaching it. Erasing this page leaves the active large order intact.

## When the small hand starts on the extra slot

If the first small search starts at an active slot, it clears a full turn and evicts the intended first active page. All remaining searches skip the protected page if they encounter it.

If the round starts at the protected slot, the first joint request instead evicts the protected page from the small ring. **Immediately request the protected page again.** This is a large hit. Since the initial full turn cleared every small bit, it evicts the first active page and reinstalls the protected page. The active order is exactly what it would have been after the first ordinary miss. The protected slot is now just after the slot of this new arrival. Continue the usual skips and requests. This repair costs one additional small miss.

## Frequency of repairs

Imagine tracking just the $a$ physical active slots. During a repair the first active slot shifts into the preceding protected location, and the protected location shifts one place forward. Their order among the active slots stays the same. After either the initial placement or a repair, the protected slot is immediately after the first active slot of that round. The next round starts $t$ active positions farther along the circle.

The next repair is required at the first positive $n$ such that $nt$ is 1 modulo $a$. Since $t=a-2$, this is impossible when $a$ is even. When $a$ is odd the first solution is $(a-1)/2$. The parity of $a$ equals that of $d$ in this schedule.

Thus the mean extra small cost is zero for even $d$, and $2/(m-2)$ for odd $d$. The large cost stays $a+d-1=M-1$ per round. This proves the intermediate formula using actual request words from empty.

---

# 5   Eight versus ten slots

For $m=8$ and $d=3$ we give a short explicit construction. Write the common suffix as a permutation of the eight small positions as in Section 2. Begin with a clear private prefix of length two and all common pages marked. At each step the set $Y$ selects which of the first five large common positions remain clear. All other common positions must be marked in the large ring, and all small bits must be set.

## Four transitions

Take the rows in order and repeat the final row. The large common order and the set of clear positions are given before the three joint misses. The rightmost number is the large miss count for the entire round.

$$ (2,3,6,7,8,1,4,5)\qquad Y=\emptyset\qquad 10 $$

$$ (8,4,7,5,6,1,2,3)\qquad Y=\{2,4\}\qquad 12 $$

$$ (2,6,7,5,8,4,1,3)\qquad Y=\{2\}\qquad 11 $$

$$ (2,5,7,6,8,3,1,4)\qquad Y=\{2,4\}\qquad 12 $$

The small victims are the last three entries sorted into increasing order. As before, touch the skipped survivors after the first miss. They are already marked in the large ring. After each round touch all common positions outside the next $Y$. Every selected clear position already has its small bit set by the chase. In the first transition the one new page with a clear small bit sits at position 1 of the new suffix and is marked before the next round.

## Checking the rows by hand

Write $X$ for the first five old common pages. Start with $V_3$ in hand. In increasing order over $Y$, exchange the page in hand with $X_i$. The new common order is the page left in hand, then $V_1,V_2$, then the updated $X$. To convert old small positions into new ones subtract $t$ modulo 8, including for $V_i$ placed at $j_i$.

Indeed, the first large pass replaces the clear positions in $X$ and clears the others and the three victims. The next replacements take out $V_1,V_2$, all five updated $X$ slots and the first victim. Including the two private evictions, this costs $10+|Y|$ misses. All large bits end clear. The last row therefore repeats with ratio $12/3=4$.

---

# 6   The cost of exact enumeration

Let $N$ count the retained states of clock_finite.pdf, just after a small miss, with page names removed and both orders starting at their hands. Write $(M)_m=M(M-1)\cdots(M-m+1)$. Even with this reduction,

$$2^{m-1}(2^{M-m}-1)(M)_m\leq N<2^{M+2m}(M)_m.$$

**Lower bound.** Fill the large ring in a fixed order. Choose any set of at least $m+1$ large positions to mark. Request only those pages until all small residents lie in that set, then touch every selected page. This is possible by repeatedly requesting a selected page absent from the small ring. Every unselected small page remains clear until evicted. The large hand never moves.

Within the selected set, arrange any desired small order with every small bit clear. To do so, mark all current residents and miss on a spare to clear the ring. To change membership mark the prefix preceding an unwanted page and miss on its replacement. To arrange the order, a spare followed by the clear queue forms a circular list. Requesting the spare rotates it. Marking the head before that request swaps two adjacent entries up to rotation. These operations suffice for $m\geq2$, and the one-slot case needs only replacement.

For any ordered choice of $m$ selected positions, first arrange the spare followed by the desired first $m-1$ pages. Mark any subset of these last $m-1$ residents, then request the desired tail. This evicts the spare and realizes the chosen order and bits just after a small miss. Each ordered choice has $2^{M-m}-1$ ways to mark at least one additional large page. The records differ even after renaming.

**Upper bound.** Encode the partial matching by extending it to an injection into all $M$ slots and indicating which small positions actually match. There are at most $2^m(M)_m$ choices. At most $2^{m-1}$ small bit patterns are possible. Summing $2^\ell$ large patterns over all occupied lengths $\ell\leq M$ gives the result. For fixed $m$ the growth is therefore $\Theta_m(2^M M^m)$.

This limits explicit enumeration only. The case $m=2$ already admits an exact shortcut. For a precomputed pair the recurrence gives exact answers in a constant number of arithmetic operations. Efficient exact computation for arbitrary new capacities remains open in this analysis.

**Checks.** The archive includes the Python calculator, earlier proofs and replay code. We checked 32,935 schedules, simulated 414 pairs from empty, and confirmed that all 18 prior exact values fall in their intervals. The calculations support the proofs above. They are not a formal verification.
