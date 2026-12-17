# A one-bit CLOCK ring with monotone misses

See the [maintenance extension](maintenance/README.md) for a packed implementation of this same policy, a scan lower bound and a separate first-touch variant with constant reset time. The [expanded literature audit](maintenance/novelty.md) covers ScaleStore and Batch-LRU.

**Batch CLOCK** uses one reference bit per page, an existing circular CLOCK list and a hand. A hit sets one local bit. No hit changes the list or advances the hand. We change when the bits are cleared and how equal priorities are resolved. The result is a fully associative demand policy with no Bélády anomaly under a common request schedule. We also give sharp bounds on its difference from LRU.

There is a price. A periodic sweep needs a stable page order, and the scheduling of that sweep must agree across cache sizes. A cache with an ordered page directory and external batches can reuse both. A bare physical frame ring has neither facility in general. The implementation matches the conventional policy metadata and asymptotic work under the stated conditions. The memory traffic, tail latency and synchronization costs can differ.

[Related work](literature.md) covers prior stack algorithms, sampled recency and CLOCK variants. The common-priority proof principle is classical. These are research drafts without a publication priority claim.

## 1. Model and rule

Start empty with unit pages, a fixed positive capacity $k$, serial demand requests, mandatory admission and all residents eligible. Misses fill free slots first. A full miss replaces exactly one resident. There are no prefetches, invalidations, bypasses or background evictions. Never couple executions by sharing actual cache state.

Choose a total order on page identifiers, such as increasing block number or a fixed bijection of that number. Use the **same order and batch boundaries** at every capacity. One implementation ends a batch every $E$ logical requests. The proof also allows irregular externally supplied boundaries. A timer driven by actual execution speed does not in general meet this condition.

The following is the **specification**. On a full miss evict the resident minimizing

$$
(\text{batch of its last request},\ \text{page key}).
$$

The incoming page is outside the candidate set. When every resident was touched this batch, the smallest resident key goes. Admission and every hit count as a touch. We never store a batch number in a page.

### One-bit implementation

See `RingTree<true>` in [ordered.h](ordered.h), labeled `relink` in the evidence. The list starts at the hand and ends just before it.

1. **Hit.** Set the resident's bit and return.
2. **Miss.** If full, advance over set bits without clearing. Evict the first clear page. If a whole circuit finds no clear bit, evict the minimum directory key and remember saturation using the end sentinel for the hand. In saturation each further miss evicts the current minimum key. Insert the requested page at the tail with its bit set.
3. **Batch boundary.** Visit residents in increasing key order using the existing directory. For each marked resident unlink it, append it at the tail and clear its bit. Preserve the relative order of all untouched pages. In saturation the whole ring is marked, so any initial head works. Resume from the head of the resulting list.

If a marked page has a second chance it keeps that protection through the current batch while any clear page remains. The all-marked case needs the explicit tie rule. Breaking the tie by local frame position invalidates the argument.

**Why this implements the specification.** At the start of a batch the list is sorted by the two components of the specification. During a batch the subsequence of clear pages remains in that order. Skipping marks never jumps over a clear candidate. Hits remove entries from this subsequence and every admission is marked. If the subsequence empties, all subsequent residents have equal first component. At the boundary the untouched subsequence stays in order and the marked class becomes a sorted suffix. This restores the induction hypothesis. The choice of head during saturation is irrelevant to the next sort.

**Simplification.** `OrderedClock` in the same file dispenses with ring links. Its eviction priority is just (touched this batch, key), ordered false before true. Clear all bits and rewind the directory iterator at each boundary. A full miss advances the iterator past marked entries and removes the first clear one. An insertion before the cursor is marked so no rewind is needed. At end, evict the current minimum key. This variant has the same monotonicity theorem but loses the older recency classes and the LRU comparison below.

## 2. No capacity anomaly

**Theorem.** For either policy separately, every finite word $w$ and every $1\le m<M$ satisfy

$$
S_m(w)\subseteq S_M(w),\qquad G_M(w)\le G_m(w),\qquad A(m,M)=1,
$$

where $S$ denotes residents after the prefix, $G$ counts misses from empty and $A$ is the supremum of the miss ratio over nonempty words. The same result holds for any deterministic tie order shared by all capacities within each last-access batch, provided the implementation realizes that priority.

**Proof.** Give every previously requested key its conceptual last-access batch, including evicted keys. This depends only on the input. A resident's last request was at or after its latest admission. Thus any two caches agree on the priorities of shared residents, even after a small miss that was a large hit.

Induct on requests. A small hit is a large hit by inclusion. If only the smaller cache misses, it adds a page already present in the larger cache. If both miss and the larger cache has room, it retains every old page. Otherwise both are full, since occupancy is the minimum of capacity and the number of distinct requests seen. If the larger victim belongs to the smaller set, its unique minimum priority makes it the smaller victim too. If it does not, the larger cache keeps all old smaller residents. Both admit the request. Boundaries change no residents. This proves inclusion after every prefix, hence pointwise inclusion of the miss events in the reverse direction. A single request attains ratio one. □

**Five-request negative control.** With increasing integer keys, use $w=(1,2,0,3,0)$. Independently setting $E=k$ gives four misses at capacity two and five at capacity three for both implementations. At the fourth request the smaller cache protects page 0, while the larger one just started a batch and evicts 0. Pick one batch length for the whole comparison. The guarantee concerns executions starting empty, not an arbitrary live resize.

## 3. How far can Batch CLOCK move from LRU?

Let $L_j(w)$ denote the $j$ most recently used distinct pages, or all pages if fewer were seen. Write $B_k$ for the ring policy. Suppose each batch has at most $E$ requests. Then

$$
L_{\max(1,k-E+1)}(w)\subseteq B_k(w)\subseteq L_{k+E-1}(w).
$$

The bound also holds if the cap is on **distinct** pages per batch. The latest request is always present. The two nontrivial offsets are sharp for $1\le E\le k$.

**Left inclusion.** If $x$ is evicted after its last request, the other $k-1$ residents at eviction and the incoming page give $k$ distinct other pages. Every one was accessed in the last batch of $x$ or later. At most $E-1$ of them can have their last such access before the last request to $x$, since that requires a tie in its batch. Hence at least $k-E+1$ distinct others have been requested since $x$. Its current LRU rank is at least $k-E+2$.

**Right inclusion.** While $x$ remains resident after its last request, no page accessed in a strictly later batch can be evicted before $x$. There are at most $k-1$ such distinct others. At most $E-1$ additional pages follow $x$ in its own batch. The rank is therefore at most $k+E-1$.

**Sharpness.** Use successive batches of length $E$ and distinct requests. To miss rank $k-E+2$, put the smallest key $x$ last in the first batch and stop after $k+1$ requests. It loses the tie on the first eviction. To keep rank $k+E-1$, put the largest key $x$ first and stop after $k+E-1$ requests. The $E-1$ evictions remove the other first-batch pages. The examples work also at $E=1$, when the policy is LRU.

**Practical consequence.** For $E\le k$ a reference can disagree with LRU of size $k$ only if the number of distinct intervening keys since its prior request lies in $[k-E+1,k+E-2]$. Cold requests always miss. An existing reuse-distance histogram thus bounds the total number of possible disagreements. Equivalently,

$$
G^{\rm LRU}_{k+E-1}(w)\le G^B_k(w)\le G^{\rm LRU}_{\max(1,k-E+1)}(w).
$$

For a capacity band $K\le k\le 2K$, choosing the same $E=\lceil K/2\rceil$ keeps the batch sweep below or at four visits per request on average and the two LRU offsets below $K/2$. This is a deterministic tradeoff. The best period for a particular workload needs measurement.

## 4. Cost and limits

| Operation | Conventional CLOCK-0 | Batch CLOCK |
|---|---|---|
| Incremental resident metadata on a linked ring | One bit | One bit |
| Hand | One cursor | One cursor with end sentinel |
| Hit after lookup | Set one bit | Set one bit |
| Admission | Clear bit | Set bit |
| Worst full miss | Up to a circuit and a victim visit | Up to a circuit and a victim visit |
| Between requests | None required | One ordered pass per boundary, up to $k$ relinks |
| Replacement work per request, amortized | $O(1)$ | $O(1+k/E)$ for fixed spacing $E$ |

For $N$ requests and $F$ misses the ring uses at most $F+2N$ victim and skip visits. Before saturation, a marked node is passed at most once until the final unsuccessful circuit. A previously passed mark is behind all remaining clear nodes, and newly appended nodes are marked. The last circuit may count each marked node once more. Each distinct marked node per batch can be charged to a request. The directory-only implementation needs at most $F+N$ such visits. Boundaries add at most $k\lfloor (N-1)/E\rfloor$ directory visits, with one constant-time unlink and append per marked node in the ring version. Directory lookup and insertion costs apply to all policies equally in the model. A conventional ordered tree has $O(\log k)$ lookup and insertion and linear total time for a traversal. Keep minimum-key access constant-time, as in the prototype.

A common external boundary signal needs no policy counter. Generating it locally requires a request counter modulo $E$, a shared write on the hit path in the straightforward implementation. Packing that counter into an existing word does not eliminate the write. Running the sweep inline can stall a request for $O(k)$ work even when it hits. If $E$ is fixed and $k$ grows without bound, sweeps no longer have a constant uniform amortized bound. Bounded $k/E$ is required for this implementation's cost claim. Correctness holds for all $k/E$.

A directory traversable in common order is a substantive assumption. An ordinary capacity-dependent hash iteration order is insufficient. On a bare frame array, adding an ordered tree just for this purpose would change the cost model. See [other designs and limitations](alternatives.md) for bounded-cost rank rotations, a fixed-word array variant and a conflict-prone partitioned alternative.

## 5. What cannot be repaired by changing admission?

**Any adaptive insertion bit fails on ordinary CLOCK.** Keep a rotating hand, the standard clear-on-pass sweep and local mark-on-hit. Duplicate every request in

```text
0 1 2 1 3 1 0 1 4 0 1
```

Within each pair the second request is a hit and marks the page, whatever bit was chosen on a miss. At pair boundaries this exactly simulates ordinary marked-insertion CLOCK on the undoubled word. It has six misses at three slots and seven at four. The obstruction covers capacity-dependent, history-dependent and randomized admission bits path by path.

**A broader obstruction for inclusion.** Suppose a deterministic lazy policy has no maintenance. Hits only set the requested resident's bit. On a full miss the victim is independent of the incoming nonresident key. Finally, if all bits are set after an admission followed solely by hits, the next full miss never evicts that just-admitted page at capacity $k\ge2$. These assumptions preclude inclusion between $k$ and $k+1$.

Fill both caches on $k+1$ distinct pages and request all those pages again. The larger cache is full and fully marked. Its state is frozen on further references within that set. Let $v$ be its next victim. If $v$ is in the smaller cache, inclusion on a hypothetical fresh joint miss forces the smaller victim to be $v$. Instead request the one member missing from the smaller cache. By victim independence the smaller cache evicts $v$. If $v$ was already absent this step is unnecessary. Now request $v$ and touch every current smaller resident. The larger state is still frozen. The smaller cache just admitted $v$ and all its bits are set. A fresh joint miss requires it to evict $v$, contradicting the last condition. □

This second result concerns inclusion. It does not rule out every conceivable policy that merely guarantees total miss monotonicity. Batch CLOCK allows the most recent admission to lose an all-marked tie and has explicit maintenance.

## 6. Evidence

See [replay and reproduction](experiments.md) for the complete comparison, inputs and limits. [test_ordered.cpp](test_ordered.cpp) checks the two one-bit implementations against independent timestamp-based oracles, inclusion after each prefix, the LRU bounds and their sharpness, and the mismatch example. [test.cpp](test.cpp) checks the other designs and insertion counterexample. The proofs above cover arbitrary words and capacities.
