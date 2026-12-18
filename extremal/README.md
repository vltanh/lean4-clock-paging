# Which cache sizes produce the worst CLOCK anomaly?

This addendum to [When a larger cache misses more often](../anomaly/fifo-clock.pdf) treats ordinary one-bit CLOCK with **clear insertion**. On a hit set the bit. On a miss scan from the hand, clearing marked slots, replace the first clear slot and advance. Every page has unit size. Both rings start empty, fill in hand order and see one serial demand trace.

Let $A_N(m,M)$ be the supremum of $G_M/G_m$ over nonempty finite words on at most $N$ names, where $G_k$ counts misses with $k$ frames. Drop the subscript for unrestricted alphabets. Define

$$E_N=\sup_{1\le m<M} A_N(m,M).$$

Using exactly $N$ names gives the same answer for the repeating witnesses below. This note distinguishes a supremum from the ratio observed on a finite prefix.

## 1. Main results

**Theorem 1 (which capacities).** For every $N\ge4$, a worst capacity pair is adjacent. With $n=N-2$ one has

$$E_N=\max\{A_N(n,n+1),A_N(n-1,n)\}.$$

Only the first term is needed when $n$ is even, when $3\mid n$, when $n\equiv3\bmod4$, or when $n\in\{13,17\}$. The only remaining comparison between the two terms is for $N\equiv3,7\bmod12$ starting at $N=27$. In particular, $E_N=N-O(1)$, whereas FIFO has exact value $\lfloor(N-1)/2\rfloor$ for $N\ge3$.

**Theorem 2 (exact values and dependence on the number of names).** The first three columns give the fixed-alphabet extremum. The fourth allows the displayed pair to use any number of names.

| Names $N$ | Frames $m,M$ | CLOCK $E_N$ | Unrestricted CLOCK $A(m,M)$ | FIFO $E_N$ |
|---:|:---:|---:|---:|---:|
| 3 | 1, 2 | 1 | 1 | 1 |
| 4 | 2, 3 | 3/2 | 3/2 | 1 |
| 5 | 3, 4 | 2 | 2 | 2 |
| 6 | 4, 5 | 5/2 | 5/2 | 2 |
| 7 | 5, 6 | 9/2 | 9/2 | 3 |
| 8 | 6, 7 | 31/6 | 31/6 | 3 |
| 9 | 7, 8 | 47/8 | 47/8 | 4 |
| 10 | 8, 9 | 7 | 7 | 4 |
| 11 | 9, 10 | **123/16** | **31/4** | 5 |
| 12 | 10, 11 | 9 | 9 | 5 |

At $m=9$ the number of names changes the answer even after there are more names than large frames. In full,

$$
A_N(9,10)=
\begin{cases}
1 & N\le 10,\\
123/16 & N=11,\\
31/4 & N\ge 12.
\end{cases}
$$

This is the first such adjacent pair. At all the smaller adjacent pairs the unrestricted value already holds on $M+1$ names. At $(9,10)$ a twelfth name increases the supremum by exactly $1/16$. The two witnesses make this concrete. Their respective repeating blocks have 123 and 124 large misses for the same 16 small misses.

A second obstruction concerns the period. Coprimality requires at least eight small misses in any optimal repeating block at $(7,8)$, and at least sixteen at $(9,10)$ on eleven names. Section 3 attains both minima up to renaming. Hence a search restricted to two admissions per period would miss these extrema.

The upper results from seven small frames onward are computer-assisted. Section 5 proves why the finite inequalities suffice. Section 6 gives their sizes and reproduction instructions.

**Theorem 3 (an odd family).** For $m=4k+3\ge11$,

$$A_{m+2}(m,m+1)\ge m-\tfrac32.$$

This construction is independent of the upper-bound computations. It improves the previous general odd lower bound $m-2$ and matches the earlier lower bound when $3\mid m$.

## 2. Reducing all capacity pairs to at most two

Write $d=M-m+1$. If $M\ge N$, the large ring has only compulsory misses. The offline comparison in Theorem 6 of the [preprint](../anomaly/fifo-clock.pdf) gives

$$A(m,M)\le1+\frac{2(m-1)}d\le m.$$

For $n\ge6$ the [even construction and its one-slot padding](../adjacent/construction.md) give at least $n-2$ on $n+2$ names. If $m\le n-2$ this already suffices. For $m=n-1$ and $M>m+1$, the upper bound is at most $1+2(n-2)/3\le n-2$. The only candidates left are the two displayed in Theorem 1.

When $n$ is even, the lower bound at the largest pair is $n-1$, enough by the same upper bound. When $n$ is odd and either $3\mid n$, $n\equiv3\bmod4$ or $n\in\{13,17\}$, the largest pair gives at least $n-3/2$ by [the two-pass construction](../amplification/clock_amplification.md), Theorem 3 or the additional cycles in Section 3. At the competing adjacent pair the [hand bound](../adjacent/README.md) is $A(n-1,n)\le n-3/2$. Thus the largest pair suffices. These comparisons use upper bounds on arbitrary alphabets.

For $n=2,3,4,5$, the smaller adjacent pairs are covered by the preceding rows of the exact table. Nonadjacent pairs have $m\le n-1$, so $1+2(n-2)/3$ suffices for each row. For $N\le3$ the answer is one. This also proves the fixed-alphabet column of Theorem 2 once the adjacent instances are established.

For $N\ge8$, the resulting bounds in terms of the number of names are

$$N-4\le E_N<N-\tfrac52.$$

The lower bound improves to $N-3$ for even $N$ and $N-7/2$ for odd $N$ covered by the largest-pair proof. The strict upper bound follows from $A(m,m+1)<m-1/2$ at $m\ge6$, with the earlier rows covering smaller capacities.

**Exact computation for any $N$.** In the [finite transfer algorithm](../finite/formula.py) first rename the union of both caches by consecutive integers starting at zero. Try each resident name. Try the single representative outside the union only when its size is less than $N$. The rule is exact because an absent name can be chosen at each such step, and any bijection between the two current unions extends to a permutation of the alphabet. In particular a repeated quotient cycle needs no new name at each repetition. Retain the initial and final costs via the return path of Theorem 15 in the preprint. Compute the maximum cycle mean for at most two pairs. This is an exact finite algorithm, still exponential in the worst case.

## 3. Lower witnesses for the exact instances

Use [cycles.py](cycles.py). For two through six small frames, the finite strings in the source refer to small positions, private large positions or the least unused name. Each returns to the same pair of hand-relative queues and bit vectors up to renaming after its initial preparation. In particular the six-frame preparation works on eight names. A previous preparation for the same optimal cycle used nine. For eight and ten small frames use the [separated victims construction](../adjacent/construction.md).

Here is a direct way to check the seven-frame cycle. At a boundary all small bits are set and all large bits clear. Write the large order using current small positions, numbered from one. A zero is the private page. Put $t$ for the second small victim's original position and $H$ for extra large positions to touch. Mark small pages $1,t$ in both rings by hits, and touch $H$. Request the unique name missing in the large ring. Touch original small positions $2,\ldots,t-1$ to pass them in the second small search. Request the missing name again, then keep requesting the new missing name until both rings share all small pages.

| Input | $t$ | $H$ | Large misses | Output |
|---|---:|---|---:|---|
| 03467125 | 2 | empty | 12 | 05367124 |
| 05367124 | 2 | empty | 12 | 05267314 |
| 05267314 | 4 | 3, 6 | 11 | 03475126 |
| 03475126 | 2 | empty | 12 | 03467125 |

Every row costs two small misses. The four rows cost $47$ large misses. To reach the first row, prepare order 07325614 with all common marks and clear private head using [the order lemma](../anomaly/fifo-clock.tex) in Section 9.4. Apply a pair with $t=4$ to reach 07436512, then use $(2,\{2\})$ and $(4,\{2,4,6\})$. The concrete prefix generated by the code costs 85 and 39 misses. After $r$ periods the costs are $85+8r$ and $39+47r$.

### The nine-frame block

The nine-frame witness also uses two admissions per round. Here the private page can be away from the head. Begin with the input order of the first row. Hit the two prospective small victims and the positions in $H$. Request the missing large page and follow the missing page until the small set is again contained in the large ring. Hit the original pages of $H$ again. Hit each still unmarked survivor among original small positions $2,\ldots,t-1$. Request the missing page and repeat the chase. The large ring has all bits clear at every listed boundary and the small ring has all bits set.

| Input | $t$ | $H$ | Large misses | Output |
|---|---:|---|---:|---|
| 6037489152 | 2 | empty | 16 | 7038491526 |
| 7038491526 | 2 | 10 | 14 | 7043859162 |
| 7043859162 | 2 | empty | 16 | 7048592163 |
| 7048592163 | 3 | 7 | 15 | 6037491528 |
| 6037491528 | 2 | empty | 15 | 7036849152 |
| 7036849152 | 2 | empty | 16 | 7038591462 |
| 7038591462 | 2 | empty | 15 | 7204859163 |
| 7204859163 | 3 | empty | 16 | 6037489152 |

Use the cold rule in Section 4 with $K=0946827153$ and $t=6$. Then $(5,\{2,3,6,10\})$ gives 0725489163 and $(3,\{2,3,5,6\})$ reaches the first row. The prefix has 285 requests. After $r$ repetitions the two costs are $186+16r$ and $45+123r$. The limit is $123/16$. The program checks the complete relative state, so the block is repeatable up to renaming. Each repetition uses the same eleven available page names.

### The extra name at nine frames

The function named nine_unrestricted gives the second witness in Theorem 2. After a 250-request cold prefix the large order is 0489356712, all small bits are set and all large bits clear. The 147-request block restores that state up to renaming. Its eight two-admission portions have 16, 12, 16, 16, 17, 14, 16 and 17 large misses, respectively. The critical difference is the permission to make a joint while one small page is absent from the large ring. When this happens, the union already contains eleven names. The twelfth can be requested without first bringing the missing small page back. The unrestricted upper proof certifies that no additional names can improve the ratio.

There is a finite separation as well. The prefix costs 160 and 53 misses. After $r$ repetitions the excess of the large count over $123/16$ times the small count is

$$53+124r-\tfrac{123}{16}(160+16r)=r-1177.$$

Thus $r=1178$ gives an explicit twelve-name word of length 173,416 with 19,008 small and 146,125 large misses. Its ratio exceeds the supremum over **every** eleven-name word, regardless of length. This example makes no claim of shortest length.

### The fifteen- and nineteen-name comparisons

For $m=13$ there is a five-round cycle with large increments $24,22,25,23,21$ and two small misses per round. The limiting ratio $115/10=23/2$ meets the upper bound on the smaller competing pair $(12,13)$. This settles the choice of pair for $N=15$ without determining $E_{15}$ exactly.

The program's function named thirteen uses a 651-request cold prefix. The large order reached, in small coordinates, is

$$(0,8,12,5,6,11,3,13,4,9,10,1,7,2).$$

All small bits are set and all large bits are clear. Use the preceding chase procedure, taking $(t,H)$ in turn to be $(2,\varnothing),(2,\{12\}),(2,\varnothing),(2,\varnothing),(3,\{14\})$. In the last round also mark the page now occupying original slot 2 after the first chase. Immediately after the second joint of each round, touch each still-marked page of $H$ again if present. This restores the small mark after a skip. The 132-request block returns to the specified order and bits.

With $m=17$ a similar six-round cycle gives $186/12=31/2$ on nineteen names. The 1,107-request prefix reaches

$$(2,0,8,16,17,9,6,7,14,5,15,4,12,13,3,10,1,11).$$

The first round uses $t=3$ and marks the page placed at original slot 6 after its installation. The remaining rounds use $t=2$ with $H$ equal to $\{11\},\{11\},\{15\},\varnothing,\varnothing$. The six large increments are 30, 30, 32, 31, 31 and 32. The function named longer generates both of these odd instances. A separate queue simulator replays them.

## 4. The family at $m=4k+3$

Let $M=m+1$ and $k\ge2$. Form an order $F$ starting with zero, followed by $k$ rows indexed $i=0,\ldots,k-1$, then the three entries $2,1,2k+3$. Each row begins with $2k+2-2i,2k+1-2i$. The first row ends with $m-1,m$. Each later row ends with $m-2i,m-1-2i$. This lists each small label exactly once. At $m=11$ it gives

$$F=(0,6,5,10,11,4,3,9,8,2,1,7).$$

Take all small bits set and all large bits clear. Mark the large positions $m-1,m$ holding labels 2 and 1, and additionally mark position 5. The first joint replaces the small head by $V_1$ and the large private head. The second replaces the next small page by $V_2$. Chase each missing name until the large order again contains the small set. Only the two designated victims are private during the chase. The three marked positions are passed once. The large hand stops on its second visit to $m-1$, giving $M+m-1-3=2m-3$ large misses for two small ones.

**Why the order repeats.** Slot $m$ becomes the new private head. Old positions $m-2,M$ go to 2 and 3. The two arrivals go to 4 and 5. Old positions $2,\ldots,m-3$ advance by four, except that positions 4 and 5 exchange destinations because 5 was passed. This follows by copying the pending page at each replacement, first on the outward turn, then again on the return turn. Subtract two from each surviving small label and give the arrivals labels $m-1,m$. The row formula is unchanged. Every survivor and both arrivals have been hit in the small ring by the end, and the large bits are clear. This gives the asserted ratio.

**Starting from empty.** For the same two victim slots, write $P_H$ for the map from old positions to new positions when extra marks are passed at the ticks in $H$, counting from one and including the first joint. An extra tick $M+3$ means touching the page just loaded in slot 3 after the second joint. For all preparatory maps below the first two arrivals end at 4 and 5. Give the two victim slots original labels 1 and 2 in that order. To invert a target $Y$ with $Y_4=m-1,Y_5=m$, put zero at position 1 and give each surviving position $j$ the label $Y_{P_H(j)}+2$. These labels are in $3,\ldots,m$.

First invert $F$ with $H=\{5,7,8\}$ to obtain $G$. In this round positions 2, 3, 4, 5, 6 move to 6, 7, 9, 8, 12. Thus $G_4=m-1,G_5=m$ and $G_6=m-2$ are the entries needed for another inversion. Invert $G$ with $H=\{2,M+3\}$ to obtain $K$. In this round position 2 goes to 6, so $K_2=m$. The map can also be computed by the two-turn loop in the function named inverse.

Set $t=m+1-K_3$. Start with private head 0 and give old positions $2,\ldots,m-1$ the values $K_{j+2}+t$ reduced to $1,\ldots,m$. End with labels $1,t$. These are a permutation because the omitted output positions have values $m,m+1-t$. Use the order lemma to mark every common page. The first joint clears the small ring and takes the large private head. Hit small positions $2,\ldots,t-1$ and make the second joint. The large hand passes every old common page. Chasing to the first private eviction produces $K$ with all large bits clear. Only label $m$ may need its small mark restored. It occupies position 2 and receives that hit in the first preparatory round. Play the two inverted rounds in reverse order, then repeat $F$. The entire word uses only $M+1$ names.

## 5. A smaller certificate for arbitrary alphabets

The verifier [prove.cpp](prove.cpp) checks the candidate $a=m-D/(2Q)$ with positive integers $D,Q$ satisfying $D\le Q(m-1)$. It does not assume that an extremizer uses a small alphabet. The main changes from the earlier graph are a search restricted to positive partial sums and the representation of many choices of hits by one record.

### 5.1 The score identity

Stop immediately after the first $m$ distinct arrivals. Until this point every miss was compulsory and the counts are both $m$. Model the one vacant large slot as a clear dummy page at the head, never requested. Call a large page private if it is absent from the small ring. Its contribution to a potential $P$ is

$$r+(m-1)c,$$

where $r=1,\ldots,M$ is its hand-relative position and $c$ is its bit. Initially $P=1$ and at every request boundary $P\ge1$. For any subsequent portion of a word define

$$W=2Q(\Delta G_M-a\Delta G_m)+Q\Delta P.$$

Process the small cache first. A small miss earns $D$ and pays $Qb$, where its victim's cost $b$ is

- $2m$ if absent from the large ring,
- $M-r$ if shared and marked in the large ring,
- $M-r+m-1$ if shared and clear there.

The cost is $2m$ minus the new private contribution. A small miss on a large hit also pays $Q$ times the old private contribution of the requested page. Common hits have zero score.

Before any large inspection the pending name is in the small cache and missing from the large one. Thus at least two large slots are private. If there are $n'$ private slots, charge $Q(n'-2)$ for the inspection and $2Q$ more if it passes a marked common page. To verify this formula, a replacement reduces $P$ by $n'$ and earns one large miss. Passing a common mark reduces $P$ by $n'$. Passing a private mark puts it last and clears it, reducing $P$ by $n'-2$. This proves the score identity, including the first vacant fill.

### 5.2 Why only positive prefixes need to be searched

Group any preceding common hits with the next request that misses in at least one ring. Ignore trailing common hits. If a finite word attained or exceeded the candidate ratio, its score after the first $m$ fills would satisfy

$$W\ge L=m(2Q(m-1)-D),$$

since the fills started it with deficit $L$ and the final potential is at least one. Take the last minimum of the score on the boundaries of these groups. The suffix after that minimum has strictly positive score on every nonempty prefix of groups, and final score at least $L$. This also handles words that stop in the middle of a long run of gains.

The first group must have a small miss, since otherwise it earns no positive term. Its victim was marked in the large ring and had age less than $D/Q$. All clear or absent victims cost too much. Immediately after that small miss the incoming page is the clear small tail. If it hits in the large ring its former position costs at least $rQ$ and is now marked. Otherwise the large search is pending. The function called seeds enumerates these possibilities, putting the old victim at its known marked position and trying every partial matching of surviving small positions to other large positions. Unspecified bits are arbitrary. This overestimates the set of possible starting states, which is safe for an upper bound. The vacant dummy can even be treated as an ordinary private page for the upper search.

Within each group the verifier credits the small admission first and then only deducts costs. Thus whenever the partial score becomes nonpositive, the group cannot end positive. No desired suffix is lost by dropping it.

### 5.3 Deferring common hits

For each resident bit a record stores zero, one or an independent wildcard. A common hit sets two bits. Delay it until the next group whose scans inspect at least one of its two slots. Before that inspection neither membership, hand movement nor any cost can depend on the delayed hit. If both slots go uninspected to the end, the hit can be omitted. A page which ceases to be common must first have a slot inspected, so delaying never requires touching a nonresident page.

At the first inspection of a shared page, an eviction needs the inspected bit to admit zero and makes no preceding hit. A pass needs one. If the bit was forced zero, a common hit is necessary and the partner bit is forced one. If a one was possible, we can pass either without a hit or after hitting. The partner can therefore be arbitrary unless already forced one. The inspected bit becomes zero. A private slot cannot receive this optional hit. If the other hand also inspects the same page in this group, it reads the resulting bit without another hit. A bitmask called frozen implements this last constraint. A full turn ends by replacing the now clear head.

This proves coverage by induction for every sequence of groups. A wildcard can introduce superfluous choices. For example, on a large-only resident whose bit is unknown, charging the smaller possible private contribution on a loss can only increase the upper score. No spurious path is used as a lower witness.

### 5.4 The finite inequalities

For each covered record $u$ store a positive integer $V(u)$. It bounds the accumulated score on arrival at that record. For every seed of score $s>0$ check $V(u)\ge s$. For each successor $u\to v$ with score increment $w$ and $V(u)+w>0$, check that $v$ is present and

$$V(v)\ge V(u)+w.$$

Finally check every $V(u)<L$. These inequalities exclude a violating word by Section 5.2. The search raises integer values until closure. It aborts without a certificate if a value reaches the startup margin. After closure a separate read-only pass checks every seed and regenerates every positive successor from every stored record. The hash table compares the full packed keys, so collisions do not identify different records.

This is a sufficient upper-bound test. A failed search on a different instance is inconclusive because the starting states and wildcard choices may be overly permissive. The lower witnesses always start empty and run the actual two policies. Thus the two directions of equality have different checks.

### 5.5 Refinements in the three largest computations

**Eleven names.** With $M+1$ names, at most one small page is outside the full large cache. Consequently at most two large pages are private. Before a joint there must be exactly one private page, since an outside name must be available. The seed bound of two is applied after the small update, including on losses. The dummy during the vacant fill counts as one private slot and no small page is missing then. These restrictions are necessary and are the only changes in the build with ONE_SPARE. The unrestricted check at the same capacities omits both restrictions.

**Ten small frames.** Here $D=2,Q=1$. A positive first group that is a loss requires $b=0$ and $R=1$, leaving score 1. The large tail is now private and the large head is shared and marked. The next gain must pass that head and pay at least 2. Another small miss earns at most 1 net of the victim cost since the tail is private. Making the marked head private itself would cost $m$. Otherwise a joint pays at least 2 to pass that head, and a loss pays at least 2 because the head is shared. Thus the score cannot stay positive for two groups starting with a loss. The initial score alone is below the margin. This justifies omitting these loss seeds.

When a gain ends at a score at most $2Q$ the ten-frame verifier immediately explores its continuations instead of storing the intermediate record. A gain cannot increase the score. There are at most $2M$ inspections in a run of gains because every initially private page must be gone after two turns, and gains create no new private page. The next small miss always returns to a stored inequality if still positive. Every intermediate score is bounded by the score of the preceding stored record. The read-only pass repeats the inlined steps too.

Store small bits in base three and large position/bit codes in base 32 through eight frames. Use base 30 for nine frames. An earlier base-32 implementation overflowed at nine frames, which the independent queue test detected. With the correction, $3^9\cdot30^{10}<2^{64}$. The code checks the full range at compile time. At $m=10$ use the rank of the partial matching followed by all 21 ternary bits. The number of assignments of $j$ slots using $i$ available labels is $C(j,i)=C(j-1,i)+iC(j-1,i-1)$ with either zero index giving one. Rank private first, then the available labels in order. The largest encoding fits in 64 bits. The read-only check verifies that packing each decoded state gives the original key.

### 5.6 A finite-word consequence

Let $C$ be the largest score in the checked table, listed in Section 6. The minimum-prefix argument gives $W\le C$ for the portion from the first $m$ distinct arrivals to any later boundary. If its score is positive then its last-minimum suffix has at least that score and is covered by the inequalities. Otherwise the bound holds immediately. In the ten-frame check the skipped one-group loss has score at most one, already below $C$.

Putting back the initial deficit and using $P_{\rm end}\ge1$ gives, for $G_m\ge m$,

$$2QG_M\le(2Qm-D)G_m-(L-C).$$

For instance, with nine and ten frames, eleven names give $16G_{10}\le123G_9-837$, whereas on any number of names $4G_{10}\le31G_9-215$. These are upper bounds for finite traces. We do not assert that their additive constants are optimal. Since $L>C$, all the computed suprema in Section 6 are strict on finite words.

## 6. Reproduction and limits

All commands below start at repository root. Python 3.10+ and GCC with C++17 suffice. Leave assertions enabled.

```sh
python3 -B exact.py 9 10
python3 -B extremal/alphabet.py 11
python3 -B extremal/alphabet.py 5 --enumerate
python3 -B extremal/cycles.py
bash extremal/check.sh
bash extremal/check.sh --full
```

The first command returns $31/4$ and the second returns $123/16$. For larger $N$ the default fixed-alphabet command returns a proved interval and one or two candidates. The explicit enumeration flag invokes the finite formula and can exhaust memory even for moderate inputs. The proof searches use different code and do not enumerate the full paired graph.

The elementary one- and two-frame formulas and the [verified recurrences](../finite/evidence/periods.txt) for three and four small frames supply the first four rows. The [hand proof](../adjacent/README.md) also covers five frames. The [upper log](upper.txt) records the results of the new search. At six small frames it uses 28,551 records, compared with 37,090,034 graph states in the [earlier computation](../finite/evidence/ratio67.txt). For an individual run compile with `g++ -std=c++17 -O3 -DSMALL=7 extremal/prove.cpp -o /tmp/clock-proof` and run `/tmp/clock-proof 9 4`, substituting the row's $m,D,Q$. Add `-DONE_SPARE` only for the eleven-name restriction.

| Small frames | Alphabet | $D,Q$ | Records | Largest score | Startup margin |
|---:|:---|:---:|---:|---:|---:|
| 5 | unrestricted | 1, 1 | 1,177 | 2 | 35 |
| 6 | unrestricted | 5, 3 | 28,551 | 14 | 150 |
| 7 | unrestricted | 9, 4 | 754,017 | 44 | 273 |
| 8 | unrestricted | 2, 1 | 2,161,801 | 10 | 96 |
| 9 | unrestricted | 5, 2 | 83,901,351 | 28 | 243 |
| 9 | 11 names | 21, 8 | 93,561,021 | 126 | 963 |
| 10 | unrestricted | 2, 1 | 47,836,283 | 10 | 160 |

The short test checks all [lower witnesses](lower.txt) and rebuilds the upper proofs through eight small frames. The full run checks the three larger rows sequentially and needs several gigabytes of memory. The upper check regenerates the certificates and audits them using the same successor routine. A separate [transition test](audit.cpp) compares the expansion to ordinary queues and the defining score, checking every partial matching, bit assignment, common-hit subset and final noncommon request at three small frames. It samples larger sizes. These tests check the implementation and do not replace the proof. The lower check uses both circular arrays and a separate queue simulator. The odd construction is also tested on cold traces through 67 frames and algebraic order maps through 1,023. The all-size proof is in Section 4.

**Open questions.** Does the largest pair always suffice, including the remaining congruence classes? Does $M+2$ names always suffice to reach the unrestricted adjacent supremum? Can the exact adjacent ratio be computed in polynomial time? The positive-prefix verifier greatly reduces these instances, but this work gives no polynomial bound on its size or a guarantee that the sufficient test always closes.
