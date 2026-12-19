# A repeating construction for every even capacity

For $m\ge6$ in the [clear-insertion model](README.md), put $n=2\lfloor m/2\rfloor$. We prove

$$
A(m,m+1)\ge n-1.
$$

In particular for even $m\ge6$ this leaves an interval of width $1/2$, with its upper endpoint excluded. For odd multiples of three the earlier lower bound $m-3/2$ remains stronger. All preparations below start from empty rings and use $m+2$ names. The trace generator is [witness.py](witness.py).

## The two separated victims

Work first at even capacities $n,n+1$, meaning that the smaller capacity $n$ is even. In the following lists the first position is the hand. Describe large order by the small position of each page, writing 0 at the single private slot. At the start of a round the small bits are all set and the large bits clear.

For example at $n=10$ the required list is

$$ (5,0,6,9,3,10,4,7,1,8,2). $$

The private slot is at position 2. Small positions 1 and 2 are at large positions $n-1$ and $n+1$. Mark these two by hits. Keep requesting the one missing large page. The first joint sweeps the small ring and evicts its head. The first large replacement evicts a common page, which is requested as a gain at the private slot. That common page was not small position 2. The next joint therefore evicts the second original small position. Call the two arrivals $V_1,V_2$.

The large hand continues through the other slots, passing only the two marks. On its second turn it replaces positions 1 through $n-1$, ending on the first of the two private pages. All the intervening victims are common and give gains. Stop there. The costs are two small misses and $(n+1)+(n-1)-2=2n-2$ large misses.

Every small survivor and both arrivals have been hit again, and all large bits are clear. Directly following the pending page through the two turns gives the new list, expressed in terms of **old large indices** and new arrivals,

$$
(n-2,\ 0,\ n,\ V_1,\ 1,\ V_2,\ 3,\ 4,\ldots,n-3).
$$

In particular an old index advances by four except that $n-2$ goes to 1 and $n$ to 3. In small coordinates each survivor decreases by two, and $V_1,V_2$ enter at $n-1,n$.

## The stationary permutation

Start two paths at large positions 4 and 6. Follow the preceding index update until reaching a victim position. On the first path write small labels $n-1,n-3,\ldots,1$, and on the second write $n,n-2,\ldots,2$. Both paths have length $n/2$ and partition the nonprivate positions. This is immediate by separating the residues modulo four.

| Size | From 4, in steps of four | From 6, in steps of four |
|---|---|---|
| $n=4q$ | $4$ through $n$, then $3$ through $n-1$ | $6$ through $n-2$, then $1$ through $n+1$ |
| $n=4q+2$ | $4$ through $n-2$, then $1$ through $n-1$ | $6$ through $n$, then $3$ through $n+1$ |

This proves that the required permutation exists and repeats. The key distinction from the consecutive pair in the upper-bound analysis is that positions $n-1$ and $n+1$ have a common page between them.

## Reach it from empty rings

Here are explicit inverse rules for constructing the finite prefix. All large positions in this section include the private slot. Write $F$ for the desired output permutation of one transition, with its private page at $s\in\{1,2\}$. The input has its private page at 1. Put $v=n+1-s$. Its two victims are at $v,n+1$, holding small positions $1,t$ respectively. Mark them and a set $H\subseteq\{2,\ldots,v-1\}$. Require all small bits set before the first joint. This joint evicts the head and replaces the large private page. Touch small positions $2,\ldots,t-1$ of the old list. They must all belong to $H$. The next joint skips those positions. Follow the missing page until the first private eviction on the second turn, at $v$.

Let $y_1<\cdots<y_k$ be the nonempty complement of $H$ within $2,\ldots,v-1$. Tracking replacements gives the following destinations.

| Input | Output index |
|---|---|
| $V_1,V_2$ | $s+2,\ s+1+y_1$ |
| $i\in H$ | $s+1+i$ |
| $y_i$ for $i<k$ | $s+1+y_{i+1}$ |
| $y_k$ | $3-s$ |
| Old position $n$, only if $s=2$ | 3 |

The first pass moves each pending page to the next clear position. After $v$ there is only one additional clear position if $s=2$, and none otherwise. The second pass then advances each pending value once more. All small pages have now been hit, including survivors in $H$ during the second pass.

To invert, require $F_{s+1+y_1}=n$ and set $t=n+1-F_{s+2}$. Assign each surviving input index with destination $p$ the value $F_p+t$ reduced to $1,\ldots,n$. Supply the two victims and the private slot as above.

Starting from the stationary list, invert the following sets in the order shown. Use the opposite order to play the rounds.

| $n$ | First $H$ | Second $H$ | Third $H$ |
|---|---|---|---|
| 6 | 2,4 | 2,3,5 | |
| 8 | 2,4,6 | 2,4,5 | 2,3,4,6 |
| 10 | 2,4,5,6,7,8 | 2,3,4,6,8,9 | |
| Even $n\ge12$ | 2,4,6,7,8,9,10 | 2,3,4,6 | |

For the last row, the stationary list has $n-1,n,n-3,n-2$ at indices $4,6,8,10$ and $n-4$ at 14 (at 1 if $n=12$). The first inversion uses $t=2$ and gives $n-1,n-2,n$ at indices $3,5,7$. The second uses $t=2$ and gives $n$ at 3. Neither requires a small skip. For the small rows the successive $t$ values and final position $j$ of $n$ follow by substitution in the table.

Specifically these values are $(2,2)$ for 6, $(2,2,2)$ for 8 and $(2,4)$ for 10, always $j=2$. In the transition with $t=4$ the skipped labels 2 and 3 occur at marked positions 8 and 3.

Let $K$ be the earliest input so obtained and let $j$ denote the index of $n$ in it. To reach $K$ start with all shared pages marked, private slot 1 clear and all small bits set. Such an order is reachable from empty for any chosen permutation with a shared last position by [Section 8 of the amplification proof](../amplification/clock_amplification.pdf). Use victims at positions $v=n+2-j$ and $v+1$ with labels 1 and $t=n+1-K_{j+1}$. The first joint replaces slot 1. Touch the intervening small positions and issue the second joint, passing every old common slot. Chase to the first private eviction at $v$ on the second turn. The new private slot is 1, the two arrivals $V_2,V_1$ are at $j,j+1$, and old indices $2\le i<v$ go to $j+i$. Any old index $i>v+1$ goes to $i-v$. Invert these destinations as above to get the initial permutation. Only output indices 2 through $j$ may lack small marks. These are marked by the first transition above. This completes the preparation.

## Odd capacity and running time

If $m=n+1$ add one common filler to both rings just before the all-marked preparation, and hit it before every subsequent active request. Place it just after the large private slot. Each large scan finds a clear active slot within a turn, so the filler is never evicted.

For the small ring track the accumulated advances of the active hand modulo $n$, starting at 0 and adding the respective $t$ values of the preparation rounds. Put the filler after an active position whose index is absent from this list and has opposite parity to the final advance. Such an index exists. For $n\ge12$ there are at most four excluded indices and $n/2\ge6$ choices of the required parity. For $n=6,8,10$ the initial advances are $4,4,8$ respectively and all subsequent advances are even, so position 1 works. The repeating advance is two. Hence the filler is never at the hand when the first full sweep of a pair begins. Any later encounter skips it. Removing the filler recovers exactly the active evolution.

The index construction and its inversions take linear time in $n$ using arrays. Generating the finite cold prefix is polynomial as well, since the initial order routine uses rotations and adjacent exchanges. Each repeating pair takes linearly many requests. The prefix cost vanishes in the limiting ratio.

Run `python3 adjacent/witness.py 100 100` to generate and check a hundred pairs. Add `--emit` for the request word. Run `python3 adjacent/check.py` for independent replay.
