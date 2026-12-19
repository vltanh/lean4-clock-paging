# Bélády’s anomaly for FIFO and CLOCK, in Lean 4

[![Lean Action CI](https://github.com/vltanh/lean4-clock-paging/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/vltanh/lean4-clock-paging/actions/workflows/lean.yml?query=branch%3Amain)

How much can a larger cache increase misses on the same requests? For FIFO, even the misses charged to one page $x$ obey a sharp bound. If $G_k^x$ counts them at capacity $k$, then for $1\le m<M$,

$$
G_M^x(w)\le\left\lfloor\frac{M}{M-m+1}\right\rfloor G_m^x(w).
$$

For **clear CLOCK**, one page can miss once at size $m$ and arbitrarily often at size $M$ whenever $m\ge2$. Total costs behave differently. Growing from two frames to three can multiply total misses by at most **$3/2$**. Finite words approach this factor. Against an optimal offline cache with two frames, two-frame CLOCK has sharp factor **$3$**.

[Manuscript (PDF)](docs/paper/main.pdf) · [Manuscript source](docs/paper/) · [Result index](docs/results.md)

![CLOCK on 01102332201. The two-frame cache misses six times. The three-frame cache misses seven times.](docs/figures/clock.svg)

*Each column gives the cache after a request, starting at the hand once full. A dot marks a page. On the first request for 3 the larger cache clears 0 and 1 and evicts 2. The smaller cache keeps 2, so only the larger cache misses in the highlighted column.*

## Definitions

Both caches start empty and serve the same serial requests to unit pages. A miss admits the requested page and costs one, including during filling. FIFO leaves the admission order unchanged on a hit. Clear CLOCK marks the page on a hit. On a full miss the hand clears and passes marked slots, replaces the first clear page, inserts with a clear bit and advances.

Write $G_k(w)$ for total misses. The worst ratio and the largest cost at a fixed small-cache budget are

$$
A(m,M)=\sup_{w\ne\varnothing}\frac{G_M(w)}{G_m(w)},\qquad
F(j)=\max_{G_m(w)=j} G_M(w).
$$

An offline demand cache knows the word and chooses its victim on each full miss. It retains its residents on a hit. [Cache models](ClockPaging/Defs.lean) · [Standalone statements](Palomar/Challenge.lean)

## Results

The [Challenge](Palomar/Challenge.lean) states the comparison targets in `ClockPagingChallenge`. The [Solution](Palomar/Solution.lean) derives them from the [Lean library](ClockPaging.lean). Let $K=\lfloor M/(M-m+1)\rfloor$ and $z_+=\max(z,0)$.

| Declaration | Statement |
| --- | --- |
| `fifo_pagewise`, `fifo_weighted`, `fifo_total` | The FIFO factor $K$ holds for every page, arbitrary natural page prices and total misses. |
| `fifo_strict` | For $K>1$ the total inequality is strict on every nonempty finite word. |
| `fifo_three_four_pages`, `fifo_three_four` | At $(3,4)$ one family on five names approaches two simultaneously on every page and in total. |
| `clock_one`, `clock_one_tight`, `clock_one_total` | With one small frame both clear CLOCK bounds are one. A single request attains equality. |
| `clock_separation` | For $2\le m<M$, any page $x$ and any $t\ge0$, a word on at most $M+1$ names gives page costs $1$ and $t+1$. |
| `clock_first_lower`, `clock_first_attain` | An increase is impossible through $M$ small faults. For $m\ge2$ the pair $(M+1,M+2)$ is attainable. |
| `offline_cycle`, `offline_not_two` | On `01` followed by $t$ copies of `12022101`, two-frame CLOCK costs $2+6t$ and the optimum costs $2+2t$. No additive constant rescues factor two. |
| `offline_upper`, `offline_attain`, `offline_ratio` | At optimal two-frame budget $j$, the maximum two-frame CLOCK cost is $j+2(j-2)_+$. Three names suffice. The sharp ratio is three. |
| `pair_exact` | At $(2,3)$ clear CLOCK has $F(j)=j+\lfloor(j-2)_+/2\rfloor$ and $A=3/2$. Four names attain every budget. |

The [full result index](docs/results.md) separates these proofs from the manuscript’s general sharpness results, counter variants, algorithms, experiments and prevention policies. For example, the paper identifies $(N-2,N-1)$ as the unique worst clear CLOCK pair on $N\ge4$ names. At $(9,10)$ the [finite certificates](docs/results.md#exact-values) give $123/16$ on eleven names and $31/4$ on twelve.

## Proof outline

During one small FIFO residency of $x$, at most $m-1$ further small misses can occur. Between consecutive large misses on $x$, the large queue admits at least $M$ distinct other names. At most $m-1$ were already in the small cache. Each gap consumes at least $M-m+1$ small misses, which gives the floor in the bound.

A CLOCK hit can protect $x$ in the small ring while a complete turn clears the larger ring and evicts $x$. For total misses at $(2,3)$, a potential on pairs of queues pays for the large misses, and periodic words realize the finite bound. The [verification guide](docs/verification.md) gives the proof dependencies and the direct arguments used for special cases.

| Stage | Lean |
| --- | --- |
| Count FIFO admissions and realize the sharp scan | [Fifo](ClockPaging/Fifo.lean), [FifoSharp](ClockPaging/FifoSharp.lean) |
| Track the hands and the distinguished page | [Run](ClockPaging/Run.lean), [Scan](ClockPaging/Scan.lean), [Small](ClockPaging/Small.lean), [Large](ClockPaging/Large.lean), [Separation](ClockPaging/Separation.lean) |
| Locate the first anomaly | [One](ClockPaging/One.lean), [First](ClockPaging/First.lean) |
| Compare with offline eviction and prove optimality | [Offline](ClockPaging/Offline.lean), [OfflineBound](ClockPaging/OfflineBound.lean) |
| Check the paired queue certificate and witnesses | [Pair](ClockPaging/Pair.lean) |

## Prior work

[Bélády, Nelson and Shedler](https://doi.org/10.1145/363011.363155) identified FIFO anomalies. [Fornai and Iványi](https://arxiv.org/abs/1003.1336) made the ratio unbounded by varying the capacities. [Kahlen and Reineke](https://arxiv.org/pdf/2503.16588v3) distinguish total and block misses when policies differ. The offline witness above contradicts [Consuegra et al., Theorem 6](https://arxiv.org/pdf/1503.07624v2) under their unmarked admission rule. [Literature and formal precedents](docs/prior-work.md)

## Verification

Lean is pinned to `v4.37.0-rc2`. The proof library uses Std. Run from the repository root with Python 3.10 or later, PyYAML, Bash and a C++17 compiler. Comparator uses Bubblewrap on Linux. [Verification guide](docs/verification.md)

```sh
lake build
bash scripts/check.sh
lake env lean scripts/Audit.lean
python3 scripts/check_sync.py
lake env lake comparator --config=Palomar/comparator.json
```

[Comparator configuration](Palomar/comparator.json) · [Palomar metadata](Palomar/formalization.yaml) · [Manual preflight](.github/workflows/palomar-preflight.yml)

## Layout

```text
ClockPaging/  definitions, FIFO bounds, CLOCK witnesses and finite proofs
Palomar/      Challenge, Solution, Comparator configuration and metadata
docs/         manuscript, figures, results, prior work and companion studies
scripts/      axiom audit, statement checks and reproducible computations
```

[Library entry point](ClockPaging.lean) · [Repository guide](docs/layout.md)

## Credits

The-Anh Vu-Le maintains the repository. [Credits and review scope](docs/CREDITS.md)

## License

[Apache-2.0](LICENSE) covers the original material. The Linux adapters in [the manuscript experiments](scripts/manuscript/demand/kernel_shim.c) and [the trace study](docs/research/practice/kernel_shim.c) retain their GPL-2.0-only notices.
