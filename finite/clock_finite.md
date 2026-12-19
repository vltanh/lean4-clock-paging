# Exact finite formulas for CLOCK miss ratios

**How many more misses can a larger cache incur on the same requests?** For one-bit CLOCK with clear insertion, we reduce the supremum over arbitrary words and alphabets to a finite matrix expression. The matrix also gives the exact maximum at each prescribed small-cache miss count. Its dimension can grow very quickly. An elementary formula in the capacities alone remains unknown here.

## Model and results

Both rings start empty and process the same finite word of unit pages. A hit sets the reference bit. A miss installs the requested page with the bit clear. Empty slots fill in order. At capacity the hand clears and passes marked slots, replaces the first clear slot and advances. Every slot is eligible. There is no bypass, prefetch or concurrency. Write $G_k(w)$ for misses at capacity $k$. Fix $1\leq m<M$ and put

$$F(j)=\max_{G_m(w)=j}G_M(w),\qquad A(m,M)=\sup_{j\geq1}\frac{F(j)}{j}.$$

**Theorem 1.** Construct the matrix $R$ of order $H$ in Sections 1–3. Use max-plus powers, so each entry of the $k$th power is the greatest weight of a walk of length $k$ with the indicated endpoints. Then

$$A(m,M)=\max_{1\leq k\leq H}\frac{1}{k}\max_{1\leq i\leq H}(R^{\otimes k})_{ii}.$$

Equivalently, put $B_{ij}(x)=x^{R_{ij}}$ on existing edges and zero elsewhere. For the ordinary determinant $D(x,y)=\det(I-yB(x))$, the answer is the largest $\deg_x([y^k]D)/k$ over nonzero coefficients with $1\leq k\leq H$. Both formulas include any finite trace that might outperform all repeatable behavior.

**Theorem 2.** Section 4 gives a power formula for $F(j)$ and a finite list of arithmetic progressions whose upper envelope is exactly $F(j)$ for large $j$. Sections 5–8 give hand proofs for the first two budgets where an excess can occur.

$$F(M+1)=M+1+\min(m-1,M-m).$$

At $M+2$ small misses the excess is $m-1$, except that it is $m-2$ for $M=m+1$ and $m\geq 3$.

**Computed result.** $A(6,7)=31/6$. The denominator six rules out a general rule in which the best round always costs $M-m+1$ small misses. Section 9 gives an integer upper certificate method and a repeating lower witness. These are worst-case counts for the stated algorithm.
---
# 1   From page names to a finite matrix

List each ring in order from its hand, so an insertion always goes to the end. With just $m$ distinct pages, the two caches have the same order on occupied slots. Before the $m$th distinct page, hits can be postponed until immediately after this fill. No eviction has yet occurred and both rings mark the same page. For $j<m$, necessarily $F(j)=j$.

## Which states to keep

For all larger budgets begin at state $s$ just after $m$ distinct requests with no hits. Both rings have paid $m$ misses and all bits are clear. In the large ring put the $M-m$ vacancies first. Keep this state and every state just after a subsequent small miss, before later hits. In each such state record the small bits and, for each large slot, either vacancy or its bit and the matching small position if present. Otherwise label that slot private. Private slots contain distinct names.

These records determine the pair up to simultaneous renaming. A request selects a small slot, a private large slot or one page in neither ring. Every choice is realizable. Both caches contain the most recent request, so a universe of $m+M$ names always leaves a spare. A return to the same record can therefore be iterated, relabeling requests each time.

Let $N$ be the number of reachable retained states. For $\ell$ occupied large slots, the new small tail is clear. In the large ring it is either clear at the tail or marked at any of the $\ell$ occupied slots. Match any $a$ of the remaining small positions injectively into the other occupied large slots. With $(z)_a=z(z-1)\cdots(z-a+1)$ this gives

$$N\leq\sum_{\ell=m}^{M} 2^{m+\ell-2}(\ell+1)\sum_{a=0}^{m-1}\binom{m-1}{a}(\ell-1)_a.$$

## Define the transfer

From a retained state $u$ consider a string of small hits, omitting requests that change nothing. Write $f_u$ for the maximum number of large misses such a string can earn before stopping. Alternatively follow it by exactly one small miss, reaching $v$. Write $T_{uv}$ for the maximum number of large misses including that final request. Use $-\infty$ if impossible.

Section 2 shows that at most $6m$ small hits need be considered per transfer. Thus starting with $s$ and adjoining all these destinations terminates with a completely specified matrix. The bound above can also be used as a fixed iteration limit.
---
# 2   A uniform bound between small misses

**Lemma.** From any retained state, a string of small hits causes at most $2m-2$ large misses. After deletion of hits that leave both rings unchanged, it has length at most $6m$. In particular, $f_u\leq 2m-2$ and every finite $T_{uv}$ lies between zero and $2m-1$.

## Count replacements

Fix the unchanged small membership $S$ and let $g$ of its pages initially be missing from the large ring. If $g=0$ there are no large misses. Otherwise the large ring is full, since no page could have left a partly filled ring. Call large slots holding pages of $S$ common. A private slot can become common at most once, and a common slot stays common.

The number of missing pages drops by one exactly on replacing a private page. Thus at most $g$ private slots can be replaced. No private page receives a hit while private. After two complete turns each initial private slot would have been replaced, since the first visit at least clears it. Initially there are $M-m+g>g$ such slots. Hence the entire string uses fewer than two full turns of inspections, with at most two visits per slot.

There are $m-g$ initially common slots. Their contribution to common replacements is at most $2(m-g)-1$. Indeed, the last small insertion belongs to both rings. On a large hit it was marked, so its first inspection cannot replace it. On a joint miss its slot is last in hand order and a second visit would require two complete turns. This also covers state $s$.

Of the private slots converted to common, at most $g-1$ can later suffer a common replacement. If the $g$th conversion occurs, no more misses are possible. Each earlier conversion leaves at most one more inspection of that slot. Consequently the total number of large misses is at most

$$g+[2(m-g)-1]+(g-1)=2m-2.$$

## Bound the common hits too

The small bits can rise at most $m$ times since the small hand never moves. On the large side at most $m$ slots are ever common. Each can be marked at most three times, once when initially common or converted and once more after each of at most two inspections. Hits to both rings that change something therefore number at most $4m$. Adding the large misses gives the asserted length bound.

In particular, the graph of single requests at zero small cost is acyclic after removal of idle hits. This lets the implementation evaluate transfers by a single pass in reverse topological order, without materializing a dense matrix.
---
# 3   Closing a trace without losing startup costs

In max-plus multiplication, add the weights of consecutive edges and maximize over alternatives. Thus $(T^{\otimes k})_{uv}$ is the largest reward for $k$ paid transitions from $u$ to $v$. The identity has diagonal zero and other entries $-\infty$. Parallel edges can always be combined by maximum.

## Construct R

Start with $T$. From every state $u$ add a return route to $s$ with exactly $m$ edges, of weights $f_u+1,1,\ldots,1$. All routes share the final $m-1$ edges, using $m-1$ new vertices. For $m=1$ the route is a single edge. The resulting matrix $R$ has order $H=N+m-1$. The return route accounts for a final string of small hits and the compulsory costs of starting empty.

**Proof of Theorem 1.** A word with $j\geq m$ small misses splits into the initial fills, $j-m$ transfers and a final string of small hits. The corresponding closed walk in $R$ has length $j$ and reward at least the word's large cost. Shorter words have ratio one, available from the immediate return at $s$.

Conversely, any simple cycle using a return route passes through $s$ and yields an actual word of precisely that ratio. Any cycle avoiding the routes lies in $T$. Reach it from $s$ and repeat it with compatible renamings. The ratio tends to its mean. Every closed walk decomposes into simple cycles, so its mean is a weighted average of their means. A simple cycle uses at most $H$ edges. This proves the finite diagonal formula, and the reduced denominator of $A$ is at most $H$.

A finite nonempty word attains $A$ precisely when a maximizing simple cycle using a return route exists. For necessity, decompose a maximizing closed walk and follow the cycle containing a return edge. All pieces must have the same mean.

## Why the ordinary determinant works

Expanding $D$ gives a sum over vertex-disjoint collections of directed cycles, with sign $(-1)$ per cycle, $y$ recording total length and $x$ total reward. No contributing monomial has reward divided by length above $A$. Choose a shortest maximizing simple cycle, of length $k$. A collection with length $k$ and weight $kA$ must consist of exactly one such cycle. Otherwise each component would also maximize and be shorter. All these contributions have negative sign, so this coefficient cannot cancel. The ordinary degree formula follows.
---
# 4   A formula for every finite miss budget

Put $W_i=T^{\otimes i}$ and $k=j-m$. For $j\geq m$ the definition of the transfer immediately gives

$$F(j)=m+\max_v\left((W_k)_{sv}+f_v\right).$$

This already answers a single budget by matrix powering. The following alternative needs only the powers through $N^2$ regardless of how large $j$ becomes.

## A bounded list of progressions

When $k\geq N$, choose $v$ and $1\leq p\leq N$ with $(W_p)_{vv}$ finite. Choose integers $0\leq a,b<Np$ such that $a+b\leq k$ and $p$ divides $k-a-b$. Maximize the following expression over these finite choices, ignoring impossible paths.

$$m+(W_a)_{sv}+\frac{k-a-b}{p}(W_p)_{vv}+\max_u\left((W_b)_{vu}+f_u\right).$$

**Claim.** This maximum equals $F(j)$. Every term is achieved by going to $v$, repeating a length-$p$ closed walk there and appending a suffix, so no term is too large.

For the converse choose an optimal walk of length $k$ from $s$, with the final reward included. It visits a cycle. Among all simple cycles meeting at least one vertex of this walk, choose one of maximum mean, with length $p$. Split the walk at a vertex $v$ it shares with this cycle.

Whenever either part has at least $Np$ edges, two of its positions have the same vertex and the same index modulo $p$. Remove the intervening closed walk. Each simple cycle removed has mean at most the chosen mean since its vertices belong to the original walk. Each removal saves a multiple of $p$ edges. Repeat to obtain the bounds on $a$ and $b$. Restoring the removed length by repeating the chosen cycle at $v$ cannot decrease the weight. This proves the claim.

## Consequence for large budgets

The list is finite for fixed capacities. Along each residue modulo the least common multiple of $1,\ldots,N$, each eventually available term is affine. A cycle of maximum mean in $T$ contributes on every residue, since one can reach it, repeat it and traverse a final partial turn of any required length. Thus for some period $P$ dividing that least common multiple, eventually $F(j+P)=F(j)+P\lambda$, where $\lambda$ is the maximum cycle mean of $T$. The return routes in Theorem 1 also protect against any larger transient ratio.
---
# 5   The first budget that can show an excess

For $j\leq M$, $F(j)=j$. There are at most $j$ distinct pages and a word of $j$ distinct pages attains the bound. At the very next budget we have an elementary result for all pairs.

$$F(M+1)=M+1+\min(m-1,M-m).$$

## Upper bound

If there are at most $M$ names the claim is immediate. Otherwise exactly $M+1$ names occur and every small miss is compulsory. No small victim can ever be requested again. Number pages $1,\ldots,M+1$ in order of first occurrence.

Consider the first small replacement, which occurs on page $m+1$. If there is a clear slot among the initial $m$ residents, let its first clear page be $i$. Earlier pages are marked in both caches. Page $i$ is evicted from the small ring and will never be touched again. It stays clear in the large ring. Thus the first large replacement evicts $i$, and there is no possible extra large miss.

Otherwise all $m$ bits were set. The first small victim is page 1. The first $m$ large slots remain marked until the large hand starts scanning. Page 1 is permanently absent from the small cache. While handling the first large replacement and any subsequent large misses, the hand must pass those $m$ slots and clear them. Once it reaches page 1 again, it must evict it, if the search continues that far. No further large miss is possible after this eviction.

Every extra large miss must therefore come from an earlier eviction of a small survivor among positions $m+1,\ldots,M$. These positions are visited at most once before the hand returns to page 1. There are at most $M-m$ of them, and at most $m-1$ small survivors other than the last compulsory insertion.

## Matching word

Request $1,\ldots,m$ and then the next $d=M-m+1$ pages in order. Before each of the first $1+\max(0,d-m)$ introductions, touch every current small resident. Those small misses clear a whole turn and replace the head. At most $m-1$ subsequent introductions remain, so victims continue in arrival order.

Just before the first large replacement the marked prefix has length $\max(m,d)$. All the remaining pages through $M$ are clear and survive in the small ring, which now contains $d+1,\ldots,M+1$ after the last small admission. Request the clear suffix in order. Each costs a large miss and a small hit. Its length is exactly $\min(m-1,M-m)$. This includes the empty suffix when $m=1$.
---
# 6   One more small miss changes the formula

Write $h=M-m$. At the next budget there is a single exceptional family.

$$F(M+2)=M+2+(m-1)-\mathbf{1}_{\{h=1,\ m\geq 3\}}.$$

**Terminology.** A gain is a large miss on a small hit. A loss is a small miss on a large hit. The excess counts gains minus losses. Assume $m\geq 2$, since one small slot can never have a gain. We may also assume the first large replacement occurs. Number pages in order of first appearance. The first $M$ large misses fill the slots, and the next one, called $T$, introduces page $M+1$. All these misses are joint. Only one other small miss is available.

## Two observations about the large hand

Process the small cache first. Call an eviction private if its victim is outside the updated small cache. Starting just before $T$, the number of small pages missing in the large cache is bounded by the number of joint misses so far from $T$ onward, less the number of private evictions. Indeed, a joint miss adds at most one missing page, a gain repairs one and may displace one, and a loss cannot increase the count. A private eviction saves one displacement. Thus after two private evictions the process can earn no more gains. If there is a loss anywhere, even one private eviction ends all gains.

Write $y$ for the slot replaced at $T$. If it is the first clear slot, then every earlier slot is cleared by the scan. When all small misses are joint and $y\leq m$ in that case, page $y$ was the first small victim and has never been requested since, so this eviction is private. If instead every slot was marked, $T$ clears a full turn and replaces slot 1.

## If there is a loss

A private eviction at $T$ settles this case. Otherwise we claim the hand cannot revisit slot $y$ for another replacement. After a full turn every other slot is clear, and at least one of them is permanently private. In the other case the first two small victims are distinct pages from $1,\ldots,m+1$. Neither can be $y$ since it is clear and common at $T$. Both precede $y$. This is automatic for $y>m$, and for $y\leq m$ the small hand could never have passed the untouched clear page $y$. At most one can return via the loss. Thus at least one slot before $y$ is now clear and permanently private. Reaching it ends the gains.

Each gain must therefore come from a distinct original large slot. At most $m-1$ old pages belong to the small cache just after $T$. If the loss comes later, the page it brings back is marked by that request and cannot be evicted before the stopping slot. Hence there are at most $m-1$ gains and the excess is at most $m-2$.
---
# 7   When all small misses are joint

There is exactly one further joint miss $U$ after $T$. Let $b$ be the second small victim. Every private resident stays untouched until its large eviction. We first bound the gains by $m-1$.

**If $T$ evicts a common page,** all first $m$ slots were marked at $T$, the first small victim was 1, and $y>m$. Indeed, a full marked turn would replace the private page 1. Now $2\leq b\leq m+1$ and $b<y$, since $y$ is common. The clear private slots 1 and $b$ stop the hand before it can revisit $y$. Every gain must come from a distinct one of the $m-1$ old pages still in the small cache at $T$.

**If $T$ evicts a private page,** no gain occurs until $U$. We show that just after $T$ there is either a clear private slot or a marked private slot at the head. Either suffices. A clear private slot will stop the hand on its first visit. A marked private head will stop it on its second visit. In either case no page installed from $U$ onward can be evicted again, so at most the $m-1$ survivors at $U$ can give gains.

For a full marked turn at $T$, slot $b$ is clear. For a first clear $y>m$, slot 1 is clear and private. Otherwise write $i=y\leq m$. The first small victim was $i$, and the small hand then saw

$$i+1,\ldots,m,\quad 1,\ldots,i-1,\quad m+1.$$

If $b<i$, slot $b$ is cleared by $T$. If $b>i$ and the second small replacement found a clear bit on its first pass, $b$ is also clear in the large ring. This is because its bit was never cleared in the small ring before that pass. Otherwise the whole small ring was marked and $b$ was the head, either $i+1$ or 1. This proves the claim.

## Why adjacent capacities lose one gain

Suppose $M=m+1$ and $m\geq3$. In the common case $y=M$. Before hitting the two private slots the only possible sources of gains are $M$ and $2,\ldots,b-1$. To get $m-1$ gains requires $b=m$. Then the small order just after $T$ is $M,2,\ldots,m-1,M+1$, all clear. To gain page $M$, it must be touched before $U$, else $U$ evicts it. Then $U$ either evicts page 2 or page 2 has been marked again since $T$. Both prevent a gain on 2, since the hand cannot get past page 1 before $U$.
---
# 8   The exceptional case and sharpness

Continue with $M=m+1$, $m\geq3$, now assuming $T$ evicts a private page. The only possible sources of gains are the common slots that the large hand can evict from $U$ until its next private eviction. We rule out $m-1$ gains.

**Full marked turn at $T$.** Here $b\leq m$, since page $M$ was marked after admission and cannot be the victim of the second small replacement. The clear private page $b$ stops the hand, leaving only pages $2,\ldots,b-1$ available. For a first clear $y=M$ instead, page 1 stops the hand immediately.

**First clear $i=y\leq m$.** Refer to the displayed small order in Section 7. If $b>i$ and was taken clear, then all pages $i+1,\ldots,b-1$ are marked in the large cache and $b$ stops the scan. If $b<i$, the pages $i+1,\ldots,m$ were passed by the second small scan and are marked in the large cache. Only page $M$ and $1,\ldots,b-1$ can yield gains. Equality requires $i=m$ and $b=m-1$. In that case, to gain page $M$ it must be clear, and the small order after $T$ is $M,1,\ldots,m-2,M+1$. Its head would be evicted at $U$ unless touched first, which would also prevent its gain.

In the remaining case $i<m$ and the second small scan cleared a full turn. The large order starts with marked pages $i+1,\ldots,M$, the first of which is private. Only pages $1,\ldots,i-1,M+1$ can yield gains. Equality requires $i=m-1$. The small order after $T$ then starts with clear page 1, which again cannot yield a gain. This proves the upper bound.

## Words attaining the bound

For $h\geq m-1$, append one fresh request to Section 5. Otherwise start with two passes over $1,\ldots,m$ followed by page $m+1$.

**For $h=1$**, touch $2,\ldots,m-1,m+1$, then request 1, evicting $m$ in the small ring. Touch all small residents and request $M+1$. This evicts $m+1$ in the small ring and 1 in the large ring. Request $1,\ldots,m-1$ in order for $m-1$ gains against one loss.

**For $2\leq h<m-1$**, set $b=m-h+1$. Touch $2,\ldots,b-1$, introduce $m+2,\ldots,M$, then touch $2,\ldots,b-1$ again. The introductions evict $b,\ldots,m-1$ in the small ring. Request $M+1$, evicting $m$ and $m+1$ in the respective rings. Request $m+1,\ldots,M$ for $h$ gains ending with the eviction of 1. Now $M+2$ evicts $M+1$ and 2 respectively. Request $2,\ldots,b-1$ for the remaining $b-2$ gains.
---
# 9   The six-to-seven factor is 31/6

A direct calculation gives an example where the optimal denominator is larger than the capacity gap plus one. We use a short repeating construction for the lower bound and an exhaustive, integer-only certificate for the upper bound.

## A witness in hand-relative coordinates

First request $0,1,2,3,4,5$. After that, codes 0 through 5 refer to small positions numbered from the hand. Codes 6 through 12 refer to large positions 0 through 6, used only when private. Code 13 requests a page absent from both. Recompute the meaning of each code after every request.

**Preparation, 24 codes**

2 1 0 13 9 10 2 1 0 11 12 5 4 3 2 1 13 0 1 1 0 13 9 13

**Repeated block, 38 codes.** Read both lines as one block.

0 1 2 3 5 0 0 1 1 4 13 13 0 1 3 2 4 5 0
0 1 1 13 13 1 0 2 3 4 5 1 0 0 2 2 13 0 13

After preparation the small order is $A,B,C,D,E,F$ with all bits clear. The large order is $B,C,E,P,Q,D,F$, where $P,Q$ are private and just $E,P,Q$ are marked. The repeated block restores this state up to renaming. The cold totals after $t$ repetitions are $15+6t$ small misses and $12+31t$ large misses. Thus the limiting ratio is $31/6$.

## Certifying the upper bound

Use the single-request graph, omitting idle common hits. On an edge $e$ let $a_e,b_e$ be the two miss indicators in small, large order. Assign score $c_e=6b_e-31a_e$. The program constructs a potential $V$ by starting at zero and repeatedly raising a source to the score of an edge plus the value at its target whenever this is larger. It then checks all inequalities separately.

$$V(u)\geq 0,\qquad V(u)\geq c_e+V(v)\quad(e:u\to v),\qquad V(s)=0.$$

There were 37,090,034 reachable states and 258,505,115 non-idle transitions after the compulsory prefix. Summing the inequalities bounds the score of every continuation by zero. The prefix itself has score $-150$, so no nonempty finite word attains $31/6$. This proves the exact supremum. Since 31 and 6 are coprime, any optimal repeating block must pay a multiple of six small misses. A two-miss block cannot suffice.
---
# 10   Exact values for every miss budget

A short recurrence can replace a very large matrix for particular pairs. Put $k=j-m$ for $j\geq m$, and let $E(k)=F(m+k)-(m+k)$ denote the excess. For $j<m$ the answer remains $j$.

## Six and seven slots

The seven initial excesses from $k=0$ through $6$ are $0,0,1,4,5,10,12$. For $k=7+6q+r$ with $q\geq 0$ and $0\leq r<6$, use zero-based indexing to obtain

$$E(7+6q+r)=25q+(18,21,26,29,35,38)_r.$$

Thus $F(13)=31$ and $F(j+6)=F(j)+31$ for every $j\geq13$. This starting point is sharp since $F(12)=24$ and $F(18)=56$. At a million small misses the exact maximum is 5,166,629.

## Five and six slots

Here the nine initial excesses from $k=0$ through $8$ are $0,0,1,3,4,8,9,13,14$. For $q\geq0$ and $0\leq r<2$,

$$E(9+2q+r)=7q+(18,20)_r.$$

In particular, $F(j+2)=F(j)+9$ for $j\geq14$, yielding $A(5,6)=9/2$ after checking the initial ratios.

## Why the recurrences hold indefinitely

Define $v_0=f$ and $v_{k+1}=T\otimes v_k$. Then $E(k)=v_k(s)-k$. The implementation computes these vectors using the single-request graph. At each layer it visits destinations of small hits before their sources. Edges with a small miss read the previous layer, or are disallowed at zero budget. Stopping early is harmless since any unused budget can be spent on fresh joint misses.

If $v_{t+p}=v_t+g$ at **every retained state**, adding the same constant to each alternative preserves the maximum. Induction gives the translation at every later layer. For six and seven slots the calculation verified $v_{23}=v_{17}+31$ at all 14,324,811 retained states. The initial values also verify the scalar recurrence back to $k=7$. For five and six slots it verified $v_{12}=v_{10}+9$ at all 489,716 states. The scalar check extends this back to $k=9$.

On each eventual residue the ratio is a quotient of affine functions, hence monotone or constant. Its supremum comes from the first value or the limit $g/p$. This gives a second calculation of the two amplification factors using the same state generator.
---
# 11   Verification and scope

## Selected exact results

The table shows the number of single-request states after the compulsory fills, retained states $N$, and verified vector translation $(t,p,g)$ in Section 10. The order of the reset matrix is $N+m-1$. The scalar recurrence at the initial state may start earlier.

| Pair | Ratio | All states | Retained states | (t, p, g) |
| --- | --- | --- | --- | --- |
| 2 to 3 | 3/2 | 103 | 51 | (2, 2, 3) |
| 3 to 4 | 2 | 2,177 | 904 | (4, 2, 4) |
| 4 to 5 | 5/2 | 48,477 | 19,317 | (14, 2, 5) |
| 5 to 6 | 9/2 | 1,253,517 | 489,716 | (10, 2, 9) |
| 6 to 7 | 31/6 | 37,090,034 | 14,324,811 | (17, 6, 31) |

The research archive includes results for 18 pairs, an evaluator for arbitrary budgets in those rows, the C++ programs that regenerate the results and a smaller Python implementation of the matrix formulas. Counts exclude the initial fill path and idle self-loops. For the two largest adjacent cases the upper inequalities and the vector equalities are checked by recomputation. The logs record the outcomes and lower witnesses, without storing the full arrays.

## Checks with a separate ring simulator

An array implementation with explicit hand indices replays the lower witnesses. It also enumerates all 26,443 equality patterns through length nine for each of five small pairs, checking every observed maximum against the transfer bound. Those short words alone cannot establish an upper bound. We also checked the ordinary determinant on three pairs up to order 52 and replayed both hand constructions for all 2,080 pairs through $M=65$.

## Interpretation

Optimal cycle ratios, the cycle mean algorithm and eventual periodicity for max-plus powers are established methods [1–3]. The analysis here specializes them to clear-insertion CLOCK and tracks the costs of starting empty and stopping at any time. The explicit budget formulas and computed values have not been independently peer reviewed. Publication priority is unverified.

The general formula terminates for every pair. Its cost grows rapidly, and an elementary expression in the capacities alone remains open here. The results concern worst-case miss counts in the serial model. They give no prediction of throughput on a particular Linux workload.

1. [E. Lawler (1972). Optimal cycles in graphs.](https://digicoll.lib.berkeley.edu/nanna/record/134261/files/ERL-m-343.pdf?registerDownload=1&version=1&withWatermark=0)
2. [R. Karp (1977). A characterization of the minimum cycle mean in a digraph.](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1977/Archive/ERL-m-77-47.pdf)
3. [G. Merlet, T. Nowak and S. Sergeev (2013). Weak CSR expansions and transience bounds in max-plus algebra.](https://arxiv.org/abs/1310.2475)
