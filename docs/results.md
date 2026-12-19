# Results for FIFO and CLOCK

[Manuscript](paper/main.pdf) · [TeX source](paper/main.tex) · [Reproduction guide](../scripts/manuscript/README.md) · [Lean proof guide](verification.md) · [Prior work](prior-work.md) · [Lean alignment](../Palomar/formalization.yaml)

The numbers below refer to the combined manuscript. Each numbered statement links to its source line. The code beside it is the TeX label. An explicit word proves a lower bound. An integer certificate supplies an upper bound through the graph argument in the cited section. Timing and trace tables describe specific replays. The [Lean comparison](#lean-comparison) gives the exact scope of kernel verification.

[Extrema](#extrema) · [FIFO](#fifo) · [Counters](#counters) · [Clear CLOCK](#clear-clock) · [Algorithms](#algorithms) · [Exact values](#exact-values) · [Systems](#systems) · [Prevention](#prevention) · [Open questions](#open-questions)

## Lean comparison

The declarations below are in the `ClockPagingChallenge` namespace of the [Challenge](../Palomar/Challenge.lean) and [Solution](../Palomar/Solution.lean). The body of each proof uses the corresponding `ClockPaging` theorem. All other results in this index are paper arguments, computations, observations or questions.

| Source | What Lean checks | Declaration |
| --- | --- | --- |
| §2.3 | Exact optimum and clear CLOCK cost on `01(12022101)^t`, failure of factor two with additive slack | [`offline_cycle`, `offline_not_two`](../ClockPaging/Offline.lean) |
| Theorem 3.1 | FIFO upper bound for each page, natural prices, unit costs and strict total inequality when $K>1$ | [`fifo_pagewise`, `fifo_weighted`, `fifo_total`, `fifo_strict`](../ClockPaging/Fifo.lean) |
| Theorem 3.1 | Sharpness at $(3,4)$ on five names, simultaneous for all pages | [`fifo_three_four_pages`, `fifo_three_four`](../ClockPaging/FifoSharp.lean) |
| Theorem 4.1 | One-frame upper bound and equality, separation from two frames on for clear insertion | [`clock_one`, `clock_one_tight`](../ClockPaging/One.lean), [`clock_separation`](../ClockPaging/Separation.lean) |
| Theorem 4.2 | One-frame total bound, lower threshold and first clear anomaly | [`clock_one_total`](../ClockPaging/One.lean), [`clock_first_lower`, `clock_first_attain`](../ClockPaging/First.lean) |
| Theorem 5.1 | Equal capacities of two, clear insertion against offline paging, all integer budgets | [`offline_upper`, `offline_attain`, `offline_ratio`](../ClockPaging/OfflineBound.lean) |
| Lemma 6.6 | Clear CLOCK at $(2,3)$, upper bound on all words, attainment on four names and sharp ratio | [`pair_exact`](../ClockPaging/Pair.lean) |

## Extrema

Two empty, fully associative caches of capacities $1\le m<M$ receive the same finite word of serial requests. Every page occupies one slot. A miss admits the page and, if full, removes a resident. $G_k$ counts misses at capacity $k$ including fills. Call a miss in both caches a **joint**, one only at $M$ a **gain** and one only at $m$ a **loss**. A private page is resident only at $M$.

Put $a=m-1$, $d=M-m+1$ and $z_+=\max(z,0)$. On nonempty words using at most $N$ names, $A_N(m,M)$ is the supremum of $G_M/G_m$ and $E_N$ is its maximum over pairs. $A$ drops the alphabet bound. $F(j)$ maximizes $G_M$ at exactly $j$ small misses, allowing the empty word for $j=0$. Unless qualified, the rule is clear CLOCK. A hit sets the bit. On a full miss the hand clears and passes marked slots, replaces the first clear slot, inserts clear and advances. For $M\ge N$ every large miss is compulsory and $A_N=1$.

| §1 | Question or result |
|---|---|
| [Question 1](paper/sections/01-introduction.tex#L54) `Qfixed` | How large can the ratio be at a prescribed upgrade? See §§3–9 and 15–19. |
| [Question 2](paper/sections/01-introduction.tex#L101) `Q` | Which pair maximizes the ratio on a fixed alphabet? See §§3, 5 and 14. |
| [Theorem 1.1](paper/sections/01-introduction.tex#L106) `main` | For $N\ge4$ the unique winner is $(N-2,N-1)$. Even $A(u,v)$ for every other $u<v\le N-1$ is strictly below $A_N(N-2,N-1)$. Hence unrestricted adjacent values strictly increase. For $N\le3$ all pairs tie at one. |
| [Theorem 1.2](paper/sections/01-introduction.tex#L122) `adj` | For $m\ge2$ and $N\ge m+2$, $m-3/2\le A_{m+2}(m,m+1)\le A_N(m,m+1)\le A(m,m+1)\le m-1/2$. The upper endpoint is the supremum exactly for $m=2,5$. The parity bounds are in §§11–13. |
| [Corollary 1.3](paper/sections/01-introduction.tex#L140) `round` | Round halves up. The adjacent value rounds to $m-1$, except to $m$ for $m=2,5$. For $N\ge4$, $E_N$ rounds to $N-3$, except to $N-2$ for $N=4,7$. For $N\ge15$, $N-3-6/(N-3)\le E_N<N-5/2$. |
| [Question 3](paper/sections/01-introduction.tex#L251) `preventionQ` | Which hit records suffice for inclusion and accuracy, and at what cost? See §§21–26. |

Section 2 distinguishes the same-policy denominator from an offline optimum. At equal size two, `01` followed by $t$ copies of `12022101` gives clear CLOCK $2+6t$ misses. An offline cache can keep page 0 for $2+2t$ misses. The limiting factor three rules out a factor of two even with fixed additive slack. [Independent simulation and offline dynamic program](../scripts/manuscript/pages.py)

## FIFO

FIFO ignores hits and removes the earliest admission. Put $n=M+1$ and $K=\lfloor M/d\rfloor$. For the periodic classifications in §3 take $K\ge2$, exactly $n$ names and positive miss counts.

| §3 | Result |
|---|---|
| [Theorem 3.1](paper/sections/03-fifo.tex#L8) `fifoall` | On every word, $G_M^x\le K G_m^x$ separately for each page $x$. For $N\ge n$, $A_N^{\mathrm{FIFO}}=K$. One family approaches the bound on every page, hence for any fixed nonnegative prices with positive sum on the construction. For $K>1$ every nonempty finite word has strict total inequality. On $N\ge n$ names, anomalies occur exactly for $M<2m-1$. |
| [Lemma 3.2](paper/sections/03-fifo.tex#L37) `spacing` | With $H=n/\gcd(n,K)$, mark $p_i=iK+\lfloor i/H\rfloor$ for $0\le i<n$ and extend by $p_{i+n}=p_i+nK$. The marks cover every residue modulo $n$ and $p_{i+d}-p_i<n$. |
| [Lemma 3.3](paper/sections/03-fifo.tex#L54) `fprep` | From empty, $O(M^2)$ requests on $n$ names prepare the large queue $1,\ldots,M$ and any ordered small subset of size $m$. |
| [Corollary 3.4](paper/sections/03-fifo.tex#L78) `fifopairs` | For $N\ge3$, $E_N^{\mathrm{FIFO}}=\lfloor(N-1)/2\rfloor$ and $E_N/E_N^{\mathrm{FIFO}}\to2$. All pairs tie at one for $N\le4$. For $N\ge5$ the final pair wins, tied only by $(N-3,N-2)$ when $N$ is even. |
| [Theorem 3.5](paper/sections/03-fifo.tex#L107) `scanclass` | Optimal recurrent scans correspond exactly to increasing marks with the period, residues and gap inequality of Lemma 3.2. The queues contain the preceding $M$ requests and the preceding $m$ marks. All such phases are reachable. From full orders it suffices to test $n(n)_m(n)_M$ requests, with $(n)_s=n!/(n-s)!$. |
| [Corollary 3.6](paper/sections/03-fifo.tex#L152) `fiforigid` | If $dK=M$, removing common hits from an optimal periodic orbit leaves a cyclic scan with a small miss every $K$ requests. |
| [Theorem 3.7](paper/sections/03-fifo.tex#L189) `advance` | More generally a mark $p$ may be advanced to an extra request strictly between scan events $p-n$ and $p-1$. For its admission $i$, admission $i+m$ must follow $p+(K-1)n$ and precede the next admission of that page. These periodic choices characterize optimal orbits up to common hits and renaming. A loss is possible exactly for $dK<M$. |
| [Corollary 3.8](paper/sections/03-fifo.tex#L263) `fraction` | Write $r=M-dK$. The maximum fraction of small misses that are losses is zero for $r=0$, $1-1/n$ for $r=1$ with $d$ odd and $K$ even, and one otherwise. |

[Schedule replay](../scripts/manuscript/benchmarks.py) · [Recurrent scan enumeration](../scripts/manuscript/extensions.py) · [Maximum-loss schedules](../scripts/manuscript/fifo_losses.py)

## Counters

A page enters with integer credit $b$ between zero and cap $C$. A hit increments up to $C$. A search decrements and passes positive credits and replaces the first zero. FIFO has $C=0$. Clear and marked CLOCK have $(b,C)=(0,1)$ and $(1,1)$ respectively.

| §§4–5 | Result |
|---|---|
| [Theorem 4.1](paper/sections/04-counters.tex#L18) `pagewise` | With $C\ge1$, the single-page supremum is one for $m=1$ or for $m=2,b=C$. Otherwise a word on $M+1$ names gives one small miss and $t+1$ large misses on the distinguished page for arbitrary $t\ge0$. Pricing that page at $W$ and the rest at one gives limiting cost ratio $(W+M)/(1+(C+1)(M-1))$. |
| [Theorem 4.2](paper/sections/04-counters.tex#L76) `first` | Total anomalies occur precisely in the unbounded cases of Theorem 4.1. Below cap with $m\ge2$, the first possible cost pair is $(M+1,M+2)$. At cap with $m\ge3$, it is $(M+2,M+3)$. Both use $M+1$ names. |

For the **offline comparison** allow $m=M$. The optimal demand cache starts empty, retains membership on hits and evicts only when full. Let $j$ be its misses, $q=\lfloor(j-m)_+/d\rfloor$, $U=C+1$ and $B=b+1$.

| §5 | Result |
|---|---|
| [Theorem 5.1](paper/sections/05-offline.tex#L9) `opt` | The sharp maximum of $G_M$ is $j+a\lfloor qU/B\rfloor$. Over all positive budgets the ratio supremum is $1+aU/(dB)$. A construction uses at most $M+1$ names. The upper bounds hold against any demand comparator on arbitrary alphabets. At equal capacities the sharp factors are $2M-1$ for clear CLOCK and $M$ for marked CLOCK. |
| [Corollary 5.2](paper/sections/05-offline.tex#L61) `scans` | Let $T_M$ count inspections on full misses, including victims. Its simultaneous maximum is zero for $j\le M$. For $j>M$ put $e=j-m-qd$. The maximum is $qUM-(d-1-e)$ and the ratio supremum is $UM/d$. Any nonnegative linear combination of both maxima is sharp. |
| [Corollary 5.3](paper/sections/05-offline.tex#L107) `veto` | With terminating searches and $\sigma$ skips of clear candidates, the finite miss upper bound holds with $q=\lfloor((j-m)_++\sigma)/d\rfloor$. |

The inspection identity is $T_M=R+bG_M+I-Z$, where $R$ counts replacements, $I$ counts successful hit increments and $Z$ is final credit. For **two online rings** take $m<M$, $C\ge1$ and $N\ge M+1$.

| §5 | Result |
|---|---|
| [Theorem 5.4](paper/sections/05-offline.tex#L143) `reverse` | For $m\ge2$, $A_N^{b,C}\ge\max(1,m/d)$ and $A_N^{C,C}\le M/d$. When $m\ge3$ and $d\le m$, reversed orders yield rounds of $(C+1)M$ requests, $(d,m)$ misses and $(Cm+d,CM+m)$ inspections. |
| [Theorem 5.5](paper/sections/05-offline.tex#L201) `markedbest` | At $m\ge2$, $m/2\le A_N^{1,1}(m,m+1)<(m+1)/2$. For $N\ge5$ the unique marked winner is $(N-2,N-1)$. For $N\le4$ all pairs tie at one under admission at the cap. |
| [Theorem 5.6](paper/sections/05-offline.tex#L297) `sat` | For $2\le d\le\min(C,m-1)$, $A_N^{C,C}=M/d$. For every positive cap and $N\ge5$ the last pair uniquely maximizes the saturated ratio. For $C\ge2$ its value is $(N-1)/2$. |

[Pagewise words](../scripts/manuscript/pages.py) · [First anomalies and offline maxima](../scripts/manuscript/counters.py) · [Joint cost check](../scripts/manuscript/demand/joint.py) · [Reversed orders](../scripts/manuscript/extensions.py) · [Saturated construction](../scripts/manuscript/saturated.py)

## Clear CLOCK

### Comparison and accounting

In §§6–10 the small cache updates first. A tick is a large inspection, including fills unless specified. An admission is a small miss. Let $S=G_m$ and $T_i$ be the ticks from admission $i$ up to, but excluding, admission $i+1$.

| §§6–8 | Result |
|---|---|
| [Lemma 6.1](paper/sections/06-balance.tex#L13) `cycles` | Recording bits, vacancies and the matching of shared pages suffices. Maximize the ratio over simple paths from empty and reachable simple cycles with positive denominators. $N\ge m+M$ gives the unrestricted value. |
| [Lemma 6.2](paper/sections/06-balance.tex#L63) `twointerval` | For consecutive complete admission intervals, $T_i+T_{i+1}\le2M$. |
| [Lemma 6.3](paper/sections/06-balance.tex#L96) `identity` | Sum $r+ac$ over private slots of hand position $r$ and bit $c$ to form $P$. The difference $(2M-d)\Delta S-d\Delta G_M-\Delta P$ equals the sum of victim costs, released private potential on losses, excess private counts above $d$ per tick and $d$ per shared marked pass. Hence $A\le1+2a/d$. |
| [Lemma 6.4](paper/sections/06-balance.tex#L125) `prepare` | One spare name suffices to prepare a clear private prefix, a marked common suffix and any marked small order of the common pages. |
| [Lemma 6.5](paper/sections/06-balance.tex#L157) `simple` | For $d\ge m$ and $j=m+qd+e$ with $0\le e<d$, $F(j)\ge j+qa$ and $A\ge M/d$. For $m=1$ the ratio is one. |
| [Lemma 6.6](paper/sections/06-balance.tex#L174) `two` | For $m=2$ and $M>2$, $F(j)=j+\lfloor(j-2)_+/(M-1)\rfloor$ and $A=M/(M-1)$. |
| [Theorem 7.1](paper/sections/07-large-expansions.tex#L2) `far` | For $m\ge2$ and $M\ge(2+\sqrt3)(m-1)$, $d(G_M-G_m)\le a(G_m-m)_+$ on every word and $A=M/d$. |
| [Lemma 7.2](paper/sections/07-large-expansions.tex#L25) `boundary` | If the victim of tick $t$ supplies a later gain and the request at $t-M$ is a gain, then $S(t)-S(t-M)\ge d-a$. |
| [Corollary 7.3](paper/sections/07-large-expansions.tex#L99) `residue` | For $d\ge3a$, put $v(x)=\min(x,\lceil(x+d-3a)/2\rceil)$. At $j=m+qd+e$ with $0\le e<d$, $j+qa\le F(j)\le j+qa+(a-v(d-e))_+$. For $(m,M,j)=(128,512,10^6)$ both give $1{,}329{,}819$. |
| [Theorem 8.1](paper/sections/08-near-capacities.tex#L2) `near` | Put $r=(d+1)\lfloor m/(d+1)\rfloor$. If $r\ge3(d+1)$, $(2r-3)/d\le A_{M+1}\le A\le1+2a/d$, of width at most $3+1/d$. When $d=o(m)$ the ratio is asymptotic to $2m/d$, twice the leading term for FIFO. |

[Finite budget bounds](research/separation/budget.py) · [Near-capacity construction](../scripts/manuscript/near.py) · [Joint state graph](../scripts/manuscript/formula.py)

### Adjacent capacities

Here $M=m+1$ and $m\ge3$ unless specified. A birth is a small eviction of a common page. The equality analysis assumes a cycle of ratio $m-1/2$.

| §§9–14 | Result |
|---|---|
| [Lemma 9.1](paper/sections/09-charging.tex#L19) `charging` | The balance terms pay one unit per admission except possibly the last admission and up to $m$ unfinished marks. Each small fill pays only for itself. |
| [Proposition 9.2](paper/sections/09-charging.tex#L93) `finiteupper` | Every nonempty finite word has $G_{m+1}<(m-1/2)G_m$. |
| [Theorem 9.3](paper/sections/09-charging.tex#L114) `wider` | For $m\ge5$ and any $M>m$, $dG_M<(2M-d-1)G_m$ on nonempty words. Thus $A\le1+(2m-3)/d$. |
| [Lemma 10.1](paper/sections/10-equality.tex#L16) `noloss` | On an equality cycle each admission is joint and evicts a common page. Each tick sees exactly two private pages. |
| [Lemma 10.2](paper/sections/10-equality.tex#L30) `marked` | Every birth is marked. Each common pass would pay for a short admission interval and the next zero-cost joint starting a long interval. |
| [Lemma 10.3](paper/sections/10-equality.tex#L48) `cheap` | A joint of victim cost zero with $T_i\le M$ cannot precede victim cost at most one. This excludes common passes and bounds birth cost by two. |
| [Proposition 10.4](paper/sections/10-equality.tex#L73) `rigid` | Equality of the supremum with $m-1/2$ forces $m=5$ for $m\ge3$. |
| [Lemma 11.1](paper/sections/11-even.tex#L61) `swap` | The B and D rounds give $2m-2$ and $2m-3$ large misses per two small misses before extra passes. In B a mark at slot $4\le p\le m-3$ swaps neighboring destinations and removes one large miss. Marking the new occupant of $p+1$ before its next visit undoes the swap and removes one further large miss. In D a mark at $M$ exchanges output positions 3 and 4. |
| [Example 12.1](paper/sections/12-odd.tex#L39) | At $m=25$ a period gives $570/24=95/4$, above the $47/2$ threshold for all smaller adjacent pairs. |
| [Corollary 13.1](paper/sections/13-preparation.tex#L108) `warm` | For $m\ge13$ and every $j$, a word on $m+2$ names gives $G_m=j$ and $G_M\ge(m-2)(j-6m-14)_+$. For even $m\ge6$ use $m-1$ in place of $m-2$. Hence $F(j)/(mj)\to1$ as $m,j/m\to\infty$, even on this alphabet. |
| [Corollary 14.1](paper/sections/14-extremal.tex#L41) `leaders` | For $N\ge8$, the leading pairs are $(j,j+1)$ in decreasing $j$ from $N-2$ to $\lceil2N/3\rceil$, with distinct ratios. The gap to the runner-up has limit inferior at least $1/2$. For $N\ge9$, exceeding $N-7/2$ requires the final pair and all $N$ names. |

The [construction](../scripts/manuscript/construct.py) prepares a stationary order at even $m\ge6$ and keeps one small page through the odd rounds. For $m+2$ names the lower bounds are

$$
\begin{cases}
m-1 & m\ge6\text{ even},\\
m-1-3/(2k) & m=4k+1,\ k\ge3,\\
m-1-1/(2k+2)-1/(2k+1) & m=4k+3,\ k\ge3.
\end{cases}
$$

Section 13 gives [literal words and short schedules](../scripts/manuscript/witnesses.json) for the remaining sizes. The hand proof in §14 uses these lower bounds and the equality obstruction independently of the upper certificates in §18.

## Algorithms

### Uniform estimate and cold start

| §§15–16 | Result |
|---|---|
| [Theorem 15.1](paper/sections/15-estimates.tex#L8) `estimate` | For every pair, $\ell\le A_{M+1}\le A\le u$ with $u-\ell\le3$ and $u\le2\ell$. Computing the endpoints takes a bounded number of arithmetic operations on $O(\log M)$-bit integers. Arithmetic and harmonic midpoints guarantee absolute error at most $3/2$ and relative error at most $1/3$, respectively. |
| [Theorem 16.1](paper/sections/16-initial-budgets.tex#L4) `initial` | For unrestricted words $F(j)=j$ through $M$ and $F(M+1)=M+1+\min(a,M-m)$. At $M+2$ the excess over $j$ is $a$, reduced by one exactly if $M=m+1$ and $m\ge3$. |
| [Theorem 16.2](paper/sections/16-initial-budgets.tex#L90) `qone` | For $m\ge2$ and $G_m<m+2d$ there are at most $a$ gains. Throughout $M+2\le j<m+2d$, $F(j)=j+a-\mathbf{1}_{\{M=m+1,\ m\ge3\}}$. For $q=1$ in Corollary 7.3 the lower bound is exact for every residue. |

The [uniform estimate](../scripts/manuscript/interval.py) uses $u=1+(2a-\mathbf{1}_{\{m\ge5\}})/d$ and the first applicable lower bound below, with $r$ as in Theorem 8.1.

| Condition | $\ell$ |
|---|---|
| $m\ge3(d+1)$ | $(2r-3)/d$ |
| $(m,d)=(8,3)$ | $4$ |
| $2d+2\le m<3d$ and $3d-m$ odd | $(M-1)/(d+c)$ with $c=0$ for even $d$ and $c=2/(m-2)$ otherwise |
| Remaining cases | $M/d$ |

[Rotation schedules](../scripts/manuscript/schedules.py) · [Cold-start witnesses](../scripts/manuscript/first.py) · [Initial state enumeration](../scripts/manuscript/extensions.py)

### Finite calculation

Let $s$ denote the state after the first $m$ fills without hits. The transfer graph retains states after small misses. Each edge of $T$ maximizes large misses on a string of small hits followed by one small miss. The best terminal reward on small hits alone is $f_v$. A return path from $v$ to $s$ of length $m$ and reward $m+f_v$ gives the augmented graph $R$. Let $n$ be the order of $T$ and $H=n+m-1$ that of $R$. A max-plus power records the maximum reward for a walk of the specified length.

| §17 | Result |
|---|---|
| [Lemma 17.1](paper/sections/17-algorithm.tex#L16) `hit` | After deleting hits that leave both rings unchanged, each small-hit string from a retained state has at most $6m$ requests and $2m-2$ large misses. |
| [Theorem 17.2](paper/sections/17-algorithm.tex#L32) `transfer` | For $j\ge m$, $F(j)=m+\max_v((T^{\otimes(j-m)})_{sv}+f_v)$. For $j<m$, $F(j)=j$. The ratio $A$ is the maximum cycle mean in $R$. A finite word attains it exactly when some maximizing simple cycle uses a return path. |
| [Proposition 17.3](paper/sections/17-algorithm.tex#L71) | With unrestricted names, $2^{m-1}(2^{M-m}-1)(M)_m\le n<2^{M+2m}(M)_m$. |
| [Corollary 17.4](paper/sections/17-algorithm.tex#L105) | Testing Theorem 7.1 before building the graph gives an exact algorithm with $2^{O(m\log(m+1))}+\operatorname{poly}(\log M)$ bit operations. |
| [Proposition 17.5](paper/sections/17-algorithm.tex#L116) | For $j-m\ge n$ an optimal walk consists of a prefix and suffix each shorter than $np$ around repetitions of a closed walk of length $1\le p\le n$. Hence eventually $F(j+P)=F(j)+P\lambda$, with $P=\operatorname{lcm}(1,\ldots,n)$ and $\lambda$ the maximum cycle mean in $T$. |
| [Theorem 17.6](paper/sections/17-algorithm.tex#L144) `envelope` | For fixed prices in $[1,W]$, $W\ge1$, and any $b,C$, the worst ratio over words and prices is a finite maximum of $(u+vW)/(x+yW)$ with nonnegative integer coefficients and $x+y>0$. Using $m+M$ names per endpoint price suffices. Breakpoints have degree at most two. The eventual affine slope is the greatest $v/x$ with $y=0$. Rational inputs admit exact optimization polynomial in graph size and input bit length. |
| [Theorem 17.7](paper/sections/17-algorithm.tex#L211) `pricecase` | The computer-assisted clear CLOCK value at $(2,3)$ is $\max((1+2W)/(1+W),(3+W)/5)$ for real $W\ge1$. It changes branch at $3+\sqrt{11}$. |

An ordinary determinant gives the same ratio. Assign $B_{uv}(x)=x^{R_{uv}}$ to edges and zero elsewhere. For each nonzero coefficient of $y^k$ in $\det(I-yB(x))$ with $k>0$, divide its degree in $x$ by $k$ and maximize. The reduced denominator is at most $H$. Repeated squaring answers a budget query in $O(\log j)$ matrix products. The eventual slope uses cycles of $T$ alone, whereas $R$ can also represent an exceptional finite word.

[Transfer and return graphs](../scripts/manuscript/formula.py) · [Price graph and slope](../scripts/manuscript/prices.py) · [Exact price inequalities](../scripts/manuscript/verify_prices.py)

## Exact values

The computer-assisted comparisons use integer inequalities, independent of any timing measurements.

| §§18–19 | Result |
|---|---|
| [Theorem 18.1](paper/sections/18-alphabet.tex#L7) `finite` | The adjacent values below follow from a repeatable lower witness and a strict upper bound on finite words. At $(9,10)$ the value is one for $N\le10$, $123/16$ for $N=11$ and $31/4$ for $N\ge12$. |
| [Lemma 18.2](paper/sections/18-alphabet.tex#L72) `positive` | For a trial bound $m-D/(2Q)$ with integers $0<D\le Q(m-1)$ and $Q>0$, any positive score after the fills admits a suffix of at least that score with strictly positive nonempty prefixes. It starts by evicting from the small ring a page marked in the large ring of age below $D/Q$. |
| [Proposition 18.3](paper/sections/18-alphabet.tex#L199) `finitepositive` | At $2\le m\le6$ and $N\ge m+2$, marked insertion gives $A_N^{1,1}(m,m+1)=m/2$. |
| [Theorem 19.1](paper/sections/19-periodicity.tex#L6) `periodic` | For unrestricted clear CLOCK, $F(j+2)=F(j)+9$ for $(5,6)$ and $j\ge14$. At $(6,7)$, $F(j+6)=F(j)+31$ for $j\ge13$, with $F(10^6)=5{,}166{,}629$. |

### Adjacent clear CLOCK suprema

| $m$ | $N=m+2$ | Unrestricted |
|---:|---:|---:|
| 2 | 3/2 | 3/2 |
| 3 | 2 | 2 |
| 4 | 5/2 | 5/2 |
| 5 | 9/2 | 9/2 |
| 6 | 31/6 | 31/6 |
| 7 | 47/8 | 47/8 |
| 8 | 7 | 7 |
| 9 | 123/16 | 31/4 |
| 10 | 9 | 9 |

At $(9,10)$ the [twelve-name witness](../scripts/manuscript/replay.py) has prefix costs $(160,53)$ and adds $(16,124)$ per block, small cache first. After 1,178 blocks it gives $146125/19008>123/16$. The [upper check](../scripts/manuscript/upper.cpp) bounds scores by integer labels, with [reference rows](../scripts/manuscript/expected.txt) and a [transition audit](../scripts/manuscript/audit.cpp). [Marked rows](../scripts/manuscript/budgets/marked.txt) use a [separate graph](../scripts/manuscript/budgets/marked.cpp).

### Budget recurrence data

The [budget table](../scripts/manuscript/budgets/expected.txt) lists initial excesses $e_k=F(m+k)-(m+k)$ from $k=0$ through $t+p$, then a row `rec m M threshold t period p increment g`. The [vector check](../scripts/manuscript/budgets/envelope.cpp) verifies translation by $g$ over $p$ steps at every retained state, so $e_{k+p}=e_k+g-p$ for $k\ge t$. The [evaluator](../scripts/manuscript/budgets/evaluate.py) also compares the initial ratios to $g/p$. The thresholds in Theorem 19.1 refer to the scalar $F$ and can precede the vector threshold.

| $m$ | $M$ in order | $(t,p,g)$ in the same order |
|---|---|---|
| $2$ | $3\le M\le9$ | $(M-1,M-1,M)$ |
| $3$ | $4,5,6,7,8$ | $(4,2,4),(5,3,5),(7,4,6),(8,5,7),(9,6,8)$ |
| $4$ | $5,6,7$ | $(14,2,5),(12,3,6),(12,4,7)$ |
| $5$ | $6,7$ | $(10,2,9),(12,3,7)$ |
| $6$ | $7$ | $(17,6,31)$ |

## Systems

| §20 | Result |
|---|---|
| Fixed mapping | With independent shards the largest local ratio is sharp globally. For an unrestricted FIFO upgrade and integer $q\ge1$, the ratio is at most $q$ exactly when $qM>(q+1)(m-1)$. |
| [Theorem 20.1](paper/sections/20-systems.tex#L27) `shard` | Let $h_j$ sum, over old shards, the smaller of the old capacity and the size of its intersection with new shard $j$. For any old demand policy and new counter CLOCK, the ratio stays bounded exactly when every $h_j\le K_j$, the new capacity. Then $\max_j(1+(h_j-1)U/((K_j-h_j+1)B))$ is an upper bound. Failure yields a conflicting scan on $K_j+1$ names. |
| Serial service | With per-request, miss and inspection costs $\tau,p,c$, weight the state graph by the total on each side. For adjacent reversed orders and fixed $C\ge1$ with $\tau+c>0$, the large-$m$ limit is $1+(p+c)/(\tau(C+1)+cC)$. |
| Counter model | For $m=255,M=256,C=5$, admission at five gives 128. At one, the ratio lies in $[127.5,382]$. Under the latter idealized PostgreSQL convention the reversed round at $(\tau,p,c)=(0,1,1)$ gives a time factor $1790/1279$. |

[Partition criterion and conflicting word](../scripts/manuscript/demand/partition.py) · [Cost comparison](../scripts/manuscript/demand/decide.py)

### Measurements and model checks

| Experiment | Finding | Evidence |
|---|---|---|
| Linux v6.18 `dm-bufio` list operations | In serial userspace with all candidates eligible, the constructed upgrade from 254 to 255 slots multiplies misses by 253 in the repeating part and about 240.63 including preparation. The total inspection ratio is about 1.96. The longer adjacent-exchange prefix drives the total miss ratio below one. | [Physical slots](../scripts/manuscript/demand/results/isolated.csv), [adjacent exchanges](../scripts/manuscript/demand/results/adjacent.csv) |
| CPython 3.12.16 regular expressions | Front-cache miss factors per prepared period are 128 for $(255,256)$ and 36 for $(250,256)$ and $(249,255)$. All patterns fit the secondary cache. Median time factors for the first upgrade were 4.16 and 4.43. | [Run](../scripts/manuscript/experiment/original.txt), [replay](../scripts/manuscript/experiment/replay.txt) |
| ARC request traces | Adding a slot sometimes raises misses. The largest observed clear increase is about 0.00635% on P9. Doubling reduces misses at every tested base size under either one-bit rule. | [Sizes](../scripts/manuscript/demand/results/sizes.csv), [Linux validation](../scripts/manuscript/demand/results/verified_linux.txt) |
| Admission at fixed size | Median changes in misses and inspections are $(+2.06\%,+56.60\%)$ from clear to marked, $(-1.51\%,+15.66\%)$ from marked to $(1,5)$ and $(-0.02\%,+89.06\%)$ from clear to $(1,5)$. On P3 at half footprint the marked rule breaks even at about 25.35 inspection costs per miss. | [Paired comparisons](../scripts/manuscript/demand/results/comparisons.csv), [summary](../scripts/manuscript/demand/results/summary.txt) |
| Modeled `dm-verity` metadata | A cached-block test before prefetch cuts median lookups by 87.64% with clustering and 16.50% with exact ranges. Median load changes are −14.90% and +0.18%. Delaying clustered prefetch gives 87.63% fewer lookups. A credit per newly verified leaf bounds cumulative extra probes by credits earned. | [Inputs and outcomes](../scripts/manuscript/demand/results/metadata.csv), [model](../scripts/manuscript/demand/metadata.cpp) |

Prefetch changes the word. Serial replacement events and modeled metadata accesses leave actual I/O, concurrency, pinning, list transfers and service overlap unmeasured.

## Prevention

Here $E$ is the common request batch length, $k$ is capacity, $d$ counts distinct names in the batch, $S_k$ denotes residents and $L_j$ the last $j$ distinct names by recency. Retention and staleness errors $a,b\ge0$ require $L_{k-a}\subseteq S_k\subseteq L_{k+b}$ after every prefix. Give rank one to the most recent page. Equal all-hit summaries from a common reachable boundary must leave identical states. A summary identifies the touched set.

| §§21–23 | Result |
|---|---|
| [Proposition 21.1](paper/sections/21-prevention.tex#L7) | No choice of insertion bit alone guarantees monotone misses, even if randomized or history dependent. Duplicating each request of `01213101401` forces six misses at size three and seven at four. |
| [Theorem 21.2](paper/sections/21-prevention.tex#L47) `th:main` | An online policy achieves the band exactly when every summary with $d\le k$ admits a matching. Assign distinct ranks in $[u_x-b,\ell_x+a]\cap[1,d]$, where $\ell_x,u_x$ are the best and worst compatible ranks. Feasibility at every size yields one inclusive family with both errors clipped at $k-1$. |
| [Lemma 21.3](paper/sections/21-prevention.tex#L88) `lem:cross` | Displacement $-b\le\sigma(x)-\pi(x)\le a$ permits at most $a$ crossings from behind and $b$ from ahead. Deleting any names preserves the displacement bounds. |
| [Lemma 21.4](paper/sections/21-prevention.tex#L97) `lem:priority` | A shared strict priority order for eviction ensures inclusion from empty. A miss at a larger capacity then forces a miss at every smaller one. |
| [Theorem 22.1](paper/sections/22-tradeoff.tex#L4) `th:h` | Revealing the first $h\ge1$ occurrences of each name and leaving blanks for later occurrences permits exact LRU for $k=1$ or $E\le2h$. Otherwise the feasible errors are exactly $a\ge A$, $b\ge B$ and $a+b\ge C$ for the thresholds below. |
| [Corollary 23.1](paper/sections/23-encoding.tex#L4) `th:cover` | For fixed full start and touched set of $d\le\min(k,E)$ names, the least number of boundary states is the number of centers needed to cover permutations under the displacement bounds. For ball volume $V$, $d!/V\le N_d(a,b)\le(d!/V)(1+\ln V)$. |

A further obstruction in §21 applies to local bit hits with no maintenance and a victim independent of the incoming name. If a just-admitted page is protected when all bits are set, inclusion between $k$ and $k+1$ is impossible for $k\ge2$. For Batch CLOCK with independent periods $E=k$, the word `12030` gives four misses at size two and five at three.

The thresholds in Theorem 22.1 are

$$
\begin{aligned}
A&=\min(k-1,\lfloor(E-1)/h\rfloor-1),\\
B&=\min(k-1,\lfloor(E-1)/(h+1)\rfloor),\\
C&=\max_{\substack{1\le p\le k-1\\(h+1)p+h\le E}}
     \bigl(p+\min(k-1,E-h(p+1))\bigr).
\end{aligned}
$$

For $k\ge E>2h$, $C=E-2h+1$. With $h\ge2$ in that range the least equal error is $\lfloor E/2\rfloor-h+1$. For $k=E=10,h=2$ the minimal pairs are $(3,4)$ and $(4,3)$. In general $C$ takes constant arithmetic work by checking the clamped floor and ceiling of $(E-h-k+1)/h$. Dense identifiers allow rank decoding in $O(E)$ time and space. Earliest-deadline matching takes $O(d\log d)$ time given the endpoints. Failure implies a witness of length at most $E\lceil k/E\rceil+E+k-1$ on at most $2k-1$ names. [Record and matching checks](../scripts/manuscript/prevention/summary_check.py)

The ball volume is the permanent of the zero-one matrix for $-b\le i-j\le a$. At $a=b=1$ it is the Fibonacci number $F_{d+1}$, saving $d\log_2((1+\sqrt5)/2)+O(\log d)$ bits over exact order.

### Policies and maintenance

Section 24 gives sharp errors for the following summaries. The matching construction may track exact recency during overflow. The one-bit rings are inclusive at all sizes and attain these errors for $E\le k$. On overflow they can lose the staleness guarantee.

| Summary and policy | Retention error | Staleness error |
|---|---|---|
| Unordered set, Batch CLOCK | $\min(k-1,E-1)$ | $\min(k-1,E-1)$ |
| First occurrences, first-touch ring | $\min(k-1,(E-2)_+)$ | $\min(k-1,\lfloor(E-1)/2\rfloor)$ |

For the local-bit lower bounds, hits only set fixed physical flags. A word probe covers up to $w$ flags and computation between probes is free.

| §25 | Result |
|---|---|
| [Theorem 25.1](paper/sections/25-maintenance.tex#L4) `th:probe` | For exact Batch CLOCK with $k\ge3,E\ge2$, a full-cache batch $z^E$ forces probes covering every flag except possibly that of $z$. Arbitrarily long hit runs force $\lceil k/w\rceil$ probes at every boundary. |
| [Theorem 25.2](paper/sections/25-maintenance.tex#L18) `th:band` | For $E\ge2$, $r=a+b+1<k$ and $q=\max(2,\lceil(r+2)/E\rceil)$, some arbitrarily long hit streams require $\lceil(k-r)/w\rceil$ probes inside every aligned group of $q$ batches. For unordered optimal errors and $k\ge4E$ this costs $\Omega(\lceil k/w\rceil)$ per batch on average. |
| [Theorem 25.3](paper/sections/25-maintenance.tex#L46) `incompat` | For $k\ge2,E\ge3k+1$ a deterministic family cannot have both $S_k\subseteq S_{2k}$ and $S_k\subseteq L_{2k-1}$ at every prefix. A single capacity can attain both unordered error bounds by closing hit segments at misses and boundaries. |
| [Proposition 25.4](paper/sections/25-maintenance.tex#L113) `index` | Allow an extra $s$-bit word, $s\le w$. From clear flags with up to $d$ distinct hits, eager recovery in $t$ probes requires $\binom{k}{d}\le2^s\sum_{i=0}^d\binom{tw}{i}$. Group coding costs $O(d+(k/w)2^{-s/d})$. For $k2^{-s/d}\ge4dw$ the optimum is $\Theta((k/w)2^{-s/d})$. |

For explicit links some batches force $d-1$ changes when $d\ge3$. With stable indices and fixed-width keys a packed sweep costs $O(\lceil k/w\rceil+d)$ for $d$ marked residents. Over $n$ requests and $P$ boundaries the replacement work is $O(n+P\lceil k/w\rceil)$. A first-touch implementation can relink on hits and reset in worst-case constant time when a frame index fits in half a word. [Implementations](../scripts/manuscript/prevention/) · [Verification](../scripts/manuscript/prevention/verify.cpp)

### Serial policy replay

Section 26 compares the policies on ARC traces without overflow. Applying the band before each request gives $G^{\mathrm{LRU}}_{k+b}\le G_k\le G^{\mathrm{LRU}}_{k-a}$. Disagreements with LRU can occur only at reuse ranks $k-a<r\le k+b$. The replay checks this condition and inclusion.

| Period | Packed boundary time / full scan | Packed total / full scan | Packed total / clear CLOCK | Packed net misses vs LRU | First-touch net misses vs LRU |
|---|---:|---:|---:|---:|---:|
| 256 | 0.213 | 0.628 | 1.212 | −13,166 | +437 |
| 4,096 | 0.938 | 0.975 | 0.978 | −82,065 | +7,333 |

The time ratios are medians of paired ratios. Miss differences pool the tested configurations. At period 256, median boundary p99 fell from 106.880 to 29.594 microseconds with packing. The first-touch bitmap and barrier had median total time ratios of 1.045 and 1.105 against clear CLOCK. Their corresponding boundary p99 values were 0.130 and 0.040 microseconds. The harness excludes page I/O and contention. It does not time general first-$h$ decoding for $h>1$.

[Measurements](../scripts/manuscript/prevention/results.csv) · [Decision counts](../scripts/manuscript/prevention/evidence/decisions.csv) · [Summary program](../scripts/manuscript/prevention/report.py)

## Open questions

These are the problems posed in §27 of the manuscript.

| §27 | Problem |
|---|---|
| [Question 4](paper/sections/27-questions.tex#L6) | Does the adjacent value minus $m-1$ tend to zero, unrestricted and on $m+2$ names? |
| [Question 5](paper/sections/27-questions.tex#L16) | Is $m+3$ always enough for the unrestricted adjacent ratio? Does $m+2$ fail infinitely often? |
| [Question 6](paper/sections/27-questions.tex#L25) | Does the threshold for permanent equality with $M/d$, divided by $m$, converge? Does equality persist once reached? |
| [Question 7](paper/sections/27-questions.tex#L36) | What are the missing finite-budget residues and how large can the period of first differences be? |
| [Question 8](paper/sections/27-questions.tex#L48) | Can exact ratios be computed in polynomial time? Are polynomially short optimal cycles sufficient and efficiently optimizable? |
| [Question 9](paper/sections/27-questions.tex#L56) | Can a finite path strictly outperform every reachable cycle when $A_N>1$? |
| [Question 10](paper/sections/27-questions.tex#L63) | Which larger alphabets support recurrent use of all names under optimal FIFO? Does one persistent page suffice for large odd adjacent CLOCK optima? |
| [Question 11](paper/sections/27-questions.tex#L74) | Is the marked adjacent ratio always $m/2$ for $m\ge2$? When does saturation attain $M/d$ for $d>C$, and which pairs win at intermediate credits? |
| [Question 12](paper/sections/27-questions.tex#L86) | Can the eventual price slope and branch complexity be determined directly? How do overlap and synchronization affect service bounds? |
| [Question 13](paper/sections/27-questions.tex#L97) | Where does the overflow obstruction begin for capacity doubling and for adjacent capacities? |
| [Question 14](paper/sections/27-questions.tex#L106) | How much maintenance is necessary with an auxiliary summary when reconstruction may be deferred? |
| [Question 15](paper/sections/27-questions.tex#L116) | Can asymmetric permutation covers achieve the volume bound within $O(\log d)$ bits with polynomial-time encoding and decoding and no exponential advice? |
