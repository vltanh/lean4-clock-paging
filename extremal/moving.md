# Which pair of CLOCK capacities is worst?

Consider ordinary one-bit CLOCK with the reference bit clear on insertion. A hit sets the bit. A miss clears and passes marked slots from the hand, replaces the first clear slot and advances once. Two initially empty rings see the same sequence of unit-page requests. Write $G_j$ for the miss count of a ring with $j$ frames and $A_N(m,M)$ for the supremum of $G_M/G_m$ over nonempty finite traces using at most $N$ distinct names. Write $A(m,M)$ for the unrestricted supremum.

## 1. The capacity theorem

**Theorem.** For every $N\ge4$, the unique pair maximizing the supremum is

$$(m,M)=(N-2,N-1).$$

More strongly, for every $b\ge3$ and every $1\le u<v\le b$ other than $(b-1,b)$,

$$A(u,v)<A_{b+1}(b-1,b).$$

Thus the last pair wins even if it alone is restricted to the minimum number of names that allows a large eviction. In particular the unrestricted adjacent ratios strictly increase with the smaller capacity.

**Quantitative form.** For $m\ge6$ and $N\ge m+2$,

$$m-\tfrac32\le A_{m+2}(m,m+1)\le A_N(m,m+1)\le A(m,m+1)<m-\tfrac12.$$

There is also an exact rounding formula for every $m\ge2$ and $N\ge m+2$, including unrestricted alphabets. With halves rounded up,

$$\left\lfloor A_N(m,m+1)+\tfrac12\right\rfloor=
\begin{cases}
m & m=2,5,\\
m-1 & \text{otherwise}.
\end{cases}$$

Indeed the [adjacent upper bound](../adjacent/strict.md) is attained as a supremum exactly at $m=2,5$, and the small traces below give the necessary lower bounds. For $m\ge13$ the stronger uniform lower bound is

$$A_{m+2}(m,m+1)\ge m-1-\frac{6}{m-1}.$$

For even $m$ the earlier [separated-victims construction](../adjacent/construction.md) already gives $m-1$. The new ingredient is the following pair of odd constructions for $k\ge3$.

| Small capacity $m$ | Lower bound using $m+2$ names | Rounds per period |
|---:|---:|---:|
| $4k+1$ | $m-1-3/(2k)$ | $2k$ |
| $4k+3$ | $m-1-1/(2k+2)-1/(2k+1)$ | $(k+1)(2k+1)$ |

A round costs exactly two small misses. The construction keeps one distinguished page permanently in the small ring. The large ring repeatedly evicts and reloads that same page. Its movement in the large order is the reason the deficit below $m-1$ tends to zero.

**Deduction of the capacity theorem.** Put $m=b-1$. For $m\ge6$, any smaller adjacent pair with small capacity $u\ge6$ has unrestricted ratio strictly below $u-1/2\le m-3/2$ by the [strict hand bound](../adjacent/README.md). The five-frame value is $9/2$ and for $u\le4$ the elementary upper bound is $u$. For $m=6$ the even construction gives $5$, strictly more than $9/2$. All nonadjacent competitors satisfy

$$A(u,v)\le 1+\frac{2(u-1)}{v-u+1}\le 1+\frac{2(m-2)}3<m-\tfrac32,$$

by the [offline comparison, Theorem 6](../anomaly/fifo-clock.pdf). For $m=6$ the last inequality reads $11/3<9/2$. The same strict comparison for $m=2,3,4,5$ follows from the following base bounds.

| $m$ | Last pair lower bound | Earlier adjacent upper bound | Nonadjacent upper bound |
|---:|---:|---:|---:|
| 2 | $3/2$ | 1 | 1 |
| 3 | 2 | $3/2$ | $5/3$ |
| 4 | $5/2$ | strictly below $5/2$ | $7/3$ |
| 5 | $9/2$ | 4 | 3 |

The one- and two-frame formulas are in the [preprint](../anomaly/fifo-clock.pdf). The third row uses the [hand proof of strictness](../adjacent/strict.md) at $(3,4)$. For completeness, the following literal traces prove the four lower bounds without any search. Each digit is one name. The columns give a cold prefix, the first copy of the block, and the two hand orders just before and after that block.

| $m$ | Prefix | Block | Before (small, large) | After (small, large) | Misses (small, large) |
|---:|---|---|---|---|---|
| 2 | 011023 | 32201 | 23, 013 | 01, 321 | 2, 3 |
| 3 | 012032121304 | 0401123 | 104, 1234 | 423, 4013 | 2, 4 |
| 4 | 012332104105 | 45401123023505411234230554411023 | 4105, 01235 | 0523, 25413 | 8, 20 |
| 5 | 01234051234150015633512443200561 | 23461223350 | 23461, 345061 | 46150, 612350 | 2, 9 |

All bits are clear at both boundaries except for large positions 3 and 4 when $m=5$, which are marked at both. Match the before and after orders position by position and extend the resulting bijection to all names. Apply that permutation to the block at each repetition. The miss counts then repeat.

For $m=7$ the explicit four-round witness gives $47/8>11/2$. For $m=9$ the [two-pass construction, Theorem 12](../anomaly/fifo-clock.pdf) gives $15/2$. For $m=11$ the [earlier odd construction](README.md#4-the-family-at-m4k3) gives $19/2$. These small lower bounds only require witnesses. No computed upper certificate is needed for the all-size comparison.

Taking $b=N-1$ finishes the proof, since all capacities $M\ge N$ have only compulsory large misses and ratio at most one. The remaining sections establish the two general odd constructions.

## 2. A round and its order map

Use exactly $M+1$ available names and one-based hand order throughout. Write $M=m+1$ and $n=m-1$. At a round boundary all small bits are set, all large bits clear, and the large ring contains the small set plus one private page at slot 2. Each joint request misses in both rings. A gain misses only in the large ring. Denote the original large slots by $L_i$, and the two joint arrivals by $U,V$.

Choose one of the two pairs of large victim positions below. They must contain the two intended small victims, in either order. Mark the victims by hits. Any extra marks specified later apply to surviving common pages.

1. Request the single name outside the large ring. The small ring makes a full sweep and replaces its head. The large ring replaces slot 1.
2. Request the displaced common page as a gain. This replaces the private page in slot 2.
3. Request the now missing name as a second joint. The second small victim is normally the original second page. When the distinguished page is second, arrange one skip as described below and evict the original third page. The large ring replaces slot 3.
4. Continue requesting the single missing large name until the small set is again contained in the large ring.

Let $v$ be the earlier victim slot. The large hand passes both marked victims once and stops when it replaces slot $v$ on its second turn. In the absence of extra marks the resulting orders are as follows. Zero denotes the remaining private page.

| Round | Victim slots | New large order | Large misses |
|---|---|---|---:|
| B | $m-1,m+1$ | $L_{m-2},0,L_m,U,L_1,V,L_3,\ldots,L_{m-3}$ | $2m-2$ |
| D | $m-2,m$ | $L_{m-3},0,L_{m-1},L_{m+1},U,L_1,V,L_3,\ldots,L_{m-4}$ | $2m-3$ |

To verify the table, start with pending page $U$. At each unmarked slot exchange its contents with the pending page. Upon evicting the old private page in slot 2, use that page as $V$. Apart from the final replacement every later displacement is a common page, hence the next requested name. On the first turn omit the two marked slots. On the return turn replace slots 1 through $v$. Reading from $v+1$ gives the displayed lists. There are $M+v$ inspections and two passes. The surviving private page is at distance two from the stopping slot in either row.

The second small search follows a full sweep. Its only intervening gain is $L_1$, so the intended second victim is clear provided it is distinct from $L_1$. In all the orders below both victims are near the end of the large ring. On deleting the distinguished page from the small order, every round drops the first two active pages and appends $U,V$. This is true even when the skip puts the distinguished page between the two new arrivals. Its small position at the start of successive rounds is

$$2,\ m-1,\ m-3,\ldots,4,\ 2,\ldots$$

Hence it needs one skip every $n/2$ rounds. All other small survivors and both arrivals are evicted at least once in the large chase and immediately requested as gains after the small reset. The special marks below preserve this property or explicitly restore the corresponding small bit. The large bits are clear at the end.

**Effect of one extra pass.** In a B round an additional mark at an interior first-turn slot $p$ with $4\le p\le m-3$ interchanges the destinations of $L_{p-1}$ and $L_p$. It costs one large miss. Indeed, the pending $L_{p-1}$ waits until slot $p+1$, while $L_p$ stays at $p$. The second turn advances both once. Disjoint such interchanges can be used together. A further mark on the new occupant of $p+1$ before its second visit undoes this interchange. The pending $L_p$ then skips $p+1$ and reaches $p+2$, while $L_{p-1}$ stays at $p+1$. In a D round a first-turn mark at $M$ exchanges output slots 3 and 4. The two relevant old occupants are $L_{m-1}$ and $L_M$, separated on the first turn by the second marked victim.

## 3. The reference order on the active pages

Delete the distinguished page from the small ring. There are $n$ active positions. Let $X$ be the stationary large order on $n+1$ slots for the even construction, with 0 at slot 2. The subscripts on $X$ are positions. The values are indices into the current active small order.

To recall why $X$ exists, the even B map sends the arrivals to positions 4 and 6. Follow each with steps of four, except that $n-2$ goes to 1 and $n$ goes to 3. Stop at $n-1,n+1$. When $n=4k$, the first path runs from 4 to $n$ then from 3 to $n-1$, and the second runs from 6 to $n-2$ then from 1 to $n+1$. When $n=4k+2$, the first path runs from 4 to $n-2$ then from 1 to $n-1$, and the second runs from 6 to $n$ then from 3 to $n+1$. Both have $n/2$ entries. Give the first path labels $n-1,n-3,\ldots,1$ and the second $n,n-2,\ldots,2$. Thus the two active victims occupy $n-1,n+1$. Subtracting two from each surviving active label and labeling the arrivals $n-1,n$ restores $X$.

Write $I_p$ for the large list obtained by inserting the distinguished page $*$ at position $p$ in $X$, keeping the active labels. Whenever $4\le p\le m-3$, the unmodified B map sends $I_p$ to $I_{p+4}$. Indeed the two victim positions shift by one, the distinguished page moves forward four places, and deleting it from the displayed B output leaves the even B output. This order identity is separate from the small skip. Section 5 shows how to realize the identity when a skip is needed.

## 4. Small capacity $m=4k+1$

In this case $n=4k$. At the start of each block of $k$ rounds take the order

$$J=(*,0,X_3,X_4,\ldots,X_{n+1},X_1).$$

Use D, then B with extra marks at 5 and 7, then $k-2$ ordinary B rounds.

* In $J$, the two active victims occupy $m-2,m$, exactly the D positions. Substituting $J$ into the D row gives $I_6$ with positions 4 and 5 exchanged. In fact the first seven output entries before relabeling are $X_{n-2},0,X_n,X_1,U,*,V$, whereas the even B order would put $U$ before $X_1$.
* In the next B round the marks at 5 and 7 exchange the destinations of the pairs $(4,5)$ and $(6,7)$. The first exchange restores the active order. The second moves the distinguished page one place farther, giving $I_{11}$. These two marked survivors are reloaded on the second turn.
* Each ordinary B round advances the insertion by four until it reaches position $m-2=4k-1$. There are $k-3$ such advances, possibly zero. At that position the B row sends the distinguished page to slot 1 and the page that would have led the even output to its end. This recovers $J$. The two victim slots are correct throughout since the insertion precedes the two active victim positions.

Begin with the distinguished page second in the small ring. A skip is needed once every $2k$ rounds, at the start of every other block. Then $L_1=*$, so the gain in step 2 has already marked it in the small ring. It is displaced again from slot 2 on the second large turn and the resulting gain restores its small bit after the skip. There is no extra charge for this skip.

Over $2k$ rounds the large ring loses six misses relative to $2m-2$ per round. Each of the two blocks has one D round and two additional passes. Dividing by $4k$ small misses gives $m-1-3/(2k)$.

## 5. Small capacity $m=4k+3$

Here $n=4k+2$. Start at $I_M$ with the distinguished page second in the small ring. Use a block of one D round and $k$ B rounds. In the absence of small skips, D sends $I_M$ to $I_4$ by its displayed order map. The B rounds advance the insertion through $4,8,\ldots,4k$ and back to $M$. The victim slots in D are unchanged from the active order, and those in B are shifted by one.

Whenever a small skip is needed, hit the distinguished page between the gain and the second joint. Touch it again immediately after that joint. It is still present at its original large slot, and the second touch restores the small bit without changing the large mark. The following rules restore the order at a cost of two large misses per skip.

* In B the slot is $p\in\{4,8,\ldots,4k\}$. After the first turn installs a new page at $p+1$, touch that page before the hand returns there. The two extra passes cancel the exchange as in Section 2. This works also at $p=4k=m-3$ because $p+2$ is exactly the stopping slot.
* In D the extra pass at $M$ produces $I_4$ with positions 3 and 4 exchanged. In the following B round mark the page at slot 4 before the first joint. This exchanges the two destinations back, giving $I_8$. No new small skip is then due, and the victims have not changed.

The block length $k+1$ and the skip spacing $2k+1$ are coprime. In $(k+1)(2k+1)$ rounds there are $2k+1$ D rounds and $k+1$ skips. The only skip in a D round is the first one. Its correction is complete before the period ends. Relative to $2m-2$ per round the total shortfall is $(2k+1)+2(k+1)$. Dividing by twice the number of rounds gives $m-1-1/(2k+2)-1/(2k+1)$.

## 6. Reaching the starting order from empty rings

Let $F$ be $J$ or $I_M$ as appropriate, now expressed in actual small positions. Replace $*$ by 2, leave 0 and 1 unchanged, and increase every other active label by one. The two paths in Section 3 give

$$(F_4,F_6,F_8,F_{10},F_{14})=(m-1,m,m-3,m-2,m-4).$$

For $m=13$, the value at 14 is supplied by $X_1$ in $J$. For larger $m$ the five values come directly from the two paths.

Here is the short inversion from the [even preparation](../adjacent/construction.md#reach-it-from-empty-rings), applied directly at the odd capacity. Suppose the target has private position $s=1$ or 2 and the input has private position 1. Put victims 1 and 2 at $v=M-s$ and $M$. Mark an extra set $H$ in positions $2,\ldots,v-1$. The first joint replaces the private head, the second joint starts the chase, and the large hand stops at $v$ on its second visit. If the unmarked positions in that interval are $y_1<\cdots<y_a$, the arrivals go to $s+2,s+1+y_1$. An extra marked position $i$ goes to $s+1+i$. Each $y_j$ for $j<a$ goes to $s+1+y_{j+1}$ and the last goes to $3-s$. For $s=2$ the remaining old position $m$ goes to 3. These rules follow from advancing to the next clear position on the first turn and one further position on the second. Thus if the arrival destinations hold $m-1,m$, inversion simply adds two to the surviving target labels.

Invert $F$ with $s=2$ and $H=\{2,4,6,7,8,9,10\}$. The arrivals go to 4 and 6. Positions 3, 5 and 7 go to 8, 14 and 10, giving predecessor $G$ with $G_3=m-1,G_5=m-2,G_7=m$. Invert $G$ with $s=1$ and $H=\{2,3,4,6\}$. The arrivals go to 3 and 7. Position 3 goes to 5, so the new predecessor $K$ has $K_3=m$.

Finally set $t=m+1-K_4$. Start with a clear private head and all common pages marked, a configuration obtainable from empty by [Lemma 13 in the preprint](../anomaly/fifo-clock.pdf) using $M+1$ names. Put labels 1 and $t$ in slots $m-1,m$. Assign each other common slot $i$ the label $K_{d(i)}+t$ reduced to $1,\ldots,m$, where $d(i)=i+3$ for $2\le i<m-1$ and $d(M)=2$. The missing target positions 3 and 4 correspond to exactly the two victim labels. Make the first joint, hit original small positions 2 through $t-1$, then make the second joint. It passes every marked old common page. Chase until the private eviction at $m-1$. The arrivals land at 4 and 3, and the surviving pages at $d(i)$, giving $K$. Only the pages at large positions 2 and 3 can lack small marks, and both are touched by the marks in the next round. Play the two inverted rounds in forward order to reach $F$.

After a period the hand-relative orders and bits agree up to renaming. Since there is exactly one name outside the large ring at each request for a missing page, the same instructions can be repeated indefinitely on the original alphabet. The fixed preparation cost vanishes in the ratio. This proves both lower bounds with cold start.

## 7. Scope and checks

Write $E_N$ for the largest ratio supremum on at most $N$ names. The bounds give $N-3-6/(N-3)\le E_N<N-5/2$ for $N\ge15$. For every $N\ge4$,

$$\left\lfloor E_N+\tfrac12\right\rfloor=N-3+\mathbf{1}_{\{4,7\}}(N).$$

Determining the exact fractional part for arbitrary adjacent capacities remains open.

[The trace generator](moving.py) implements the construction directly. Run `python3 -B extremal/moving.py 25` from repository root to obtain the first case left open by the previous comparison. The command `bash extremal/check.sh` checks the predicted orders against the ring implementation and replays the traces with a separate queue simulator. These checks support the proof. No large-capacity enumeration is used to establish the theorem.
