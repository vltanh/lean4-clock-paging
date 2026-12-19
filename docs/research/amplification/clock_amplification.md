# How much can a larger CLOCK cache lose?

Consider one-bit CLOCK with the reference bit **clear on insertion**. For two empty caches running exactly this rule, we determine the leading term of the worst miss amplification whenever the increase in capacity is sublinear. We also give an exact finite formula when the smaller cache has two slots.

## Model and notation

Requests name unit pages. A hit sets the bit. Each miss inserts the page. Empty slots fill in order. Once full, the hand clears and passes each marked slot until it finds a clear slot, replaces its page and advances once. Every slot is eligible. There is no bypass, prefetch, resizing during a trace or concurrent access. Lists start at the hand. Let $G_k(w)$ count misses on the finite word $w$. For $1\leq m<M$, write

$$d=M-m+1,\qquad A(m,M)=\sup_{w\ne\emptyset}G_M(w)/G_m(w).$$

## Theorem 1   Sharp leading term

Put $L=d+1$ and $r=L\lfloor m/L\rfloor$. Whenever $m\geq 3L$,

$$\frac{2r-3}{d}\ \leq\ A(m,M)\ \leq\ 1+\frac{2(m-1)}{d}.$$

The gap is at most $3+1/d$. In particular, if $M=m+h$ with $1\leq h=o(m)$, then $A(m,m+h)\sim 2m/(h+1)$. Adding just one slot gives a worst factor asymptotic to $m$. The construction needs only $M+1$ different pages. Its finite preparation cost is included before taking the limit.

**Example.** With 99 and 100 slots the worst ratio lies between 97.5 and 99. Our earlier construction for this pair gave only 49.5. The proof below changes which pages the small hand passes, allowing the large cache to evict most of the common pages twice per round.

## Theorem 2   Two slots against any larger cache

For every $M\geq3$ and every integer $j\geq0$,

$$\max_{G_2(w)=j} G_M(w)=j+\left\lfloor\frac{\max(0,j-2)}{M-1}\right\rfloor.$$

Consequently $A(2,M)=M/(M-1)$. Both theorems have hand proofs. Section 4 also gives a computer-assisted proof of $A(5,6)=9/2$.

**Scope.** This note compares two online caches. The exact answer for every size pair remains open in this analysis. All ratios concern worst-case misses. No typical workload or kernel speedup follows.
---
# 1   The upper bound by counting inspections

We give the upper bound in a slightly stronger form. Allow the small cache to choose any victim on a miss, even with future knowledge. It must insert on a miss and preserve membership on a hit. Write $j$ for its miss count and $q=\lfloor\max(0,j-m)/d\rfloor$. Then

$$G_M\leq j+2q(m-1).$$

This is the clear-bit case of our earlier generalized CLOCK bound. The proof is included so that the comparison here is self-contained.

## Count large-cache inspections

Update the smaller cache first on each request. Number the large hand's inspections, including the victim, beginning at one after the $M$ free fills. At any inspection the pending page belongs to the smaller cache and is absent from the larger one. At least $d$ large residents are therefore outside the small cache.

At inspection 1 the small cache has paid at least $M+1=m+d$ misses. Compare the states just before inspections $t$ and $t+2M$, whenever both exist. Every later resident has been requested during this interval or is the request already pending at $t$. An untouched old page cannot survive two visits to its slot. A newly installed page must come from a request.

Each of the $d$ or more later residents outside the smaller cache was thus in it at some time from the first boundary onward. Each required its own small eviction. This costs at least $d$ additional small misses. Sampling inspections $1,1+2M,1+4M,\ldots$ shows that there are at most $2qM$ inspections in total.

## Count starts of eviction searches

Divide the inspections into consecutive blocks of $M$, truncating the last. Charge each large replacement to the block containing the **start** of its search. Requests starting searches within a block are distinct. Once inserted, a slot cannot be evicted until at least $M$ subsequent inspections have occurred, and requesting the missing page again must come still later.

For a block of inspections $(t,t+M]$, the request being processed at inspection $t$ cannot start another search in this block either. At $t=0$ use the page just loaded by the last empty fill. At most $m-1$ other pages were in the small cache at this boundary. Every further distinct start requires a small miss after the boundary. Count small misses through the request in progress at the right boundary. These intervals do not overlap.

The initial fills cost the small cache at least $M$ misses. Summing proves the display, including the case with no full-cache search. Dividing by $j$ gives the claimed upper bound. If fewer than $M$ names occur, every large miss is compulsory.
---
# 2   The two-slot invariant

For Theorem 2 let $m=2$. Once two different pages have appeared, write the small ring as $A,B$ in hand order, with bits $a,b$. A **private** slot belongs only to the larger cache. Represent unfilled large slots by distinct clear private placeholders that will never be requested. Initially these precede $A,B$.

## Three assertions preserved by every request

**I.** Page $B$ is in the large ring. If clear there, it is either last with $b=0$, or the ring ends in $B,A$ with $a=1$ and every preceding slot clear and private.

**II.** When $A$ is absent from the large ring, every private slot is clear. If also $(a,b)=(1,0)$, then $B$ is clear in the large ring.

**III.** If $(a,b)=(1,0)$ and $A$ is present and clear in the large ring, every slot after it is clear.

Immediately after the second distinct page enters, the large ring ends in $A,B$, with the bit of $A$ equal to its small bit. All assertions hold.

## Induction on the request

**Small hit.** A hit in both rings marks the requested page in each and preserves the assertions. A small hit that misses in the large ring must request the absent $A$. By II all private slots are clear. If $B$ is clear it is last by I. If it is marked and first, the hand passes it and evicts the next private page. Otherwise the hand evicts a private head. In all cases $A$ enters last and becomes marked in the small cache. Any clear $B$ is now penultimate with only clear private slots before it. All private slots remain clear.

**Small miss.** Denote the survivor by $S$. The new small queue is $S,x$ with new tail bit zero. The survivor is old $A$ exactly in case $(a,b)=(1,0)$. Otherwise it is old $B$. Its surviving bit is one exactly in the old case $(0,1)$. The new $x$ is marked in the large ring on a hit there and clear at the end on a miss. This proves I.

For III the only relevant old case is $(0,1)$. Old $B$ was marked in the large ring by I. If it now survives clear, the scan passed it and all slots after it in the new order are clear, including the insertion.

For II, an already absent survivor is old $A$ in case $(1,0)$. By II all old large slots are clear and the new small head bit is zero. If a present survivor is evicted marked, the large hand must clear a whole turn, proving II. If evicted clear, its old suffix is clear by III for old $A$. For old $B$ the exceptional penultimate case in I cannot be reached by the hand, since at least one clear private slot precedes it. Thus $B$ was last. In either case the passed prefix and inserted tail are clear too. This completes the induction.
---
# 3   Spacing and exact attainment

Call a miss only in the larger cache a **gain**, and one only in the smaller cache a **loss**. After each gain both small pages are in the larger cache. All $M-2$ private slots are clear, $A$ is last, and $B$ is marked or penultimate and clear. This is the small-hit case on the preceding page.

Until the next loss, no private page can be hit while private. In particular, on a loss-free interval after a gain, the next $M-2$ joint misses, if they occur, consume the original private slots. They precede $A$, and any intervening $B$ is marked. The hand cannot return to a skipped $B$ before exhausting them. One more joint miss is necessary to remove a small resident and allow another gain.

Thus each gain after the first costs either an intervening loss or at least $d=M-1$ new small misses. Charge a gain to one such loss whenever possible. The intervals between consecutive gains are disjoint. The first gain needs at least $M+1=2+d$ distinct page names, since some page has already been evicted from the large cache. Hence gains minus losses are at most $\lfloor\max(0,j-2)/d\rfloor$.

## A word for every budget

Start with two distinct pages. In a round make $d$ joint misses, each time using an absent large page from a universe of $M+1$ names. Before each of the first $d-1$ misses touch both small pages. Before the last touch neither. In the first round the first $d-1$ misses fill the empty slots. Later they evict the clear private prefix.

The small ring evicts its head on every such miss. On the last miss the large ring has every bit marked except the preceding insertion at its tail. It clears the others and evicts this tail. Request the evicted page. This is a gain and removes the first old common page. The large queue now has a clear private prefix of length $M-2$, then the two common pages in reverse small order, both clear. This is the start needed for the next round.

Each round therefore costs $d$ and $d+1$ misses. After the full rounds use fresh joint misses for the remainder, always choosing a page outside the large cache. For budgets at most $M$, simply request $j$ distinct pages. This proves Theorem 2.

## 4   The exact five-to-six factor

The prefix 0 0 1 1 2 2 3 4 4 5 0 5 3 0 6 4 1 1 2 2 3 3 0 4 0 produces small order $A,B,C,D,E$ all marked and large order $P,C,D,E,A,B$ with just $A,B$ marked. Request the unique absent large page among seven names nine times, updating it each time. Touch the first two small pages. If $Z$ is the original absent page, the nine requests are $Z,P,C,D,E,Z,P,C,D$ followed by the two hits $C,D$. The resulting queues are $C,D,E,Z,P$ and $B,E,Z,P,C,D$, with exactly the required bits after renaming. The costs are two and nine misses. Section 9 proves the matching upper bound by finite search.
---
# 5   A round with almost two full passes

We prove the lower bound in Theorem 1. First use $r=nL$ small slots, $n\geq3$, and $r+d-1$ large slots. Section 8 adds the remaining slots. Put $s=r-d$. Index positions starting at 1. At a round boundary the large ring has three consecutive lists

$$P,\quad X=(X_1,\ldots,X_s),\quad D=(D_1,\ldots,D_d).$$

The $d-1$ pages of $P$ are private and clear. The remaining $r$ pages are exactly the small contents. Mark $D$ and a chosen subset $H$ of positions in $X$ by hits. All other positions in $X$ must be clear. All small pages must now be marked.

## Choose the small victims

Use a universe of one more name than the large capacity. Make $d$ successive requests $V_1,\ldots,V_d$ to the currently absent large page. These are joint misses since the first $d-1$ large victims are private. The first small miss clears all bits and replaces the head. Immediately afterward one can hit selected surviving pages so the following $d-1$ small misses skip them. We will choose the victims to be the set $D$, in small order. Every such skipped survivor belongs to $H$, so these hits preserve the intended large bits.

## Follow the missing page

After the first $d-1$ misses, large order is $X,D,V_1,\ldots,V_{d-1}$. The pending page $V_d$ is already in the small cache. Whenever a large eviction removes a small resident, request it next. This is a small hit and a large miss. Stop on the first victim in $D$.

During the first pass through $X$, each clear position is replaced by the pending page. Positions in $H$ are passed and cleared. The hand then clears $D$. It replaces $V_1,\ldots,V_{d-1}$ in succession, next replaces every slot in $X$ and finally replaces $D_1$. All replacements up to this last one evict small residents. There are no intervening hits in the large ring. In particular, the process cannot stop early.

The first $d-1$ replacements of $P$, the $s-|H|$ first-pass replacements of $X$, the $d-1$ replacements of the new pages, the $s$ second-pass replacements of $X$ and the last victim give

$$\Delta G_r=d,\qquad \Delta G_{r+d-1}=2r-1-|H|.$$

**Why the second pass matters.** A shared slot replaced on the first pass now contains a clear page. When the hand reaches it again, the resulting eviction incurs another large miss on the next small hit. The construction keeps this process going by placing the discarded group $D$ together at the far end.

The private prefix is now $D_2,\ldots,D_d$. All large bits are clear. Each survivor was requested in the chase. For nonempty clear set in $X$, every new page was requested again too. If all $X$ were marked, only $V_d$ was never requested again. This exception will matter in the preparation.
---
# 6   A configuration that repeats

Index the large common suffix by $1,\ldots,r$ after deleting its private prefix. Record at each index the corresponding position in the small ring. We want a permutation $F$ unchanged by a round. Use the first $L$ small positions as a group, replacing all except position 2. The small update on surviving old positions is

$$S(2)=r-L+2,\qquad S(p)=p-L\quad(p>L).$$

The new pages occupy positions $r-L+1,r-L+3,\ldots,r$ in order. These are exactly the positions of the last group with its second entry omitted.

## Large update rule

Let $y_1<\cdots<y_k$ be the clear positions of $X$ when the round begins. For $k>0$, the new common suffix places $V_1,\ldots,V_{d-1}$ at $2,\ldots,d$ and $V_d$ at $d+y_1$. Old marked position $i$ goes to $d+i$. Old clear position $y_j$ goes to $d+y_{j+1}$ for $j<k$, and $y_k$ goes to 1.

Indeed, the first pass copies each pending page into the next clear slot. The last pending page goes to the slot of $V_1$. The second pass then moves each value one more position, finishing at the slot of $D_1$. Reading after the new private prefix gives the rule. For $k=0$ the new common order is $V_d,V_1,\ldots,V_{d-1},X_1,\ldots,X_s$.

## The stationary permutation

Number rows $i=0,\ldots,n-1$, each of length $L$. Write $u_i=(n-1-i)L$ and $z_i=((1-i)\,\mathrm{mod}\,n)L+2$. Form row $i$ as follows, **swapping its first two entries only in row 1**.

$$z_i,\quad u_i+1,\quad u_i+3,\quad u_i+4,\quad\ldots,\quad u_i+L.$$

Here the list after the first two elements contains one entry per column $3\leq c\leq L$, namely $u_i+c$. The $z_i$ account for every missing column-2 value exactly once. Its last $d$ entries are precisely $1,3,\ldots,L$. Take $H=\{2,L+2\}$. Large position $L+2$ contains small position 2, so the one skip is feasible. The new pages occupy large positions $2,\ldots,L$, as row 0 requires.

For survivors the large update advances an index by $L$, with $s$ wrapping to 1, and exchanges the destinations of 1 and 2 and of $L+1$ and $L+2$. Those exchanges enter and then leave the swapped row. The small update takes each row value to its counterpart in the next row, including the wrap $z_{n-1}\mapsto z_0$. Thus $F$ is restored. Each repetition costs $d$ and $2r-3$ misses.
---
# 7   Entering the repeating configuration

The starting permutation cannot simply be assumed. We reach it with one all-marked round and two more rounds. In the notation below $F_j$ denotes an entry of $F$ and a subscript range includes both endpoints. An empty range contributes nothing.

## Two intermediate permutations

Form $K$ by moving $F_L=r$ to the front of the first row of $F$ and shifting its preceding entries right. Form $G$ from $F$ by changing only positions $L$ through $2L$. The replacement list there is

$$F_{2L},\quad F_L,\quad F_{L+2},\quad F_{L+1},\quad F_{L+3},\ldots,F_{2L-1}.$$

All three permutations have the same last $d$ positions and entry 2 at position $L+2$. Thus the small rule from Section 6 applies to each.

**From K to G.** Mark $H=\{1,L+2\}$. The only small bit that may start clear is that of the last small page, now at large index 1. These hits repair it. Relative to the stationary round, old index 1 now goes to $L$, $V_d$ goes to $L+1$, and old indices $2,\ldots,L$ go to $L+2,\ldots,2L$. Other old destinations are unchanged. Applying $S$ to the old entries of $K$ gives the displayed list, with every other entry as in $F$.

**From G to F.** Mark $H=\{2\}\cup\{L+1,\ldots,2L\}$. Compared with the stationary update, only old indices $L,\ldots,2L$ need checking. Index $L$ goes to $3L$, and $L+1,\ldots,2L$ go in order to $2L,\ldots,3L-1$. The replacement list for $G$ therefore delivers the very same old values to these destinations as the stationary update on $F$. The small update is identical. This proves the transition even for $n=3$.

## Produce K with all common bits marked

Take $I=(K_2,\ldots,K_d,K_1)$. Its entries are increasing, starting at $L+2$ and ending at $r$. Let $t=r-I_1+1$ and choose the small victim positions $J_i=I_i+t-r$. They start at 1 and end at $t$. After the first miss mark precisely the intervening positions not in $J$ so they are skipped. The new small queue starts at old position $t+1$, and the new pages land at $I$.

Place the victims at the end of the large ring. Order the other old pages $X$ by the small output positions $K_{d+1},\ldots,K_r$ they will occupy. With all $X$ marked the rule in Section 6 gives exactly $K$. Only $V_d$ needs its small bit restored in the following round.

## Example with nine and ten slots

For $L=3,n=3$, the three successive common suffixes, each expressed using current small positions, are

$$K=(9,5,7,4,2,6,8,1,3),\qquad G=(5,7,6,9,2,4,8,1,3),$$

$$F=(5,7,9,4,2,6,8,1,3).$$

Here $I=(5,9)$ and $J=(1,5)$. Each stationary round has 15 large misses and two small misses.
---
# 8   Preparing both rings from empty

## Preparing two prescribed orders

We need any small order on a subset of the large pages, with a clear private prefix and all common pages marked. Require the last large page $y$ to be common. This holds in Section 7. The following preparation uses only one spare name outside the final large set.

First observe that with fixed large membership we can arrange the small queue in any order of any chosen subset, using only large hits. Mark all small residents, then request a spare from the large ring to leave all small bits clear. To change small membership, mark just the prefix preceding an unwanted page, then request a missing target. Again all bits are clear.

For order, consider a circle consisting of a spare followed by the clear small queue. Requesting the spare rotates this list by one. Marking the head before requesting the spare instead swaps those two neighbors up to rotation. This works for at least two small slots. Rotations and adjacent swaps generate all permutations, including the prescribed location of the spare.

Write the required small order as $U,y,Q$. Fill the large ring with an outside name $a$ and then its final order except $y$. Touch every page so the large bits are set. If $Q$ is empty arrange the small order $a,U$. Otherwise write $Q=(q_1,\ldots,q_v)$ and arrange the small order

$$a,\ q_2,\ldots,q_v,\ z,\ U,$$

where $z$ will be private. Mark all small pages and request $y$. Both caches evict $a$ after a full turn. Request $Q$ in order. Each request is a large hit and, when $Q$ is nonempty, removes the next needed small page or finally $z$. Touch every final common page. The two orders and bits now have the required form.

## Add the extra slots

When $p=m-r>0$, add $p$ common pages. Place them after small position $t+1$ of Section 7 and immediately before $X$ in the large ring. Use the same preparation on the enlarged orders. Subsequently touch all extra pages before every ordinary request.

In the first small round the extra slots lie beyond the selected victims. At its end they follow active position 1, inside the first group. Every later round moves the small hand by one group of $L$ active slots. The extra slots always lie inside a group, never at the hand when a round starts. The first small miss clears the whole ring and evicts the active head. Later misses of the round skip the refreshed extra slots.

Every large search finds a clear active slot in at most one turn. Even if all $X$ are marked, $V_1$ is clear when the last joint search starts. Extra pages are therefore never evicted. Removing them recovers the unpadded evolution. Taking arbitrarily many repetitions after the finite preparation proves Theorem 1.
---
# 9   Finite verification and evidence

## The upper certificate for five and six slots

The program five.cpp enumerates both queues from empty, each starting at its hand. Each small slot is empty, clear or marked. Each large slot is empty or records its bit and a pointer to one of the five small slots or a private label. The private label means a distinct private page at that position. These records determine both rings up to bijective renaming.

Try one request for each small page, each large private page, and one page in neither cache. A name absent from both is indistinguishable from a fresh name. The search thus covers arbitrary alphabets. Empty slots precede residents and fill in order. Each transition assigns weight twice the large miss indicator minus nine times the small miss indicator.

For every state $v$ the program computes an integer $h(v)$ by relaxation. It then separately checks $h(\mathrm{empty})=0$, $h(v)\leq0$ and, for every edge from $u$ to $v$ of weight $w$,

$$h(v)\ \geq\ h(u)+w.$$

Summing along any path gives $2G_6-9G_5\leq0$. The run covered **1,253,548 states and 9,494,770 transitions**, including self-loops. The prefix and loop of Section 4 have totals $11+2N$ and $8+9N$ after $N$ rounds. Their limit proves equality as a supremum.

## Additional checks

A separate enumerator tested the assertions of Section 2 on all states satisfying them through $M=9$, including unreachable states. A circular linked-list replay in C checked 10,323 finite-budget witnesses and 208 parameter choices for Theorem 1. The latter include every residue modulo $d+1$ for $2\leq d\leq9$ and $3\leq n\leq6$.

For 33 and 34 slots the repeating part costs 2 and 63 misses. With the generated prefix and 2,000 rounds, the actual cold counts are 16,556 and 126,193. The limiting construction gives 31.5, while the upper bound is 33. The startup cost explains the difference between the finite observation and the limit.

## Relation to earlier work

Examples of CLOCK anomalies are known [1]. The literature on unbounded FIFO amplification [2] concerns a different eviction rule. Linux dm-bufio [3] motivates the bit convention. Its full behavior includes eligibility and concurrent state outside this model. I have not established publication priority for these results. The remaining fixed-size question is to determine $A(m,M)$ for general pairs.

1. [Cornell CS 4410 (2021). Finding an anomaly in the CLOCK algorithm with Harmony.](https://www.cs.cornell.edu/courses/cs4410/2021sp/schedule/slides/13.White.pdf)
2. [P. Fornai and A. Iványi (2010). FIFO anomaly is unbounded.](https://arxiv.org/abs/1003.1336)
3. [Linux v6.18, drivers/md/dm-bufio.c. See lru_insert, lru_reference and lru_evict.](https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-bufio.c#L109)
