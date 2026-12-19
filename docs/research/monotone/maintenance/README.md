# Reducing the maintenance cost of Batch CLOCK

[Original model and proofs](../README.md) · [C++ implementation](cache.h) · [Tests](verify.cpp) · [Replay](replay.md) · [Prior work](novelty.md)

The [preprint on batched paging](../../batched/clock-paging.pdf) studies hit summaries. Sections 2–9 give a matching criterion for any summary, the complete tradeoff for limited hit records, and optimal inclusive families at every batch length using temporary recency information. Sections 10–11 strengthen the probe bounds, with tests in [verify.py](../../batched/verify.py).

The [optimal-offset theorem](#4-optimal-lru-offsets-for-two-models-of-hit-information) shows exactly which worst-case LRU guarantees are possible under two restrictions on hit information. The [probe lower bound](#2-why-an-exact-bit-only-implementation-still-has-to-look) explains the cost of fixed local flags.

| Requirement | Implementation | Worst boundary work | Work on a resident hit |
|---|---|---|---|
| Original decisions, simple reference bit | Packed Batch CLOCK | $O(\lceil k/w\rceil+d)$ | Set one local bit |
| No sorting or directory sweep | First touch, ordinary bitmap | $O(\lceil k/w\rceil)$ | Test bit, possibly move to tail and set |
| Constant-time boundary | First touch, initializable bitmap | $O(1)$ | Constant number of word operations, possibly a tail move |

Here $k$ is the capacity, $w$ the number of flags per packed word (64 in the code) and $d$ the number of marked **resident** pages at the boundary. All three are fully associative, fill free frames first and satisfy $A(m,M)=1$ on every common logical batch schedule. The last two use a different within-batch priority and can give different miss counts. None requires a second resident flag, a per-page timestamp or a request log.

The results assume unit pages, serial execution, mandatory demand admission from empty, no background eviction and no ineligible victims. The lookup structure and existing doubly linked ring are shared costs. An external batch signal avoids a counter update on each hit. Implementing that signal locally still costs a global counter and a write. Independent wall-clock boundaries do not suffice.

## 1. Exact decisions with a packed bit vector

Use the same priorities as before, oldest last-access batch first, then smallest key. Keep the same scan and the same minimum-key fallback when every resident is marked. The change is confined to the boundary. Store each reference bit at its stable frame number. The frame index need not agree across capacities.

1. Count the set bits in the packed words. A zero word does not require a frame visit.
2. When $4d$ is at least the number of residents, the existing ordered-directory pass costs at most $4d$ node visits. Otherwise enumerate the set bits using trailing-zero counts. For up to 128 touched residents use a bounded local array and sort their frame numbers by key.
3. For a larger sparse set, detach its nodes and use their own next links for four stable byte passes on 32-bit keys. Reattach the resulting sequence at the tail and clear the marks. Two temporary arrays of 256 frame numbers use 2 KiB with 32-bit indices, independent of capacity. A kernel implementation would have to budget scratch space explicitly.

**Correctness.** In every branch untouched nodes keep their order. The marked nodes become a suffix in increasing key order. This is exactly the original boundary operation, so induction gives the same future victims, hits and resident sets. In particular, both sharp LRU bounds and the all-capacity inclusion theorem survive. Sorting by local slot number instead would lose the common order.

**Cost.** The population count and enumeration each scan at most $\lceil k/w\rceil$ words, with constant work per set bit. The small comparison sort has a fixed cutoff. The radix work is linear in $d$ for fixed-width keys and uses no capacity-dependent scratch. The same argument works with eight byte passes for 64-bit keys. For variable $b$-bit keys, charge $O(\lceil b/8\rceil(d+256))$ for the radix branch. Word operations here include bit scan and population count or bounded-width equivalents.

For $N$ requests and $P$ boundaries, $\sum d\le N$ because each marked resident needs a request in that batch. Including the hand work proven in the [original analysis](../README.md), total replacement work is

$$
O\!\left(N+P\lceil k/w\rceil\right).
$$

With spacing $E$ this gives amortized $O(1+k/(wE))$. The factor $w$ applies to the full scan component. A 64-bit machine still has linear worst-case work at a dense boundary. Constant factors in the map, pointer writes and sort determine the actual speedup. The packed bit update can also introduce shared-word contention in a concurrent implementation.

## 2. Why an exact bit-only implementation still has to look

**Local-hit model.** Between full-cache boundaries a resident hit only sets the same bit assigned to that page, idempotently. A global request count may advance independently of the key. No key-dependent log, dirty-word summary, hit-driven relink or additional observations are available. Between requests the only maintenance on a hit-only run is at the designated boundaries. A mark keeps its physical location while resident. Count both reads and writes of the mark storage, including a reset. One probe can cover at most $w$ flags. The controller may keep arbitrary other state and choose probes adaptively.

**Probe lower bound.** For $k\ge3$ and $E\ge2$, every full-cache batch repeating a single resident $z$ forces probes of all $k-1$ other flags at the closing boundary. For each deterministic implementation there are arbitrarily long all-hit continuations forcing at least $\lceil k/w\rceil$ word probes at every boundary. Only correctness of future hit or miss decisions is required.

**Proof.** Suppose the flag of $x\ne z$ goes unprobed. Compare A, which substitutes one $x$ in the current batch, with B, which makes the substitution in the following constant batch of a resident $y$. Both original names are still touched in their respective batches. All probes agree at the intervening boundary. The two states coincide after the next batch because the same bit of $x$ has been set on either side of the boundary.

If $z<x$, take $y=z$. In A the page $x$ is older than $z$. In B they tie and $z$ is smaller. After $k-1$ fresh names, only B retains $x$. If $x<z$, choose any third resident $y$. In A the key tie puts $x$ before $z$. In B the page $z$ is older than both $x$ and $y$. After $k-2$ fresh names only B retains $x$. In either case a final test of $x$ distinguishes the histories.

The first flag word probed is independent of $z$. Choose $z$ among its flags, forcing coverage of all $k$ flags. Repeating this choice constructs a fixed word for the given deterministic implementation. □

This matches the packed implementation's scan term even on batches with one distinct request. For an explicit ring required to have the canonical post-boundary order, an additional $\Omega(d)$ pointer changes can be forced. Start with the keys in reverse order using earlier constant batches and touch any $d\ge3$ of them in one batch. The old cyclic successor order among those nodes is reversed by the sorted suffix, so at least $d-1$ of their next links must change. This latter observation requires a materialized ring. It is not an information lower bound for all representations.

### An extension that does not require the exact priority rule

Suppose a policy in the same local-hit model always satisfies

$$
L_{k-a}\subseteq S_k\subseteq L_{k+b},
$$

where $L_j$ is the set of the $j$ most recent distinct names, $a,b\ge0$ are integers and $a+b+1<k$. In any group of $q=\max(2,\lceil(a+b+3)/E\rceil)$ full batches we can force the $q-1$ internal boundaries **together** to cover at least $k-(a+b+1)$ flags.

Use a fixed set of $a+b+1$ resident fillers. Cover these names in the interior positions of the group. Duplicate the second request at the start and the penultimate request at the end, so changing an endpoint preserves every filler mark in that batch. For any other resident $x$, compare replacing the first request of the first batch by $x$ with replacing the last request of the final batch by $x$. If no internal boundary probes its flag, the two states coincide after these batches as above. Append $k-a-1$ fresh names. In the late case $x$ has LRU rank $k-a$ and must be present. In the early case it has rank at least $k+b+1$ and must be absent. Repeating disjoint groups on the base run proves an amortized lower bound. This extension does not assume inclusion.

For example, with $a=b=E-1$ and $k\ge4E$ three batches suffice. Thus the scan term remains necessary up to a constant even to approximate LRU within those offsets. These arguments do not forbid an anomaly-free policy without recency guarantees or a representation whose hits change more than a fixed local bit.

## 3. Constant-time reset by changing the tie rule

Maintain one ring with an untouched prefix and a marked suffix. Within a batch keep the suffix in order of **first** appearance.

- On a marked hit do nothing. On a clear hit move the page to the tail and mark it.
- On a full miss evict the head if clear. If all pages are marked, evict the **tail**. Always append and mark the incoming page. Empty frames are used first.
- At a boundary reset membership in the marked set. Keep the ring order unchanged.

No sort, minimum-key operation or victim search is needed. The tail case is essential for a proof covering $E>k$. Prefer $E\le\min k$ over the intended range when possible, so no all-marked full miss can occur. Otherwise a long batch can keep its first $k-1$ distinct keys and repeatedly replace a single slot.

**Proof of inclusion.** For a previously seen key define its conceptual pair to be its latest batch and the position of its first appearance in that batch, including requests at which it was nonresident. This pair is independent of capacity. The ring is in increasing pair order. Until saturation the first touch of a page moves it behind every earlier pair. No page touched in this batch can have been evicted yet. Once $k$ distinct names have been touched, the first $k-1$ remain resident until the end of the batch. Even a reloaded tail key has its first appearance after those $k-1$ names. Thus the pair order remains valid after every operation, including overflow. A boundary changes no pairs or order.

For a common eviction order, put older batches first in ascending pair order, then the current batch in **descending** first-appearance order. This selects exactly the clear head or the all-marked tail. If the larger victim belongs to the smaller set it is also its minimum in that common order. The [joint-miss induction](../README.md) gives inclusion for all sizes. Physical list order and current victim order need not be identical. □

### Sharper LRU comparison

For a batch length capped at $E\le k$, define $a=\max(0,E-2)$ and $b=\lfloor(E-1)/2\rfloor$. The first-touch policy $T$ satisfies the sharp bounds

$$
L_{k-a}\subseteq T_k\subseteq L_{k+b}.
$$

For the left side, no all-marked overflow can happen. At eviction of $x$, every other resident and the incoming request have later first appearances in its batch or belong to later batches. Each of these keys that has not been requested since the **last** touch of $x$ needs a distinct position between the first and last touches of $x$. At most $a$ keys fit. At least $k-a$ distinct others have therefore appeared since $x$.

For the right side, suppose $x$ survives. Of the distinct names requested since its last touch at most $k-1$ are still resident. Every missing one must have preceded $x$ in the same batch's first-appearance order to have been evicted while $x$ remained. It uses two requests, one before the first touch of $x$ and another after the last. There are at most $b$ such names.

For sharpness on the left, start with $x$, then $a$ other distinct keys and a final $x$ if $E>1$. Request $k-a$ fresh keys. The first eviction removes $x$ at LRU rank $k-a+1$. On the right, use $b$ distinct keys, then $x$, then those $b$ keys again, padding with an adjacent $x$ for even $E$. After $k-1$ fresh keys, $x$ survives at rank $k+b$. In particular at $E=2$ the policy realizes exact LRU at every capacity, including the trivial single slot. □

### Two implementations of the same rule

`First` clears a bitmap of $\lceil k/64\rceil$ words at each boundary. A normal hit has a direct membership check. `Lazy` uses the insertion-only part of [Hagerup's barrier representation](https://arxiv.org/abs/1711.00808). A boundary sets a single barrier index. No delete operation is needed. A cold victim's flag was already zero and a hot victim's slot is immediately marked again.

The code stores $\lceil k/64\rceil$ 64-bit words and one 32-bit barrier in addition to the usual ring controls. It uses 32-bit half-word indices and assumes positive signed-int frame counts. In the word-RAM formulation the index must fit a half-cell. Initialization of actual frame storage at cache creation is separate. Between requests, bitmap reset, lookup of a mark, setting a mark and all ring updates each take worst-case constant work. This excludes ordinary page-directory lookup and mutation, which cost $O(\log k)$ in our ordered-map harness. A hash directory could be used for first touch. No ordered iteration is required.

These constant bounds rely on **different hit operations** from those in the lower bound. A first hit can relink a node and the barrier structure can update other words. This rules out treating it as a drop-in replacement for hardware accessed bits or a lock-free CLOCK hit path. The simple bitmap and the initializable bitmap produce identical replacement decisions.

## 4. Optimal LRU offsets for two models of hit information

The sharpness examples above concern particular policies. The following lower bounds apply to **every** deterministic lazy demand policy with the specified information restriction. They do not assume monotonicity, bounded memory or any particular victim selection algorithm.

Fix a common batch size $1\le E\le k$. Require the resident-set guarantee $L_{k-a}\subseteq S_k\subseteq L_{k+b}$ at every prefix from empty, for nonnegative integer offsets. Consider two restrictions on batches that are entirely hits.

1. **Unordered touches.** From the same initial state, two all-hit batches touching the same set lead to identical states. Setting a local bit with no other hit-side effects satisfies this. An implementation that observes multiplicities but forgets order also suffices for the lower bounds below, since only permutations of distinct keys are needed.
2. **First touches visible.** A first touch may do arbitrary work. The identity of a repeat is invisible. In particular, after a common prefix of first touches, filling the remaining positions using any of those touched keys leads to the same state. Even the positions of repeated requests can be observable.

| Information available | Smallest possible $a$ | Smallest possible $b$ | Simultaneous witness |
|---|---:|---:|---|
| Unordered touches | $E-1$ | $E-1$ | Batch CLOCK |
| First touches visible, repeats invisible | $\max(0,E-2)$ | $\lfloor(E-1)/2\rfloor$ | First-touch ring |

**Proof.** Warm up on exactly $k$ distinct pages, padding with hits to reach a boundary. Use a single all-hit test batch and a common suffix of fresh distinct keys. Once the test batch ends, indistinguishable choices of its hidden order or repeat identities produce identical future resident sets. In the following arguments we may inspect the outcome of one completion and then choose an indistinguishable completion.

**Unordered, left.** Request $E$ distinct residents once each and append $k-E+1$ fresh keys. If any fresh key is missing, its rank is at most $k-E+1$. Otherwise at most $E-1$ old keys remain, so some test key is missing. Put it last in the test batch. Its rank is $k-E+2$. In both cases $a\ge E-1$.

**Unordered, right.** Append $k-1$ fresh keys instead. At least one of the original residents survives. If it was touched, put it first in the test batch. Otherwise its rank is already larger. Its rank is at least $k+E-1$, forcing $b\ge E-1$.

**First touches, left.** The result is trivial at $E\le2$. Otherwise touch $E-1$ distinct residents and repeat any one in the last position. Append $k-E+2$ fresh keys. If one is missing its rank already suffices. Otherwise at most $E-2$ old keys remain. Make the missing test key the final repeat. Its rank is $k-E+3$, so $a\ge E-2$.

**First touches, right.** Put $h=\lfloor(E-1)/2\rfloor$. Touch $h+1$ distinct residents and fill the rest of the batch with repeats from this set. Append $k-1$ fresh keys. Some original resident survives. If outside the test set it already has rank at least $k+h+1$. Otherwise use the at least $h$ repeat positions to touch all $h$ other test keys and avoid touching the survivor again. In the one-key case the bound is trivial. The survivor now has rank at least $k+h$, proving $b\ge h$. □

A policy with arbitrary mixed-batch behavior cannot evade these lower bounds, since the only ambiguity used is in one all-hit batch. The fresh suffix need not keep every new page. The counting argument explicitly allows a policy to discard newly admitted keys. This is why the result also covers algorithms outside the priority-list family.
