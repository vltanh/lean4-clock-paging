# CLOCK paging

## Combined manuscript

**[Bélády’s anomaly for FIFO and CLOCK — Sharp bounds, extremal capacities, and prevention](manuscript/fifo_clock_anomaly.pdf)** is the current 85-page research draft. The [LaTeX source](manuscript/fifo_clock_anomaly.tex) and [verification guide](manuscript/README.md) include the proofs, reproducible calculations and systems experiments.

- Sections 3–5 classify optimal periodic FIFO executions on the minimum alphabet and identify the worst capacity pair for marked CLOCK. With $d=M-m+1$ and counters initialized at their cap $C$, the exact ratio is $M/d$ for $2 \le d \le \min(C,m-1)$.
- Sections 6–19 cover clear CLOCK, finite miss budgets, exact algorithms and fixed page prices. Section 27 lists the remaining questions, including polynomial-time exact computation for adjacent capacities.
- Section 20 tests the construction against Linux v6.18 `dm-bufio` list routines in a serial userspace harness. Growing from 254 to 255 slots increased misses by 240.63 times and inspections by 1.96 times on the constructed trace including preparation. These are cache events, with no disk I/O or concurrency. A [partition checker](manuscript/demand/partition.py) tests whether a shard remap can make the miss ratio unbounded.
- Sections 21–26 give inclusive replacement policies and prove a limit on the recency guarantee attainable with fixed local hit bits.

Run `bash manuscript/verify.sh` from the repository root for the standard checks or add `--full` to regenerate the larger certificates.

## Earlier papers and supporting studies

**[When a larger cache misses more often](anomaly/fifo-clock.pdf)** gives the exact FIFO ratio for each page and explains why a single page can miss arbitrarily often in a larger CLOCK cache. It derives bounds on total misses, an exact comparison with offline paging and a finite algorithm for every capacity pair. Section 14 identifies four open problems. [Source and verification guide](anomaly/README.md).

**[Which cache sizes produce the worst CLOCK anomaly?](extremal/README.md)** proves that $(N-2,N-1)$ is the unique worst capacity pair on $N\ge4$ distinct pages. The [uniform construction](extremal/moving.md) determines the nearest integer of every adjacent ratio for $m\ge6$. The exact values are known through ten small frames. The first adjacent pair needing more than $M+1$ names to approach the unrestricted ratio is $(9,10)$. Eleven names give $123/16$ and twelve give $31/4$, the unrestricted maximum.

**[What a cache hit reveals](paper/clock-paging.pdf)** characterizes which two-sided LRU guarantees survive a batch of partially observed hits. A single matching test gives the sharp bounds and a cache family with nested resident sets. [Source, evidence and reproduction instructions](paper/README.md) accompany the manuscript. Section 16 gives the open questions. Appendices A–C cover ordinary CLOCK, the anomaly and its exact finite computation.

How much worse can a larger cache be on the same requests? This repository contains mathematical research drafts, trace generators, simulators and exact finite computations. The main question compares **two initially empty one-bit CLOCK caches with the reference bit clear on insertion**. A hit marks the page. The hand clears marked slots and replaces the first clear page. Pages have unit size, requests are serial and every slot is eligible.

For capacities $1 \le m < M$, let $G_k(w)$ be the misses at capacity $k$ on a finite request word $w$. Define

$$
A(m,M)=\sup_{w\ne\emptyset}\frac{G_M(w)}{G_m(w)},\qquad F(j)=\max_{G_m(w)=j}G_M(w).
$$

The exact ratio includes cold start. A repeated block may approach the supremum without any finite word achieving it.

## Results

| Question | Result | Proof and evidence |
|---|---|---|
| Can we prevent the anomaly? | Two one-bit policies with a shared reset schedule give $A=1$ for every pair. A ring implementation has sharp LRU capacity bounds. Periodic maintenance costs remain. | [Design, proofs and replay](monotone/README.md) and [related work](monotone/literature.md) |
| Can we avoid scanning the cache every batch? | A packed implementation matches the necessary scan term under local bit-only hits. A first-touch variant has worst-case constant reset with a different hit path. | [Maintenance results](monotone/maintenance/README.md) and [priority audit](monotone/maintenance/novelty.md) |
| What if the trace uses at most $N$ distinct pages? | The unique maximizing pair is $(N-2,N-1)$ for all $N\ge4$. | [Proof, calculations and limits](extremal/README.md) |
| What if we add one slot? | For all $m\ge6$, $m-3/2\le A(m,m+1)<m-1/2$. The lower bound improves to $m-1-6/(m-1)$ for $m\ge13$, and to $m-1$ for even $m$. | [Hand upper bound](adjacent/README.md) and [odd and even constructions](extremal/moving.md) |
| How large is the worst ratio for an extra $h=o(m)$ slots? | $A(m,m+h)\sim 2m/(h+1)$ for positive $h$ | [Amplification](amplification/clock_amplification.pdf) |
| Can we compute the exact ratio for each pair? | A finite maximum cycle mean formula, including startup and final hits. The graph can be very large. | [Finite formulas](finite/clock_finite.pdf) |
| What can we answer without building the graph? | An interval of width at most $3+1/(M-m+1)$ with upper endpoint at most twice the lower | [Fast bounds](estimate/clock_estimate.pdf) |
| How does bounded-counter CLOCK compare with an optimal offline cache? | Sharp finite miss maximum and classification of the first online anomalies | [Demand bounds](bounds/clock_bounds.pdf) |
| What does trace replay say about admission and prefetch? | Measured miss and inspection counts on public workloads, plus a separate metadata simulation | [Study](practice/clock_practice.pdf) and [literature](practice/literature.md) |
| How does FIFO compare? | Per-page upper bound and matching fixed-capacity construction | [FIFO companion](fifo/fifo_bound.pdf) |

For $M\ge (2+\sqrt{3})(m-1)$, the [extended large-gap proof](separation/extension.md) gives the exact formula $A(m,M)=M/(M-m+1)$. Outside that range it is enough to consider $M<4m$. Together with the finite formula this yields an exact algorithm fixed-parameter tractable in $m$. The worst-case bit complexity is $2^{O(m\log(m+1))}+\mathrm{poly}(\log M)$.

The finite-budget table covers 18 pairs. The [additional adjacent certificates](extremal/upper.txt) extend the exact ratio calculations through $(10,11)$. In particular, $A(5,6)=9/2$ and $A(6,7)=31/6$. The first now has an independent hand proof. The second uses a computer-assisted upper bound. The evidence includes lower witnesses, the programs to regenerate the inequalities and logs of the results. The full graph arrays are regenerated on demand. A general polynomial-time exact algorithm remains open here.

## Running the code

Use Python 3.10 or later with assertions enabled. The calculator uses exact rational arithmetic. The exact driver uses the one- and two-slot formulas, the large-gap formula, and precomputed values before invoking the graph solver. **The fallback enumerates states and is suitable only for small pairs.** For large close capacities, use the estimate command for a guaranteed interval.

```sh
python3 -B monotone/summarize_directory.py
python3 exact.py 9 10
python3 extremal/alphabet.py 27
python3 extremal/moving.py 25
python3 exact.py 101 374 --no-table
python3 adjacent/witness.py 100 100
python3 exact.py 128 512
python3 separation/budget.py 128 512 1000000
python3 estimate/clock_estimate.py 1024 1025
python3 finite/evaluate.py 6 7 1000000
python3 finite/formula.py 2 3 --trace --budget 20
bash check.sh
```

The budget example returns an exact maximum of 1,329,819 large misses for a million small misses. The [budget bound](separation/README.md#6-a-finite-budget-consequence) certifies a range of residues at every large gap. The program prints an interval when the endpoints do not coincide.

The offline smoke tests need Bash, Python, a C++17 compiler named g++ and a checkout that preserves symbolic links. They include an exact 5-to-6 graph check and replay both large lower witnesses. For the more expensive 6-to-7 upper bound and recurrence, follow [the regeneration instructions](finite/README.md). See the individual directories for PDF builds and full experiments.

The [trace workflow](practice/README.md) keeps external datasets and Linux sources out of the repository. The study uses a userspace harness and does not measure kernel latency. The mathematical results concern the stated model.

## Status

These are research drafts. The proofs are written in mathematics and the executable checks use Python, C and C++. There is no Lean formalization in this snapshot. Publication priority is unverified. Earlier notes record the state of the investigation at their writing. The adjacent and extended large-gap proofs sharpen the earlier estimates. The general hand bound is now $A(m,M)\le 1+(2m-3)/(M-m+1)$ for $m\ge5$.
