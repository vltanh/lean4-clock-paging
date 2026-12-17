# What a cache hit reveals

[Read the preprint](clock-paging.pdf) · [LaTeX](clock-paging.tex) · [Implementation](../monotone/maintenance/cache.h) · [Literature audit](../monotone/maintenance/novelty.md)

The paper asks how close a cache can stay to LRU when hits reveal only a set of names or their first appearances. The model is serial unit-page demand paging from empty. In the implementation comparisons the directory and doubly linked ring are already available.

| Part | Result | How to check |
|---|---|---|
| Sections 2–5 | Exact recency offsets for both observation models at every fixed capacity and batch length. The two unrefined families are inclusive across all capacities and attain the offsets for periods at most capacity. | [Finite refinement check](verify.py) and [policy oracle](../monotone/maintenance/verify.cpp) |
| Sections 6–8 | Fixed local marks force at least one word scan in the worst case per boundary for exact Batch CLOCK. A separate bound uses only the recency guarantee. | [Distinguishing continuations](verify.py) and [implementation](../monotone/maintenance/cache.h) |
| Sections 9–12 | Insertion counterexample, timing comparisons, disagreement with LRU and limitations. | [Run data](evidence), [audit](trace_audit.cpp) and [timing harness](../monotone/maintenance/replay.cpp) |
| Appendices A and B | A cold-start construction giving asymptotically linear adjacent amplification for ordinary CLOCK-0, and a finite exact algorithm. | [Witnesses](../adjacent/witness.py), [stronger hand bounds](../adjacent/README.md), [compressed computation](../finite/README.md) and [large-gap proof](../separation/extension.md) |

For periods longer than the capacity, the fixed-capacity proof refines the batch on misses. This may diverge across capacities. The replay uses the unrefined policies. The measurements cover serial metadata costs and exclude I/O, parallel execution and kernel reclaim.

## Build and check offline

From this directory run the following commands. The figure PDFs are checked in. The first command needs Python 3.10 or newer with assertions enabled. The PDF build needs GNU Make and a standard TeX Live installation with pdfLaTeX, recommended and extra LaTeX packages, and Palatino, Helvetica, Courier and AMS font support.

```sh
make check
make pdf
```

To redraw the two vector figures, install Python ReportLab with its bundled Bitstream Vera fonts, run `make figures`, then `make pdf`. Run `bash check.sh` from the repository root for the broader offline suite. It also compiles the rank audit. The larger 6-to-7 upper certificate has [separate instructions](../finite/README.md).

## Evidence

The three files `evidence/run{0,1,2}.csv` are original rotated timing runs. The checks reconstruct [results.csv](../monotone/maintenance/results.csv) byte for byte. They also compare [decisions.csv](evidence/decisions.csv) with the corresponding miss counts. Each of 84 rows gives one trace, capacity, period and rule. The extra and saved columns count opposite directions of disagreement with LRU. The band column counts eligible requests by pre-request rank. The audit uses the lazy implementation for the first-touch rule.

To rerun the untimed audit, supply the seven decoded ARC inputs in a single directory on a little-endian system with GCC and C++17. They are external to this repository. Follow the [input notes and attribution](../practice/README.md#inputs-and-attribution). The shared fetch script also retrieves inputs for the other studies. Decoding needs the zstd executable.

```sh
(cd ../practice && python3 fetch_inputs.py && python3 prep.py OLTP P2 P3 P6 P7 P9 P12)
make audit
```

With existing decoded inputs, use `make audit TRACES=/absolute/path/to/decoded`. This verifies each request and compares the resulting CSV with the archived counts. For new timings, write to a temporary directory so that the original records remain intact.

```sh
work=$(mktemp -d)
g++ -std=c++17 -O3 -DNDEBUG ../monotone/maintenance/replay.cpp -o "$work/replay"
for i in 0 1 2; do
    "$work/replay" ../practice/decoded "$i" > "$work/$i.csv"
done
python3 -B ../monotone/maintenance/report.py "$work" > "$work/results.csv"
echo "$work/results.csv"
```

Wall-clock measurements depend on the environment. The archive reports medians of paired ratios, with equal weight per trace and capacity. Pooled counts are weighted by request count. Comparisons share inputs and are descriptive.

## Status

Research preprint dated 17 December 2026. No authorship or venue is assigned. The results are hand arguments with executable checks. Publication priority and independent review are outstanding.
