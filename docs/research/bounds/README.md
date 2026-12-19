# CLOCK worst cases

Start with clock_bounds.pdf or its Markdown equivalent. Sections 1–3 compare bounded generalized CLOCK to an optimal offline cache. Sections 4–5 classify when two different capacities running the same policy can exhibit Bélády’s anomaly. Sections 6–7 give a sustained lower bound with clear-bit admission. Section 8 covers implementation assumptions, checks and prior work.

All costs are counts of requests that miss. The cache starts empty and uses a single fixed-capacity ring. Every entry is eligible for replacement. A new page has counter b, a hit adds one up to C, and the hand decrements positive counters until it finds a zero. These are userspace simulations. The trace costs are neither kernel measurements nor estimates of execution time. The two-size sharp multiplier remains undetermined in general.

## Running

Use Python 3.9 or later. The simulator and generator use the standard library. Running the checks also requires a C11 compiler named cc. Run from the extracted directory.

```sh
python3 demo.py first 2 100
python3 demo.py first 3 4 --b 1 --cap 1
python3 demo.py rounds 32 33 --rounds 2000
python3 demo.py opt 2 2 --b 0 --cap 1 --budget 8
python3 demo.py opt 128 128 --b 1 --cap 5 --budget 130
python3 verify.py
```

- The first size m is the smaller cache or the optimal offline comparator. The second M is CLOCK capacity. The default b is zero and C is one.
- The first mode minimizes small cache misses needed to see an anomaly. Its traces may contain redundant hits. Use C at least one and m less than M. The program reports an error if no anomaly is possible.
- The rounds mode uses b = 0, C = 1 and m at least two. The suffix ratio excludes the prefix. The cold totals include every request. Preparing the requested pair of ring orders can be expensive and the example implementation stores the request list in memory.
- The opt mode uses an offline miss count as the budget, with m at most M. The cap can be zero for FIFO. By default the CLI checks the constructed word with farthest-in-future replacement.
- Append --emit to any example to output just the page IDs, one per line. IDs range from 0 through M. The example below feeds the C ring simulation.

```sh
cc -std=c11 -O2 replay.c -o ring
python3 demo.py first 2 100 --emit > trace.txt
(printf '2 100 '; wc -l < trace.txt; cat trace.txt) | ./ring
```

Expect 101 and 102. The C program accepts a sequence of cases, each with m, M, the request count, then that many numeric IDs separated by whitespace. Use this C implementation for clear-bit CLOCK only. Each line of output gives the small and large miss counts.

## Validation

- clocks.py implements an array ring, a separate offline replay, the finite formula and generators.
- verify.py checks the optimized offline result on 31,416 request sequences, then 13,206 first-anomaly witnesses. It compares repeated constructions for all 496 pairs from 2 through 33 and invokes the independent linked-list implementation in replay.c on 1,498 traces. Run Python with assertions enabled.
- A separate dynamic program in verify.py maximizes CLOCK misses over words and legal comparator decisions at each fixed cost. It keeps exact best values under page renaming. Agreement at every budget through ten and the matching MIN replays test the offline formula. The search covers all m through M, M through four, caps zero through three, and every admissible b. It does not use the witness generator.
- checks.txt records the run. The mathematical proofs are in the note. The veto variation in Section 8 is a separate theoretical upper bound.
- To rebuild the note, use python3 typeset.py with ReportLab and Matplotlib. The script reads note.in and writes both formats. It uses IBM Plex Sans where available and otherwise DejaVu Sans. Fallback fonts may change the layout.

## Sources

1. [Nicola, Dan and Dias, Analysis of the Generalized Clock Buffer Replacement Scheme for Database Transaction Processing](https://www.csd.uoc.gr/~hy460/pdf/p35-nicola.pdf)
2. [Fornai and Iványi, FIFO anomaly is unbounded](https://arxiv.org/pdf/1003.1336)
3. [Linux dm-bufio.c, especially lru_insert, lru_reference and lru_evict](https://codebrowser.dev/linux/linux/drivers/md/dm-bufio.c.html#109)
4. PostgreSQL [bufmgr.c](https://doxygen.postgresql.org/bufmgr_8c_source.html), [freelist.c](https://doxygen.postgresql.org/freelist_8c_source.html) and [buf_internals.h](https://doxygen.postgresql.org/buf__internals_8h_source.html). Pinned buffers, special strategies and concurrency affect the actual system.
5. [Consuegra et al., Analyzing Adaptive Cache Replacement Strategies](https://arxiv.org/pdf/1503.07624), version 2, Sections 2 and 4.3. The counterexample in the note addresses clear admission as defined in the preprint.
6. [Algorithm, CLOCK algorithm, Pitfalls](https://algorithm.tamnd.com/clock/). This page independently gives a two-slot counterexample.

The note presents derivations and reproducible evidence. Priority has not been established.
