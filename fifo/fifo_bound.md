# The exact cost of enlarging a FIFO cache

A FIFO cache ignores hits. On a miss it inserts the requested page, evicting the oldest insertion if full. How much can more space hurt? For any two capacities the worst factor is an integer, and a repeating scan of just one page more than the larger cache suffices after a finite preparation.

Bélády, Nelson and Shedler studied this anomaly in 1969 [1]. Fornai and Iványi disproved the proposed universal factor of two in 2010 [2]. Here the capacities stay fixed, and the bound even holds for each page separately.

## 1   The sharp bound

Run two initially empty FIFO caches of integer capacities $1\leq m<M$ on the same nonempty finite word $w$ of unit pages. Every miss loads exactly the requested page. Write $F_c(w)$ for misses at capacity $c$, and $F_c(w,x)$ for those on page $x$. Take the supremum over all words, allowing at least $M+1$ distinct page names. Set $d=M-m+1$.

$$\sup_w\frac{F_M(w)}{F_m(w)}=\left\lfloor\frac{M}{M-m+1}\right\rfloor=k,\qquad F_M(w,x)\leq k\,F_m(w,x).$$

**Why the bound holds.** Fix one residency of page $x$ in the smaller cache, from its insertion up to but excluding its eviction. During this time at most $m-1$ other small misses occur. The next one would evict $x$.

Between two consecutive large misses on $x$, there must be requests for at least $M$ distinct other pages. Indeed, the first $M$ intervening large misses are on different pages, since each insertion survives the next $M-1$ misses. Immediately after the first miss on $x$ in this pair, the smaller cache contains $x$ and at most $m-1$ other pages. Thus at least $d$ small misses occur strictly between the pair if both lie in the same small residency.

If that residency covers $r\geq 1$ large misses on $x$, its $r-1$ disjoint gaps each cost at least $d$ small misses. Consequently

$$ (r-1)d\leq m-1,\qquad r\leq 1+\left\lfloor\frac{m-1}{d}\right\rfloor=\left\lfloor\frac{M}{d}\right\rfloor.$$

Each large miss belongs to one such residency of its page, including when both caches miss together. Sum first by page and then over pages. This also proves the inequality for any common nonnegative cost per page.

**Supremum versus maximum.** The final small insertion can cover at most one large miss on its page. Hence the total inequality is strict on every finite word if $k>1$. For $k=1$, a single request gives equality. With at most $M$ page names, the larger cache only has compulsory misses, so the supremum is always one.

---
# A scan that reaches the bound

## 2   Scheduling the misses in the smaller cache

Put $n=M+1$, so $d=n-m$. Number pages from $0$ to $n-1$. Repeat the scan $0,1,\ldots,n-1$ forever, starting at time zero. With initial queue $(1,\ldots,M)$, oldest first, the large cache misses on every request. We will make the small cache miss precisely $n$ times in $k$ scans, once per page.

Define $g=\gcd(n,k)$ and $h=n/g$. Mark these instants, extending periodically in both directions for analysis.

$$ p_i=ik+\left\lfloor i/h\right\rfloor\quad(0\leq i<n),\qquad p_{i+n}=p_i+kn.$$

**Every page gets one mark.** Write $i=ah+b$ with $0\leq a<g$ and $0\leq b<h$. Since $hk$ is divisible by $n$, the page at $p_i$ is $bk+a$ modulo $n$. For fixed $a$ these are precisely the $h$ pages congruent to $a$ modulo $g$, because $k/g$ and $h$ are coprime. In particular, two marks on the same page are exactly $kn$ time steps apart.

**The gap estimate.** Every $d$ consecutive gaps between marks have sum strictly less than $n$. If $g=1$, all gaps equal $k$ and $dk\leq n-1$. Otherwise, within a period the gaps equal $k$ except at group boundaries, where they equal $k+1$. The wraparound gap equals $k-g+1\geq1$. Since $h=n/g\geq n/k>d$, at most one longer gap occurs among $d$ gaps. Both $n$ and $dk$ are multiples of $g$, so $dk+1<n$ when $g>1$.

**Why FIFO obeys the marks.** Start the small queue with the pages at the last $m$ marks before time zero in chronological order. At a mark the page is absent, since its previous mark was $n>m$ marks ago. The page inserted at $p_i$ is due for eviction at $p_{i+m}$. Applying the gap estimate to the last $d$ gaps before $p_{i+n}$ gives

$$p_{i+m}=p_{i+n-d}>p_{i+n}-n=p_i+(k-1)n.$$

So all $k-1$ intervening visits to that page hit. This proves by induction on requests that the queue always consists of the last $m$ marked pages. After $kn$ requests both queues return to their initial states.

## Example   Four entries versus five

The marks are $0,2,4,7,9,11$. A constant stride of two would never mark an odd page. The correction moves the last three marks by one step. The small queue starts as $(4,1,3,5)$.

| Page | 0 | 1 | 2 | 3 | 4 | 5 | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 entries | miss | hit | miss | hit | miss | hit | hit | miss | hit | miss | hit | miss |
| 5 entries | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss |

The large cache misses twice on every page. The small cache misses once on each. This simultaneous equality across all pages makes the same multiplier sharp for weighted miss costs whenever the scan contains a page with positive cost.

---
# Reaching the queues from empty

## 3   A constructive warm-up with no extra pages

The scan needs a prescribed small queue contained in the large one. The following construction reaches **any** such ordered queue while leaving the large queue equal to $(1,\ldots,M)$. It gives an independent proof of the reachability needed here. Earlier work also constructs FIFO control states [2, Lemma 6].

**Representation.** Request $1,\ldots,M$. Keep an auxiliary list $C$ of the large cache’s members, initially in that order. Its last $m$ entries are the small queue, oldest first. The other entries are spares. Requesting the first entry of $C$ hits the large cache and misses the small one, so rotating $C$ one place to the left preserves this representation. We can therefore choose any cut of its circular order.

**One large miss.** Suppose the missing page is $v$ and the next large victim is $u$. We can insert $v$ at any circular position and delete $u$ while preserving the order of every survivor.

1. Rotate by requests until the desired insertion point comes just before the first entry. Request $v$ and append it to $C$. Both caches miss. The list now has $M+1$ entries and still ends in the actual small queue.
2. Rotate by requests until $u$ comes first. Each first entry requested before stopping is a spare and is still in the large cache. Delete $u$ from the list without requesting it. This restores the representation with $M$ entries.

**Placing the pages.** Choose a target list $T$ of $1,\ldots,M$ ending in the desired small queue. Force large misses in order $0,1,\ldots,M$, evicting $1,2,\ldots,M,0$. Place $0$ and $1$ arbitrarily. For $v=2,\ldots,M$, insert $v$ immediately before its next neighbor in the circular order of $T$ restricted to $\{1,\ldots,v\}$. That neighbor has already been placed. The victim is always outside the placed nonzero pages. Inductively these pages have the target circular order. Finally rotate to $T$.

For the scan in Section 2 use $T=(p_1\,\mathrm{mod}\, n,\ldots,p_{n-1}\,\mathrm{mod}\, n)$. There are at most $M-1$ rotations before and $M-1$ after each forced miss. The prefix uses $O(M^2)$ requests and $O(M)$ working storage. If it gives $a,b$ misses in the small and large caches, appending $t$ periods gives

$$\frac{b+tkn}{a+tn}\ \longrightarrow\ k\qquad (t\to\infty).$$

**Cost to reach a target ratio.** For any $0<\varepsilon<k$, a sufficient number of periods for a cold ratio of at least $k-\varepsilon$ is the smallest nonnegative integer $t$ satisfying $\varepsilon(a+tn)\geq ka-b$. This follows by multiplying the displayed fraction by its positive denominator.

**Concrete check.** For $m=4,M=5$, a shorter valid prefix is 1 2 3 4 5 0 1 2 3 5 0 4 1 3 5. It costs 15 small and 11 large misses. Each subsequent pair of scans costs 6 and 12. The first full pair already gives 23 large versus 21 small misses.

---
# What the bound predicts in software

## 4   A reproducible capacity regression

CPython’s regular-expression module checks a FIFO dictionary before a larger secondary cache [5]. In an isolated CPython 3.12.16 process, the experiment changed only the private front capacity between runs, cleared both caches, and called re.compile on the same sequence of ordinary literal pattern strings. The secondary capacity stayed at 512. Each row uses its own constructed prefix and scan.

| Entries | Calls per period | Front misses | Factor | ns per call |
|---|---:|---:|---:|---:|
| 255 → 256 | 32,896 | 257 → 32,896 | 128× | 170.4 → 750.5 |
| 250 → 256 | 9,252 | 257 → 9,252 | 36× | 175.4 → 771.7 |
| 249 → 255 | 9,216 | 256 → 9,216 | 36× | 178.6 → 726.5 |

The counts cover one repeating period after preparation. For the first row, preparation itself takes 65,794 calls and produces 65,794 versus 513 front misses. Including that prefix, 10,000 periods give a ratio of 124.81, approaching the **128-fold** steady-state ratio. All 257 patterns fit in the secondary cache, so both configurations incur zero secondary misses in the period.

The times are medians of nine measurements per capacity on one x86-64 host, with run order alternating, four periods per measurement and no cache inspection in the timed loop. The first row shows a **4.40-fold** time ratio. This synthetic stress test measures front-cache handling on an engineered trace. It does not estimate typical Python performance.

## Scope and independent checks

**Sizing.** A worst-case factor at most $q$ for integer $q\geq1$ is equivalent to $qM>(q+1)(m-1)$. Taking $q=1$ recovers $M\geq2m-1$ [1]. Over all capacity pairs and $N\geq3$ available page names, the sharp supremum is $\lfloor(N-1)/2\rfloor$, by $d\geq2$ and the pair $(N-2,N-1)$. This settles the extremal suggestion in [2, §5] in the supremum sense. The relative-competitiveness literature includes finite-state comparison [3] and block-level analysis relative to LRU [4]. I did not find this all-pairs FIFO formula there. Publication priority remains unverified.

**Extension.** The proof of the upper bound needs only $M$ distinct other pages between successive large misses on a page. It therefore covers a larger LRU cache as well. The same ratio is sharp there. Load the desired small queue directly and start the scan. LRU misses on every request after the first scan.

**Linux.** With an unchanged set mapping the proof applies separately to each independent FIFO set. Linux bcache offers a FIFO option, but scans buckets, skips ineligible victims and fills a free list [6]. Its behavior requires separate testing. The theorem makes no performance claim for Linux page reclaim.

**Verification.** Replay checked both queues and every mark for all 8,128 pairs through $M=128$. A separate finite-state search verified the upper bound across 50,055 states for all pairs through $M=7$. The proof is independent of these checks.

## References

1. [L. A. Belady, R. A. Nelson & G. S. Shedler (1969). An anomaly in space-time characteristics… CACM 12, 349–353.](https://research.ibm.com/publications/an-anomaly-in-space-time-characteristics-of-certain-programs-running-in-a-paging-machine)
2. [P. Fornai & A. Iványi (2010). FIFO anomaly is unbounded. Acta Univ. Sapientiae, Informatica 2, 80–89, §5.](https://arxiv.org/pdf/1003.1336#page=7)
3. [J. Reineke & D. Grund (2008). Relative competitiveness of cache replacement policies. LCTES.](https://doi.org/10.1145/1384529.1375506)
4. [S. Kahlen & J. Reineke (2025). A Unified Framework for Quantitative Cache Analysis. arXiv:2503.16588.](https://arxiv.org/abs/2503.16588)
5. [CPython. Lib/re/__init__.py, _compile and _cache2. The experiment ran on the local 3.12.16 implementation.](https://github.com/python/cpython/blob/main/Lib/re/__init__.py)
6. [Linux. Bcache documentation and drivers/md/bcache/alloc.c, invalidate_buckets_fifo.](https://kernel.googlesource.com/pub/scm/linux/kernel/git/torvalds/linux/+/8934827db5403eae57d4537114a9ff88b0a8460f/drivers/md/bcache/alloc.c#214)
