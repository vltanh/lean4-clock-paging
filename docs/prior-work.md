# Prior work on FIFO and CLOCK

[Manuscript, §2](paper/main.pdf#page=7) · [Results by section](results.md) · [Lean statements and proof scope](verification.md)

## Which costs are comparable?

Consider the same word at capacities $m=2$ and $M=3$, starting empty. With the bit clear on arrival, the largest ratio of total CLOCK faults is $3/2$. A single page can have an arbitrarily large ratio. Allowing the smaller cache to choose its victims offline gives a total ratio of $2$. These are different extrema even though the large cache has the same transition rule throughout. See Theorems 4.1 and 5.1 and Lemma 6.6 in the [manuscript](paper/main.pdf).

The survey compares results by policy, denominator, initial state, allowed request sequences and unit of cost. In particular, a competitive bound with an additive term can be silent about the first anomaly. A bad cycle can give a sharp limiting ratio without giving equality on any finite word.

## FIFO, from existence to size

| Source | What the result tells us | Connection to the manuscript |
|---|---|---|
| [Bélády, Nelson and Shedler, CACM, 1969](https://research.ibm.com/publications/an-anomaly-in-space-time-characteristics-of-certain-programs-running-in-a-paging-machine) | More frames can mean more faults on a fixed word. The FIFO existence criterion, restated in [Fornai and Iványi, Theorem 1](https://arxiv.org/pdf/1003.1336), is $M<2m-1$ when at least $M+1$ names are available. | For $d=M-m+1$, this is exactly when $K=\lfloor M/d\rfloor>1$. Theorem 3.1 bounds every page by $K$ separately. |
| [Fornai and Iványi, Acta Universitatis Sapientiae, Informatica, 2010](https://real.mtak.hu/22480/1/Fornaia.pdf), Lemmas 5–7 and §5 | A prepared cyclic scan on odd $N$ names at $(N-2,N-1)$ approaches $(N-1)/2$. Letting $N$ grow defeats a universal constant. Lemma 6 prepares a prescribed small order. The authors discuss maximality and the even case. | Lemmas 3.2 and 3.3 give a schedule and a preparation for general capacities. Corollary 3.4 optimizes over pairs. Theorem 3.7 allows losses within optimal periodic behavior. |
| [Mattson, Gecsei, Slutz and Traiger, IBM Systems Journal, 1970](https://doi.org/10.1147/sj.92.0078) | In a stack algorithm, resident sets are nested at each prefix. A large miss forces a small miss at that very request. | A bound on cumulative costs can hold without this pointwise property. Sections 21–25 ask what observations suffice to maintain inclusion. |
| [Sleator and Tarjan, CACM, 1985](https://perso.ens-lyon.fr/loris.marchal/docs-data-aware/sleator_tarjan_1985.pdf), Theorem 6 and the FIFO discussion | Online LRU and FIFO admit the classical resource-augmentation comparison $M/d$ against the offline optimum at $m$. | At $(4,5)$ the offline coefficient for FIFO is $5/2$. Against FIFO the coefficient is $2$. Taking a floor requires an argument about the smaller admissions. |

For $dK=M$ and $K\ge2$, Corollary 3.6 forces any optimal periodic FIFO orbit on $M+1$ names with positive miss counts to be a cyclic scan after deletion of common hits. This applies at the maximizing pair for odd $N\ge5$. In that reduced recurrent word the small victim has the latest next use among small residents. Inserting arbitrary common hits can change next-use times. The conclusion concerns the reduced word.

## Relative competitiveness and the cost of one page

[Reineke and Grund, LCTES, 2008](https://doi.org/10.1145/1375657.1375665) compare replacement policies through pairs of states up to renaming. [Kahlen and Reineke, RTAS, 2025, extended version](https://arxiv.org/pdf/2503.16588v3), Definitions 1 and 3 and Theorems 1 and 2, distinguish all misses from those charged to one block. For $M\ge m\ge2$, FIFO at $M$ has a finite total bound relative to LRU at $m$, but the block bound can fail even with additive slack.

The hit rule of the denominator is decisive. An LRU hit renews the page's position. A FIFO hit leaves its place in admission order unchanged. The latter property bounds how many different pages can occur during a small FIFO residency, the starting point of Theorem 3.1. In clear CLOCK a hit can keep the distinguished small page safe while the large hand repeatedly evicts it. Theorem 4.1 needs only $M+1$ names. Summing page inequalities with fixed nonnegative prices is valid for FIFO. Doing so for clear CLOCK would require a pagewise bound that fails.

Other comparisons change the input or objective. [Boyar, Favrholdt and Larsen, JCSS, 2007](https://doi.org/10.1016/j.jcss.2007.03.001) let each policy face its own worst permutation of a multiset. [Boyar, Gupta and Larsen, preprint](https://arxiv.org/abs/1305.0669) study differences normalized by sequence length on access graphs. The ratio here divides the costs of two runs in the same order. Both preparations and the final hits count.

## The insertion bit and the offline counterexample

[Corbató’s Multics memorandum, July 1968](https://people.csail.mit.edu/saltzer/Multics/Multics-Documents/M00s/M0104.pdf) describes a rotating pointer and sampled usage information. A modern description of CLOCK still needs to specify the incoming bit. That choice affects even the next replacement.

| Source | Convention or question | Consequence |
|---|---|---|
| [Bansal and Modha, FAST, 2004](https://www.usenix.org/legacy/events/fast04/tech/full_papers/bansal/bansal.pdf), CLOCK description | The baseline has a clear incoming page. A marked head moves to the rear with its bit cleared. CAR adds adaptive state. | Reading the ring from the hand gives the queue used by the Lean transition. |
| [Concurrent Programming with Harmony, Fig. 6.4](https://harmony.cs.cornell.edu/book/) | The bit assignment follows the conditional insertion, so even a faulting reference marks its page. | A witness from that branch tests marked CLOCK. It does not determine a clear-insertion bound. |
| [Peserico, STACS, 2019](https://doi.org/10.4230/LIPIcs.STACS.2019.56), Theorem 8 | The dynamic-capacity proof uses protection following an access, including the loading access. | A clear page can be removed on the hand's first return. |
| [Peserico and Scquizzato, preprint, 2026](https://arxiv.org/abs/2606.23955) | Newly created data may avoid a compulsory read. | Theorem 4.2 counts every first reference in both caches. This charge gives the lower bound on the first anomaly. |

[Consuegra et al., preprint, version 2, 2017](https://arxiv.org/pdf/1503.07624v2) specify unmarked admission in §2. Theorem 6 in §4.3 would give a competitive factor of two for equal capacities of two. The following test isolates the issue with that convention.

1. Start with `01`. The hand sees clear pages 0 and 1 in that order.
2. Repeat `12022101`. CLOCK pays six and returns to the same state. A comparator keeping 0 pays twice. Each of `120` and `22101` contains three names, so any legal two-frame comparator pays at least once on each segment.
3. After $t$ copies, CLOCK has cost $2+6t$ and the optimum is $2+2t$. The excess over twice the optimum is $2t-2$, which exceeds any fixed additive allowance.

The first request for 2 shows the problem with Lemma 4. After the offline update the comparator holds 0 and 2. The only CLOCK page outside it is marked page 1. Replacing clear 0 by clear 2 leaves page 1 at rank two in the order that puts clear pages first. The outside rank sum does not fall over the replacement. An [online discussion of CLOCK](https://algorithm.tamnd.com/clock/) records a related two-frame obstruction. This is a claim about the stated unmarked convention. The analysis does not infer an error in other policies covered by the preprint.

See the [word and offline minimum in Lean](../ClockPaging/Offline.lean), the [matching upper bound](../ClockPaging/OfflineBound.lean) and the [independent executable model](../scripts/manuscript/pages.py). The formal counterexample concerns the numerical inequality. The explanation of the rank step is a direct calculation in the preprint's notation.

## Graphs and exact budgets

| Method | Earlier work | Application or limit here |
|---|---|---|
| Symmetry and reachability | [Reineke and Grund](https://doi.org/10.1145/1375657.1375665) use paired states. [Monniaux and Touzeau](https://arxiv.org/abs/1811.01740v2) analyze possible hits and misses along paths in a program. | Sections 6 and 17 allow all words. A fresh name is available only if the alphabet permits it. At $(9,10)$ that test separates $123/16$ from $31/4$. |
| Sharding | [Reineke, dissertation, Theorem 6.10](https://www.rw.cdl.uni-saarland.de/people/reineke/private/publications/DissertationCachesInWCETAnalysis.pdf) uses a working set that fits one associativity and overflows another. | Section 20 tests simultaneous fit under old shards and overflow under a new shard, and supplies a converse bound under serial demand admission. |
| Cycle means | [Karp, Discrete Mathematics, 1978](https://doi.org/10.1016/0012-365X%2878%2990011-0) gives the classical cycle-mean characterization. | Counting one small miss per edge lets a cycle mean measure faults per small miss. Artificial returns in Theorem 17.2 carry the startup and terminal costs of finite paths. |
| Max-plus powers | [Sergeev and Schneider](https://arxiv.org/abs/0912.2534) analyze powers using critical components and periodicity. | Proposition 17.5 deals with the budget sequence. A computed identity on all retained coordinates certifies translation for later layers. Equal scalar differences on a short sample would be insufficient. |

[Cañones, Köpf and Reineke, LMCS, 2019, Theorem 7.2](https://lmcs.episciences.org/5253/pdf#page=13) use joint renaming in the study of timing leakage. A set of $m+M$ names suffices to describe a pair of configurations. The minimum alphabet for realizing an extremal walk is a separate question. For instance, when the union already fills the permitted alphabet, a transition requiring a page outside the union is unavailable. Section 18 uses this distinction to separate the adjacent values at $m=9$.

Polynomial time in the enumerated graph does not settle polynomial time in the capacities. The [budget programs](../scripts/manuscript/budgets/) test the vector identities. The [Lean proof at $(2,3)$](../ClockPaging/Pair.lean) checks a local potential inequality instead of relying on a saved run.

## Workloads, implementations and prevention

- [Nicola, Dan and Dias, IBM, 1992](https://research.ibm.com/publications/analysis-of-the-generalized-clock-buffer-replacement-scheme-for-database-transaction-processing) model generalized CLOCK under independent references. [Wang, Desnoyers and Van Houdt, preprint, 2026](https://arxiv.org/abs/2611.24549) use timer approximations under renewal traffic. These models target miss probabilities under a specified process. An extremal word need not be typical under either process.
- [CLOCK-Pro, USENIX, 2005](https://www.usenix.org/legacy/events/usenix05/tech/general/full_papers/jiang/jiang.pdf) tracks evicted pages and temperature. [SIEVE, NSDI, 2024](https://www.usenix.org/conference/nsdi24/presentation/zhang-yazhuo) inserts at a queue endpoint while the hand selects a victim. A single ring with insertion at the victim slot does not reproduce those states.
- [Qiu, Yang and Harchol-Balter, Queueing Systems, 2026](https://doi.org/10.1007/s11134-026-09986-1) relate throughput to hit costs and synchronization. The [Linux list replay](../scripts/manuscript/demand/results/isolated.csv) counts misses and inspections in a serial harness. [Zheng and Yang, preprint, 2026](https://arxiv.org/pdf/2609.30468), §§4 and 7.5, measure anomalies on miss-ratio curves. Inclusion is a stronger requirement on the resident sets at every prefix.
- [Varki, Result 6](https://www.cs.unh.edu/~varki/publication/2011-nov-sig.pdf) proves a stack property for fixed-degree StreamLRU with prefetch on access. [ScaleStore, SIGMOD, 2022](https://doi.org/10.1145/3514221.3526187) uses epochs and a sampled threshold. The Batch-LRU baseline in [Chen et al., PVLDB, Listing 2](https://www.pdl.cmu.edu/ftp/Storage/vldb26_lazyPromotion.pdf) schedules by insertions with a capacity-dependent interval. In §24 the common schedule counts requests. The word `12030` shows why synchrony matters when the interval varies with capacity.
- [Hall's theorem](https://doi.org/10.1112/jlms/s1-10.37.26) and [Glover's convex matching algorithm](https://doi.org/10.1002/nav.3800140304) apply to intervals of admissible ranks. Theorem 21.2 connects a static matching to the ability to maintain a recency guarantee after any continuation. [Karni and Schwartz](https://arxiv.org/abs/1703.00500) study infinity-norm covers from cyclic groups. [Schwartz and Vontobel](https://arxiv.org/abs/1609.05277) bound ball volumes for proportional radii. Unequal retention and staleness errors lead to asymmetric bands in §23.
- [Katoh and Goto](https://arxiv.org/abs/1709.08900) and [Hagerup](https://arxiv.org/abs/1711.00808) study initialization and choice dictionaries. The lower bounds in §25 restrict the hit path to setting a local bit. Extra summary writes change the information available at reset time.

## Related formalizations

The CSLib Frontier [FIFO development](https://www.cslib.io/cslib-frontier/CslibFrontier/DataStructure/Paging/FIFO.html) proves `fifoStrategy_isCompetitive` against an offline schedule at equal capacity. Its [resource-augmentation development](https://www.cslib.io/cslib-frontier/CslibFrontier/DataStructure/Paging/ResourceAugmentation.html) proves `lruFaults_empty_resource_augmented` for LRU. `ClockPaging` defines its own model using Lean and Std. Its admission log retains the page charged on every FIFO fault, and its CLOCK queue retains the bit and the hand order.

## Search scope and limits

The search on 19 December 2026 followed the manuscript's citations and checked publisher pages, available papers and preprints, arXiv full text, public source repositories, Palomar and theorem-prover documentation. Search families combined “Bélády anomaly”, “FIFO anomaly is unbounded”, “relative competitiveness”, “block-miss”, “CLOCK”, “second chance”, “unmarked”, “GCLOCK”, “max-plus”, “stack property”, “lazy promotion”, “permutation covering” and “initializable arrays”. Searches for formal proofs included Lean, CSLib, Isabelle/AFP and Coq. Screening favored the closest matching transitions and comparators, counterexamples, and methods used in the proofs.

The search did not locate a formalization with the same collection of statements. Indexing delays, unpublished developments and variant terminology limit that finding. No publication priority follows from it.
