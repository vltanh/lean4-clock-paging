# Other ways to obtain inclusion

[Batch CLOCK](README.md) is our preferred design when bit-only hits, full associativity and an existing ordered directory matter. These variants isolate the costs of those assumptions. See [policies.h](policies.h) and the [measurements](experiments.md).

## 1. Bounded rotations with a virtual hand

This family needs no batch operation. Its cost is constant in the worst case after a directory lookup. It needs movable handles and their reverse lookup, as in the [array model](../practice/ring.h). It keeps a bit for each slot, occupancy and a hand. A nonrepeat hit can rewrite several handles and directory locations. Installing these mappings in a VM that lacks them would add metadata. No page bytes move.

Number the ranks $0,\ldots,k-1$. Rank zero holds the last request. Vacancies form a suffix. Choose a **common** horizon $H\ge2$. Start a hand at 1 and advance cyclically through $1,\ldots,H-1$ once per nonrepeat request. Prefer $H$ at least the maximum capacity so that large ranks receive service. It is a schedule parameter and is not resized independently.

- **RankClock.** Probe the hand rank and then its successor without wrapping. Select only the first clear probe, if any. Clear and pass over marked probes.
- **MultiClock.** Use a power-of-two horizon. With hand $h$, probe the distinct ranks given by $1+((h-1)\bmod \max(1,H/2^s))$ with integer division for each decreasing shift $s$. The tested shift lists are $(4,0)$, $(6,3,0)$ and $(6,4,2,0)$. Select each clear probe. Clear and pass over marked probes. These nested masks yield increasing ranks after deduplication.

For either policy let $p$ be the first scheduled probe regardless of capacity. On a consecutive repeat, set the top bit and return without advancing the hand. Otherwise let $j$ denote the rank of the requested key on a hit, or the occupancy on a miss. Only test probes strictly below $j$.

Install the request at rank zero. Send the old top through the selected ranks in increasing order, displacing each old occupant to the next selected rank and the last to $j$. If nothing was selected, send the old top directly to $j$. Drop the terminal handle if $j=k$. The empty-cache case only installs the request. Increase occupancy on a nonfull miss.

All displaced handles receive a clear bit except that the old top carries its bit if its destination is at least $p$. After advancing, give the new top a bit exactly if the request was a hit and its old rank was at most the **next** first probe. All unvisited, unmoved slots keep their bits.

**Invariant.** For $k<K$ the hands agree and the smaller array is exactly the first $k$ ranks of the larger, including vacancies. Bits at shared positive ranks agree. At rank zero they need only agree if $p<k$.

**Proof.** Initially the invariant holds. The repeat decision is common because the top agrees. Identical repeats preserve the invariant. On other accesses the endpoints coincide when the smaller endpoint is below $k$. Otherwise its endpoint is $k$ and the larger one is at least $k$, including the case of a larger-only hit. Both policies make identical selections below the smaller endpoint. Decisions about later probes never change earlier decisions. Displaced handles only move toward higher ranks. Thus every position below $k$ receives the same handle. If the old top bits may differ then $p\ge k$ and neither is transmitted into a rank below $k$. All shared positive bits therefore agree. When the new first probe is below $k$, both executions agree on whether the old rank was at most that probe. This proves the necessary top-bit agreement. The hands advance together. □

Thus $A=1$ even if some high ranks are starved by an undersized horizon. At $H\ge k$ the single-selection version removes all initial residents within $2(H-1)+1$ successive entirely fresh requests. The old top can settle at a positive rank on the first miss. Every positive rank then has two visits as the first probe, enough to clear and replace its resident. Any other insertion into such a rank during this suffix comes from a fresh top.

RankClock inspects at most two positive slots and writes at most three handles. The other versions inspect at most two, three or four positive slots and write at most four, five or six handles respectively. Independent horizons can reintroduce the anomaly. On $0,1,1,2,3,4,1$ the single-selection version with $(k,H)=(3,3)$ misses five times, while $(4,4)$ misses six.

## 2. Array epochs without a preexisting ordered directory

`EpochClock` uses a one-bit array and a hand with a saturation sentinel. A common pulse resets marks. The array begins each batch with vacancies first, followed by cold pages in last-batch order with ties broken by a bijection of their keys salted by that batch. Within a batch mark all requests and sweep over marks on misses. At the boundary compact vacancies to the front and keep the untouched subsequence in order. During a partial fill the remaining vacancies follow a prefix of marked admissions, so moving that vacancy run to the front does not scramble cold pages. Sort the touched suffix and clear it. The fixed 32-bit radix exchange takes $O(32k)$ work and at most 32 levels of temporary recursion. No persistent per-page timestamp is stored.

The overflow rule differs from the ring prototype. Once $k$ distinct pages have appeared, they are all resident. On the next miss choose the minimum unsalted permuted key of those first $k$ as a single replaceable slot. Hold the other $k-1$ fixed until the next boundary, reusing this slot on all further misses.

**Inclusion.** Before either cache saturates, the common order of cold pages gives the same victim argument as the main proof. Once the smaller cache saturates but the larger has not, every smaller resident belongs to the set touched in the batch, all of which the larger holds. Once both saturate, the first $k$ distinct names minus their minimum are contained in the first $K$ minus their minimum. In addition to this fixed smaller core there can be one extra key. At the instant the larger reaches saturation it contains every key touched so far. A later larger miss must be a joint miss by the inductive inclusion. Both extras are then replaced by the request. Larger hits give inclusion directly. Boundaries restore the common priorities for cold residents by sorting each new age class. □

The measured batch sorting cost is substantial. This variant illustrates why the type of existing directory matters.

## 3. Split pairs

`SplitPairs` trades full associativity for a local hit and no maintenance. At $k=1$ store the last request. For $k=2n$ take $n$ two-way buckets, using exact LRU within each via one hand bit per pair. Under linear hashing let $b$ be the largest power of two at most $n$. Buckets $0,\ldots,n-b-1$ have already been split by the next hash bit. The next split replaces bucket $n-b$ by two children and leaves every other key assignment unchanged.

At odd $k=2n+1$ give that next parent one extra slot. It holds at most two members of either future child. When both children have members and the parent is full, the split is two plus one. On a full miss evict the older member of the pair. A new key in the singleton's child turns that child into the pair and leaves the other child's newer member as singleton. With free space use it subject to the two-per-child constraint. Store the pair in two designated locations and the singleton in the third, so one bit suffices to order the pair.

**Inclusion.** The three-slot parent always contains the most recent two distinct parent keys, when present. On a miss the discarded member cannot have been the most recent because its pair partner is newer. Each child's survivors are among its own most recent two distinct keys, since a child only loses its older member and retains the newer one. Therefore the three-slot set contains the old parent pair and is contained in the union of the two new child pairs. All other buckets are unchanged. This proves consecutive inclusion, hence inclusion for arbitrary increases. The single-slot base follows from retaining the latest key.

A three-key cycle hashing to one pair can miss on all 300 requests at capacity 64 while a fully associative policy misses just three times. This is an important limitation if all frames must remain available to every page.
