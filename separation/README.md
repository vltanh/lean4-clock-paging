# Exact amplification when the capacity gap is large

The [extension](extension.md) gives the same ratio and first finite inequality for $M\ge (2+\sqrt{3})(m-1)$. The residue bound in Section 6 below still assumes $M\ge4m-4$.

This is a hand proof for one-bit CLOCK with **clear insertion**. Both rings start empty. A hit sets the bit. A miss fills the next vacancy or passes and clears marked slots until replacing the first clear slot. The hand then advances. All slots are eligible and requests are serial.

Write $G_k$ for the miss count of the ring with $k$ slots on a shared word. For $2\le m<M$, put $a=m-1$ and $d=M-m+1=M-a$.

**Theorem.** If $d\ge 3a$, equivalently $M\ge 4m-4$, then for every finite word,

$$
d(G_M-G_m)\le a\max(0,G_m-m).
$$

Consequently the exact worst-case amplification over nonempty words is

$$
A(m,M)=\frac{M}{M-m+1}.
$$

The proof includes the empty start. It gives an upper bound for each finite word and a matching limiting construction. It does not claim a sharp finite maximum at every small miss budget. The separate one-slot case has ratio one.

## 1. Counting inspections

Update the small ring first. Count **every** inspection by the large hand as one tick, including the installation into a vacant slot. At tick $t$ take the state just before that inspection, with the request already processed by the small ring. Let $S(t)$ and $L(t)$ be the cumulative counts of small misses and losses there. A loss is a small miss on a large hit. A gain is a large miss on a small hit. A joint miss costs both rings one miss. Write $L$ for total losses.

A page in the large ring and outside the small one is private. At any tick after the initial fill there are at least $d$ private pages, since the pending request is in the small ring and absent from the large ring. At any such boundary, among pages private there, each page that was in the small ring at some time since an earlier boundary needs its own intervening small eviction. This charges at most the difference of the two $S$ values.

In particular, for any two ticks $i,j$ with $j-i\ge 2M$,

$$
S(j)-S(i)\ge d. \tag{1}
$$

Every slot has been inspected at least twice during ticks $i$ through $j-1$. Its old occupant cannot survive untouched. Thus each resident at $j$ has been in the small ring since $i$, including any insertion of the request pending at $i$.

## 2. Productive evictions

Pair each gain on page $x$ with its preceding eviction from the large ring. Call that eviction tick $t$ productive. The pairing is one-to-one. The victim was continuously in the small ring from tick $b=t-M$ through the gain.

Indeed, the previous visit to the same large slot, at $b$, left $x$ there clear. Any later hit before $t$ would have prevented the eviction. After $t$ the first request for $x$ is the paired gain. Since this is a small hit, $x$ stayed resident and was never touched between the request at $b$ and this gain. This reasoning includes a scan that visits the slot twice on one request.

When one small slot must survive untouched, the small hand can visit it at most once and any other slot at most twice. Hence $S(t)-S(b)\le 2a$. A more precise bound will rule out gains at the earlier boundary.

**Lemma 1.** Let $p$ be the page pending at $b$. Unless the request at $b$ is a gain on $x$ itself, the upper bound is $2a-1$.

If it is a joint miss on $x$, the small bit of $x$ is clear and the small hand cannot visit that slot at all. If it is a joint miss on a different page, the newly inserted small tail $p$ can be visited at most once, because the slot of $x$ precedes it. If it is a gain on a different page, that small slot has just been marked, so at most one of its two possible visits can evict.

In the exceptional case the preceding productive eviction $v$ of $x$ is strictly earlier than $b$. From $v-M$ through $t$, the small slot of $x$ survives with just one intervening touch, the gain request at $b$. It can be passed at most twice. Each other slot can therefore be visited at most three times. This gives at most $3a$ small misses. By (1), since $t-(v-M)>2M$, we must have $d=3a$ and all three visits to each other slot must evict.

## 3. Marked pages left behind

We will use the following observation. Suppose a small page is held untouched from a tick $b$ to a later tick $t$. If another page $y$ is hit in the small ring after $b$ and evicted by $t$ without another admission, its slot must be visited twice after its last hit. This cannot happen for a page newly admitted after $b$. A new slot starts at the tail, so two further visits require passing the held slot twice. The same exclusion applies to the small tail just installed at $b$.

**Lemma 2.** The request pending at $b=t-M$ for a productive $t$ is always a joint miss.

Suppose it were a gain. Its page $p$ was evicted at a productive $v<b$. Consequently $b>M$, and $p$ is held in the small ring from $b-M$ until the gain request at $b$. Consider the private pages at $t$ that were never in the small ring from $b$ to $t$. They were already private at $b$ and stayed in their large slots. To survive through $t$ they had to be marked at $b$. The slot at tick $b$ itself cannot be one of these pages, since it holds the productive victim at $t$.

Each such mark requires a large hit after the slot's previous visit, hence after tick $b-M$. Each such page uses at least two visits to one small slot after $b-M$ through $b$. If its last request was a small hit, the hand had to clear and then evict it. If it was a small miss, the hand had to insert and then evict it. Each slot other than that of $p$ gets at most two visits during this interval. Two different pages cannot both use the same two visits, since each occupies the slot between them. There are therefore at most $a$ such pages.

All other private pages at $t$ require separate small evictions after $b$. Consequently $d\le a+S(t)-S(b)\le 3a$. Equality is necessary throughout. By Lemma 1 we are in the exceptional case. Therefore the preceding interval from $b-M$ to $b$ used two visits to every slot other than the one holding $p=x$. The following interval from $b$ to $t$ has $2a$ small misses, requiring two more visits to each of the same slots. This is impossible. Lemma 1 allows at most three visits per other slot over the entire interval from $v-M$ to $t$, which contains both intervals. This contradiction proves the lemma.

## 4. Group the gains

Starting with the first productive tick $t$, take all productive ticks in $[t,t+M)$ as one group. Start the next group at the next uncovered productive tick. For a given group let $X$ be its victim pages and $k=|X|$. These are distinct because the large hand visits different slots. Each is already in both rings at $t$, since the preceding visit for any group member occurred strictly before $t$. None is the pending request at $t$, so $k\le a$.

For a group followed by another starting at $h$, define

$$
b=t-M,\qquad \ell=L(t)-L(b).
$$

**Lemma 3.** The shortfall in the small misses between group starts satisfies

$$
\delta=d-[S(h)-S(t)]\le 2(a-k+\ell). \tag{2}
$$

If $h\ge t+2M$, (1) suffices. Otherwise set $s=h-M$ and $w=h-2M$. Then $b\le w<t\le s<t+M$. At least $\delta$ pages private at $h$ stayed outside the small ring throughout the interval from $t$ to $h$. Call their set $Y$. They were already private at $t$ and could not be requested between these boundaries. In particular $X$ and $Y$ are disjoint.

Every $y\in Y$ must have received a large hit after the request at $w$ and before the request at $t$. In fact its slot is inspected at some $z\in[t,h)$, which must be its only inspection in that interval since it survives without a touch. Hence $z\ge h-M=s$. Its mark was set after the visit at $z-M\ge w$.

For each page of $X\cup Y$, consider the small residency containing its last request through the boundary at $t$. Charge it if its admission was a loss after $b$. There are at most $\ell$ charged pages. If all of $Y$ are charged, (2) follows. Otherwise fix one uncharged $y$.

The last request for this $y$ after $w$ was a hit in both rings. Indeed it set its large bit and a small miss there would have been a charged loss. Its small slot was visited twice after this hit by time $t$. The observation in Section 3, with the productive victim at $t$ held throughout, applies to every uncharged page in $Y$. Each used an old small slot at $b$, excluding the newly installed tail from Lemma 2.

An uncharged page of $X$ may also use one of these old slots. The only other possibility is a joint admission on the request pending at $b$ or a later request. For a productive eviction $u$ of this page, that installation must be at $u-M$, since $u-b<2M$ and the page remains in its last small residency. More explicitly, an intervening large eviction would require at least two full turns between installation and $u$. If the installation were at or before $w$, the page would be clear in the small ring and untouched from $w$ through $t$. Its slot could not be passed even once, contradicting the two visits needed to evict the chosen $y$.

Let $r$ count these joint admissions for $X$ after $w$. All other uncharged pages of $X\cup Y$ use distinct old slots at $b$, of which there are $a$. Therefore, with $P=a-k+\ell$,

$$
\delta\le |Y|\le P+r. \tag{3}
$$

If $r=0$ we are done. Otherwise each of the $r$ pages has its productive eviction strictly after $s$, because $u-M>w$. Its small bit stays clear throughout $[t,s]$. Avoiding all $r$ slots permits at most $m-r$ small misses there.

From $s$ to $h$ the victim of $h$ must survive untouched, so each other small slot gets at most two visits. The $r$ pages are different from that victim because they occupy distinct large slots at $s$ and their productive evictions lie strictly between $s$ and $h$. Each must survive until its gain. If the gain occurs by $h$, it marks the small slot before that slot could be visited even once, so at most one visit can evict. If the gain is later, no eviction from that slot is possible. Thus the bound for this second interval is at most $2a-r$.

In fact it is at most $2a-r-1$. By Lemma 2 the request pending at $s$ is a joint miss. If this request installs the victim of $h$, its small slot is clear. The hand cannot pass it, and each of the $r$ other slots cannot evict at all. Otherwise the extra unit saved in Lemma 1 comes from the slot of the pending page at $s$. This slot is different from the $r$ slots, since their pages are already in the large ring and the pending page is absent from it. Adding the two intervals gives

$$
S(h)-S(t)\le (m-r)+(2a-r-1)=3a-2r.
$$

It follows that $\delta\ge 2r$ since $d\ge 3a$. Together with (3) this gives $r\le P$ and proves (2).

## 5. Sum and attain

Let $n$ be the number of groups, $K$ the total gains, and $D=na-K$ the total number of unused places in the groups. The intervals for $\ell$ are disjoint since successive group starts are at least $M$ ticks apart. Thus $\sum\ell\le L$. If there is a gain, the first group starts after at least $M+1=m+d$ small misses. Summing (2) up to the last group and using $d/a\ge3$ gives

$$
G_m-m\ge nd-2D-2L\ge nd-\frac{d}{a}(D+L)=\frac{d}{a}(K-L).
$$

Without gains the assertion is immediate. Since $G_M-G_m=K-L$, this proves the finite inequality.

For completeness, the matching construction works whenever $d\ge m$. Fill the rings sequentially with $M$ distinct pages and touch every small resident. The large order is $d-1$ clear private pages followed by the marked common pages. Request the missing page from an alphabet of $M+1$ names on each of $d$ successive joint misses, updating the missing name each time. Before each of the first $d-m+1$ misses touch all small residents. The small ring evicts in arrival order. The first $d-1$ large victims are private. The next scan clears a marked prefix of length $d$ and evicts the oldest of the last $m$ arrivals. Continue requesting the missing name for $m-1$ more requests. Each is a gain, and the last removes a private page. The large order again has $d-1$ clear private pages followed by the common pages. Refresh their marks and repeat. Each round costs $d$ and $M$ misses. This establishes equality in the limit.

## 6. A finite-budget consequence

Let $F(j)$ be the maximum large miss count at exactly $j$ small misses. For $j<m$ the answer is $j$. Otherwise write $j=m+qd+e$ with $0\le e<d$ and put $B=d-3a$. Define on nonnegative integers

$$
f(c)=c+\max(0,c-B),\qquad
v(x)=\min\left(x,\left\lceil\frac{x+B}{2}\right\rceil\right).
$$

The inverse threshold $v(x)$ is the least $c$ with $f(c)\ge x$. The following interval has a constant-operation evaluation.

$$
j+qa\le F(j)\le j+qa+\max(0,a-v(d-e)).
$$

In particular the exact answer is $j+qa$ whenever $e<d-f(a-1)$. This covers every $e\le d-a$ when $d\ge 4a-1$. For $q=0$ all residues are exact since there are at most $M$ names.

**Upper bound.** The proof of Lemma 3 gives more than (2). When $r>0$, we have $B+2r\le\delta\le P+r$, hence $r\le P-B$. In every case $\delta\le f(P)$. Since $f$ is nondecreasing and superadditive, summing gives $j-m\ge nd-f(D+L)$. If $n\le q$ there are at most $qa$ gains. Otherwise set $l=n-q\ge1$. We have $D+L\ge v(ld-e)$. Increasing the argument of $v$ by $d\ge 2a$ increases its value by at least $a$, as is immediate from the formula for $v$. Therefore

$$
K-L=na-(D+L)\le qa+a-v(d-e).
$$

**Attainment of the lower endpoint.** Start the construction in Section 5 after just $m$ distinct requests. The $d-1$ vacancies play the part of the clear private prefix on the first round. The first $d-1$ joint requests fill them with distinct fresh pages. Then the same large scan and chase occur as before. Use $q$ rounds and finally $e$ fresh joint requests. The totals are $m+qd+e$ and $m+qM+e$. For instance, with $m=128$ and $M=512$, the decomposition of $j=1{,}000{,}000$ gives $q=2597$ and $e=27$. Both bounds give $1{,}329{,}819$.

## 7. Algorithmic consequence

For the ratio use the formula in the theorem when $M\ge4m-4$. For the other pairs, $M<4m$, so the reachable-state bound in [the finite note](../finite/clock_finite.pdf) gives $2^{O(m\log(m+1))}$ states. The graph can be enumerated in polynomial time in its own size by expanding requests and taking longest paths on the acyclic graph of non-idle small hits. The reset matrix and Karp's algorithm are also polynomial in that size. All integer weights and indices have polynomial bit length in $m$. Thus exact computation takes

$$
2^{O(m\log(m+1))}+\operatorname{poly}(\log M)
$$

bit operations, with an absolute constant in the exponent. This is fixed-parameter tractable in the smaller capacity, even with the larger capacity written in binary. The exponential dependence on $m$ persists when the two capacities grow together. No lower bound for all exact algorithms follows from the state count.

Run `python3 exact.py 128 512` from the repository root to use the direct branch. Use `python3 separation/budget.py 128 512 1000000` for the finite-budget example. Run `python3 separation/check.py` and `python3 separation/test_budget.py` for sample checks of the intermediate inequalities, matching constructions and solver branches. These checks support the proof and do not replace it. The proof is a draft without formal verification or a priority claim.
