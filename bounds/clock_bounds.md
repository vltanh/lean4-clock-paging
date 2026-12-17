# Sharp worst-case bounds for CLOCK

An initial reference bit changes the worst-case cost of CLOCK. With $M$ slots and the same capacity for an optimal offline cache, setting the bit on admission gives a sharp miss ratio of $M$. Clearing it gives $2M-1$. This note proves the exact maximum at each finite offline miss count and gives a separate result on enlarging a cache running the same policy.

## 1   Model and finite theorem

Both caches start empty. Each request names one unit page. Every miss installs that page and evicts exactly one resident if full. There is no prefetching or bypass. Initially empty slots fill in order. At capacity, the CLOCK hand inspects successive slots in circular order. It decrements a positive counter and advances. At zero it replaces the page and advances once more. All slots are eligible. A new page starts at integer $b$, and a hit adds one up to the cap $C$, with $0\leq b\leq C$. This is a bounded form of generalized CLOCK [1].

Let $G(w)$ count these misses at capacity $M$. Let $O(w)$ count the fewest possible misses at capacity $1\leq m\leq M$ with full knowledge of the word. Set $d=M-m+1$, $B=b+1$, $U=C+1$ and $q=\lfloor\max(0,j-m)/d\rfloor$.

$$\max_{w:\,O(w)=j}G(w)=j+(m-1)\left\lfloor\frac{qU}{B}\right\rfloor.$$

This is an attained maximum for every integer $j\geq 0$. Just $M+1$ page names suffice. For nonempty words the sharp worst-case ratio follows by sending $j$ to infinity.

$$\sup_w\frac{G(w)}{O(w)}=1+\frac{(C+1)(m-1)}{(b+1)(M-m+1)}.$$

| Policy | Initial b | Cap C | Equal sizes | Slots for 2× against 128 |
|---|---:|---:|---:|---:|
| FIFO | 0 | 0 | M | 254 |
| CLOCK, marked on admission | 1 | 1 | M | 254 |
| CLOCK, clear on admission | 0 | 1 | 2M − 1 | 381 |
| Capped counter example | 1 | 5 | 3M − 2 | 508 |

**Sizing example.** To cap this worst-case ratio at two against an offline cache of 128 slots, the minimum capacities in table order are 254, 254, 381 and 508. These are worst-case guarantees against a clairvoyant baseline. They do not predict typical hit rates.

**Comparing two online caches.** Section 4 classifies every size pair and admission value for $C\geq 1$ and finds the first possible anomaly by small miss count. For clear-bit CLOCK, the ratios are unbounded even for any fixed positive capacity increment as $m$ grows.

---
# Counting hand movements

## 2   Upper bound at every offline miss count

Use any demand comparator $A$ of capacity $m$, processing each request just before CLOCK. A hit in $A$ leaves membership unchanged. Let $j$ be its total misses. This includes the optimal offline policy as a special case. With at most $M$ distinct names the bound is immediate, so assume the cache fills and later misses again.

Call an inspection of one slot a **tick**, including the inspection that evicts. Number the ticks beginning at one after the initial fill of $M$ slots. A sweep of $M$ ticks visits each slot exactly once. On every tick the currently requested page is in $A$ and absent from CLOCK until the replacement. Hence at least $d$ CLOCK residents are absent from $A$ just before the tick.

## Why the number of ticks is bounded

At tick 1 at least $M+1=m+d$ distinct pages have been requested. Compare the states just before ticks $t$ and $t+UM$, whenever both exist, with the comparator already updated for the current request in each state.

Every resident at the later tick has been requested since the earlier state. Otherwise it could neither have entered nor have survived all $U=C+1$ inspections of its slot. Each of the at least $d$ residents missing from $A$ at the later tick therefore entered or was touched in $A$ and subsequently left it. They require $d$ different comparator evictions. The request pending at the earlier tick is harmless. It already belongs to $A$.

Applying this to ticks $1,1+UM,1+2UM,\ldots$ proves that the total tick count is at most $qUM$. Each new sample needs another $d$ comparator misses.

## Why the excess is at most m − 1 per B sweeps

Charge a full-cache CLOCK miss to the tick at which its search **starts**. Consider starts in the interval of ticks $(t,t+BM]$. The requested pages for those starts are distinct. After insertion, the earliest eviction of that page is $BM$ ticks later, and another search for it can only start on a still later tick.

The request whose scan covers tick $t$ is also excluded from these starts, since it is inserted at or after $t$. For $t=0$ use the page that completed the initial fill. Thus only $m-1$ other pages were in $A$ at this boundary. Each further distinct start requires an $A$ miss after the boundary, up to and including the request in progress at the right boundary. These comparator intervals are disjoint.

Write $qU=\ell B+r$ with $0\leq r<B$. Use an initial $rM$ ticks, followed by $\ell$ blocks of $BM$ ticks, truncating at the end. For $r>0$ the initial piece has at most one start because each filled slot began with at least $b$ credits. That first request is new and costs $A$ a miss. The initial fill already cost $A$ at least $M$ misses. Summation gives $G\leq j+(m-1)\ell$.

---
# A matching request generator

## 3   Reaching the finite bound from empty

For $j\leq m$ request $j$ different pages. Otherwise start with $m$ distinct names. Keep an auxiliary comparator $A$ containing them. List CLOCK slots from the hand. Treat the $d-1$ empty slots as zero-credit placeholders with no name. The remaining slots are $m-1$ shared pages and one shared tail, all at credit $b$.

**One round.** Repeat the following operation $d$ times. Hit the tail $C-b$ times, raising it to $C$. Request a page absent from CLOCK and discard the former tail from $A$ to admit it. While there are empty slots use fresh names. Once full there is a unique missing name among $M+1$, and $A$ is contained in CLOCK before each of these operations. The first $d-1$ operations replace empty or obsolete zero-credit slots.

Immediately before the last search begins, the hand sees a group of $m-1$ pages shared with $A$, then a group of $d$ pages just discarded by $A$, all with credit $C$. The pending new request is in $A$. Whenever CLOCK evicts a shared page, request that missing page next. It costs $A$ nothing and keeps that slot shared. Stop when CLOCK evicts the first discarded page. All pages in $A$ are then present again.

**Count by slot.** Every shared slot is inspected $U$ times before the first discarded page is evicted on its $U$th visit. The other $d-1$ discarded pages have been inspected $U-1$ times and now have credit zero. The newly inserted tail starts at $b$. This restores the starting configuration apart from the common credit of the first $m-1$ shared slots.

Each such slot started with credit $b$ and is replaced at every $B$th inspection of that slot, since it gets no intervening hits. After $q$ rounds it has contributed exactly $\lfloor qU/B\rfloor$ replacements. Every such replacement induces one additional CLOCK miss on an $A$ hit. The remaining $e=j-m-qd<d$ operations simply consume $e$ zero-credit slots, with one miss in each cache per operation.

The comparator has spent $j$ misses and CLOCK attains the formula. If the actual optimum cost less, Section 2 applied to that smaller budget would give a strictly smaller upper bound on CLOCK’s count. This proves optimality and completes the theorem.

## Example   Two slots, clear on insertion

Start with 0 1 and repeat the block 1 2 0 2 2 1 0 1. After four requests of the block the queue is $(0,2)$ with both bits clear. The next four interchange the roles of 1 and 2 and restore the initial queue $(0,1)$ with both bits clear. It misses six times per block. Keeping page 0 and alternating the other slot costs two. After three blocks CLOCK has **20 misses** and the optimum has **8**.

## Example   A capped usage counter

With $m=M=128$, $b=1$, $C=5$ and $j=130$, the two rounds give each shared slot twelve inspections. Each is replaced six times, adding $6\cdot127=762$ misses. The generated trace has 900 requests, 892 CLOCK misses and 130 optimal misses.

---
# When more space first hurts

## 4   Exact classification with the same policy at both sizes

Use identical $b,C$ in two initially empty rings with $m<M$ and $C\geq1$. An anomaly means $G_M>G_m$ on the same word. The minimum below counts **small misses**, with no constraint on the number of hits. Every construction uses only $M+1$ names and gives one extra large miss. The zero-cap case is FIFO, outside this classification.

**Admission below the cap.** For $b<C$ an anomaly is possible exactly when $m\geq2$. The minimum is $G_m=M+1$.

**Admission at the cap.** For $b=C$ an anomaly is possible exactly when $m\geq3$. The minimum is $G_m=M+2$.

## Necessity

A one-slot cache misses on every change of page. With at most $M$ names the large cache has only compulsory misses. Thus an anomaly needs at least $M+1$ small misses. At $b=C$ the large cache’s first replacement evicts the very first name, as every counter is full. The small cache already evicted that name on its own first replacement. With only $M+1$ small misses, every small miss is compulsory, so the name cannot return to the small cache. A further large miss would require a further small miss.

**Two small slots at the cap.** The small cache always evicts its head, since the tail has credit $C$. During one small residency of a page $x$ there is at most one other small miss. From a large miss on $x$ until that small residency ends, at most two other names can therefore be requested. They are the other small resident and the one possible new page.

Evicting $x$ from the large cache requires requests to at least $M$ other distinct pages after its insertion. Indeed, just before $x$ is evicted, its slot is being visited for at least the $(C+1)$st time since insertion. Every other slot occupied at insertion precedes it on each pass. Any untouched original page there would already have been evicted. All $M-1$ other residents have therefore been requested, and the pending request is different from all of them. If the ring was only partly full at insertion, later fills are themselves requests. Since $M\geq3$, each small residency accounts for at most one large miss on its page.

**Consequence.** For two small slots and admission at the cap, the inequality holds separately for each page. Any nonnegative weighting of the misses by page preserves it.

---
# Building the first anomaly

## 5   Admission below the cap

Let $d=M-m+1$ and $m\geq2$. Request the pages $0,1,\ldots,m-1$, then introduce the $d$ pages $m,\ldots,M$ in order. Before each of the first $1+\max(0,d-m)$ introductions, hit every small resident $C$ times to saturate it. Each such small miss takes $C$ full passes, leaving the surviving pages at zero and evicting the head. At most $m-1$ further introductions remain after the final saturation, so these also evict in arrival order.

The large ring’s first replacement finds a saturated prefix of length $h=\max(m,d)$ and a suffix at credit $b<C$. It evicts page $h$, which still belongs to the small cache because $d\leq h\leq M-1$ and the last $m$ introductions were $d,\ldots,M$. Request $h$ again. The totals are $M+1$ and $M+2$.

**Example.** Clear-bit CLOCK with two slots versus 100 uses 298 requests. The counts are 101 and 102. Thus even a fiftyfold expansion can hurt.

## Admission at the cap

Let $m\geq3$. Start with $0,\ldots,m-1$. Next request $m,\ldots,M-1$, then $0$, then $M$. Before each of these requests hit Section 1 exactly $C$ times. This protects Section 1 in the small ring. To see why, index the small slots by their original names. The successive victim slots cycle through

$$0,2,3,\ldots,m-1.$$

At the start of a cycle all slots are saturated and the hand is at slot 0. The miss clears the ring and replaces slot 0. The next search skips the refreshed slot 1 and replaces slot 2. Subsequent searches replace the remaining zero slots. At the next cycle boundary all counters are again full after refreshing slot 1.

The second request for 0 therefore misses in the small cache and hits in the large. The next request, $M$, misses in both, evicting 0 from the large ring. In the small ring 0 cannot leave on this miss because it is the most recent insertion at full credit. Now request 0 and 1 in succession. Both hit in the small cache. The large ring evicts the clear Section 1 to load 0, so both miss there. The totals are $M+2$ and $M+3$ as claimed.

**Example.** With three slots versus four and $b=C=1$, the generated word is 0 1 2 1 3 1 0 1 4 0 1. The small ring misses six times. The large ring misses seven times.

---
# Repeating the anomaly

## 6   CLOCK with a clear reference bit on admission

Fix $b=0,C=1$ and $2\leq m<M$. FIFO has a safe capacity threshold [2]. Section 4 shows why no such threshold holds here. We next show that the difference can be sustained indefinitely.

Let $d=M-m+1$. Set $r=m$ for $m\leq d$, and otherwise $r=d\lfloor m/d\rfloor$. After finite preparation the construction gives $d$ small misses and $d+r-1$ large misses per round. Hence

$$1+\frac{r-1}{d}\ \leq\ \sup_w\frac{G_M(w)}{G_m(w)}\ \leq\ 1+\frac{2(m-1)}{d}.$$

The upper bound uses Section 2 with the small cache as comparator. For fixed $d$, the lower bound tends to infinity as $m$ increases. This leaves a gap for the sharp ratio at fixed sizes.

**First case.** Suppose $m\leq d$. Begin with $d-1$ clear pages private to the large cache followed by $m$ marked common pages. Mark all small residents too. Make $d$ joint misses using the unique page outside the large cache at each step. Refresh all small bits before each of the first $d-m+1$ misses. The large cache’s first $d-1$ victims are private. Its next scan skips $d$ marked pages and evicts the oldest of the last $m$ insertions. Request each newly missing page for $m-1$ steps. These are small hits and large misses. The hand ends at $d-1$ clear private pages followed by the common pages. Hit all common pages to restore the marks. Initializing by a sequential fill and marking the common pages suffices.

**Second case.** Suppose $m>d$. The next page constructs the repeating queues, including the preparation that realizes their order from empty.

## Example   Adding one slot

For even $m$ and $M=m+1$ the repeated part has miss ratio $M/2$. With 32 and 33 slots, 2,000 rounds give 4,000 and 66,000 misses. The 14,614-request preparation costs the smaller cache substantially more. Including that cost, the full 144,614 requests from empty give **18,053 and 66,034 misses**. Increasing the number of rounds amortizes the preparation and takes the ratio toward 16.5.

---
# Constructing the repeated anomaly

## 7   When the small size exceeds the gap parameter

First suppose $m$ is a multiple of $d$. Read the small queue from its hand in groups of $d$. The large queue starts with $d-1$ clear private pages. Its common suffix lists the groups in reverse group order, with the last page of each group moved to its front. All common pages are marked in both caches.

Request the uniquely missing large page $d$ times, recomputing it each time. Call these requests $v_1,\ldots,v_d$. The small cache clears all bits on the first search and loses its first group. The large cache loses its private prefix, clears the common suffix, and evicts $v_1$. Now chase each successive eviction for $m-1$ requests. In order these requests are $v_1,\ldots,v_{d-1}$ and the $m-d$ surviving old common pages in their large order. All hit in the small cache. The final victim belongs to the old first small group.

The large queue now has $d-1$ clear private pages followed by $v_d,v_1,\ldots,v_{d-1}$ and the old survivors. The small queue has moved its first group to the end with contents $v_1,\ldots,v_d$. Refresh all common marks. This is the claimed invariant.

**Remainder.** Apply this construction to $r$ ordinary small slots. Place $m-r$ extra common pages between the first two ordinary slots in the small ring and just before the common suffix in the large ring. Hit them before each ordinary request. In the small ring the first miss of each round starts at an ordinary group boundary, clears the ring, and evicts that first ordinary page. The extra slots lie strictly inside a group and are skipped on subsequent passes. Each large search reaches a clear ordinary slot within one turn. Thus it skips any extra slots it meets. Deleting the extra slots gives exactly the ordinary evolution.

## Preparing the queues

With the large membership fixed, any small order of its pages is attainable using large hits. Mark all small residents and miss on a spare to obtain all clear bits. To change membership, mark just the pages preceding an unwanted victim and request a missing target page. All small bits end clear. To permute the order, form a circle of one spare followed by the small queue. Requesting the spare rotates the list. Marking the head first and requesting the spare swaps those two circular neighbors up to rotation. Adjacent swaps and rotations suffice.

Let the final large tail be $y$, and the desired small order be $P,y,Q$. Fill the large ring with a spare $a$ followed by the desired large list except $y$. Touch all large pages. If $Q$ is nonempty, arrange the small queue as $a$, then $Q$ without its first page, then a future private page $z$, then $P$. For empty $Q$ use $a,P$. Mark all small pages. Request $y$, clearing both rings and evicting $a$ in each. Request $Q$ in order, then mark the common pages. This realizes both queues exactly.

Indeed, if $Q=(q_1,\ldots,q_t)$, the small order just after loading $y$ is $q_2,\ldots,q_t,z,P,y$. Each successive request for $q_i$ misses in the small ring, evicting the next needed page or finally $z$. These requests hit the large ring. Its private pages stay clear.

---
# Implementation scope and checks

## 8   Where the insertion rule matters

**Linux device mapper.** The dm-bufio implementation [3] clears the reference bit on insertion, places the entry before the cursor and marks hits. Its eviction scan clears marked bits and tests the eligibility of unmarked entries. The model applies to a serial, fixed-capacity ring with all victims eligible. Real clean and dirty lists, held buffers, movement between lists, failed searches and concurrency require further modeling. The accompanying C program is an independent userspace implementation.

**Counting vetoes.** A limited extension permits a zero-credit slot to be skipped and left at zero while the hand advances. Require every search to finish and no other change in the model. If there are $s$ such skips, replace $q$ in the upper bound by $\lfloor(\max(0,j-m)+s)/d\rfloor$. At consecutive samples in Section 2, each later resident outside the comparator either costs a comparator eviction or survived untouched through $U$ visits, consuming at least one veto. Different untouched residents require different vetoes. Section 2’s bound on excess misses per interval remains unchanged.

**PostgreSQL.** The source [4] uses an initial usage count of one, a cap of five and a sweep that decrements positive counts on unpinned candidates. The corresponding idealized row on Section 1 assumes one increment per hit. Pinning and nondefault access strategies can break that correspondence.

## A discrepancy in the literature

Consuegra et al. [5, §2] specify clear-bit insertion, while Theorem 6 gives a ratio that yields $M$ at equal capacities. The rank argument in §4.3 misses the insertion step. With queue $[a,b^*]$ and $b$ outside the offline cache, replacing $a$ with an unmarked $x$ leaves $b$ at rank 2 in the order of unmarked pages followed by marked pages. The claimed unit drop need not occur. The two-slot trace on Section 3 violates even $20\leq2\cdot8+2$. Its increasing excess rules out any fixed additive constant. Marked admission recovers the stated ratio. A separate online note [6] already observes the two-slot failure. I did not find the general finite formula in the sources checked.

**Checks.** Independent offline replay verified 31,416 witnesses. Dynamic programming over 190,044 state and budget pairs checked 1,100 exact maxima through $M=4$. A separate replay checked 13,206 first-anomaly witnesses for caps one through six. The Python and C simulators agree on 1,498 traces, covering all 496 size pairs with $2\leq m<M\leq33$. These computations check the constructions. The proofs hold for arbitrary capacities.

**Exhaustive search.** A state records each slot’s counter and comparator membership in hand order. The comparator’s size determines how many of its pages are outside CLOCK. The search tries every resident, a comparator-only page when available, and a fresh name. It tries every comparator victim and closes under all comparator hits at each budget.

## References\n\n1. [V. F. Nicola, A. Dan & D. M. Dias (1992). Analysis of the Generalized Clock Buffer Replacement Scheme. SIGMETRICS.](https://www.csd.uoc.gr/~hy460/pdf/p35-nicola.pdf)\n2. [P. Fornai & A. Iványi (2010). FIFO anomaly is unbounded. See Theorem 1 for the FIFO threshold.](https://arxiv.org/pdf/1003.1336)\n3. [Linux, drivers/md/dm-bufio.c. See lru_insert, lru_reference and lru_evict.](https://codebrowser.dev/linux/linux/drivers/md/dm-bufio.c.html#109)\n4. [PostgreSQL, bufmgr.c, freelist.c and buf_internals.h. Source links are included with the code.](https://doxygen.postgresql.org/bufmgr_8c_source.html)\n5. [M. E. Consuegra et al. (2017). Analyzing Adaptive Cache Replacement Strategies. arXiv:1503.07624v2, §§2 and 4.3.](https://arxiv.org/pdf/1503.07624v2)\n6. [Algorithm, “CLOCK algorithm”, Pitfalls. A prior clear-bit counterexample for two slots.](https://algorithm.tamnd.com/clock/)
