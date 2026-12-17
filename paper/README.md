# What a cache hit reveals

[Read the preprint](clock-paging.pdf) · [LaTeX](clock-paging.tex) · [Implementation](../monotone/maintenance/cache.h) · [Literature audit](../monotone/maintenance/novelty.md)

## Sharp recency guarantees for batched paging

**Theorem 1** characterizes the information needed to guarantee $L_{k-a}\subseteq S_k\subseteq L_{k+b}$ after every prefix, where $L_j$ is the set of the latest $j$ distinct pages. For each summary, match the touched names to positions in a common order. A name with possible ranks from $\ell$ to $u$ must get a position in $[u-b,\ell+a]$. A missing matching gives a finite counterexample for every policy with the specified information restriction.

**Theorem 4** gives the exact tradeoff when only the first $h$ occurrences of each name are visible. For example, with ten requests, ten frames and $h=2$, the sharp choices are $(3,4)$ and $(4,3)$. The guarantee $(3,3)$ is impossible. **Corollary 5** identifies a permutation covering number with the smallest number of distinguishable boundary states given a fixed initial state and touched set.

The general construction can keep exact recency temporarily and use a summary at the boundary. This closes the previous question about simultaneous optimality for unordered and first-touch summaries, even for batches longer than the capacity. Actual one-bit rings can require a weaker guarantee when a batch overflows. The measurements concern the two rings in the regime without overflow.

| Part | Scope | Reproduction |
|---|---|---|
| Sections 1–4 | Necessary and sufficient matching test, inclusive construction and finite obstruction | [Joint cache and permutation tests](summary_check.py) |
| Sections 5–8 | Tradeoff for arbitrary hit limits, rank computation and number of states | [Enumeration and independent subset optimization](summary_check.py) |
| Sections 9–12 | Two one-bit rings and lower bounds on fixed local flag access | [Implementation](../monotone/maintenance/cache.h), [oracle](../monotone/maintenance/verify.cpp) and [probe tests](verify.py) |
| Sections 13–14 | Timings and differences from LRU by request | [Run data](evidence), [rank audit](trace_audit.cpp) and [harness](../monotone/maintenance/replay.cpp) |
| Sections 15–16 | Related work, conclusions and four open questions | [Prior work and scope](../monotone/maintenance/novelty.md) |
| Appendices A–C | Insertion obstruction, adjacent amplification and exact finite calculation | [Witnesses](../adjacent/witness.py), [stronger bounds](../adjacent/README.md), [graph computation](../finite/README.md) and [large gaps](../separation/extension.md) |

## Build and check offline

From this directory run the following commands. The figure PDFs are checked in. The first command needs Python 3.10 or newer with assertions enabled. The PDF build needs GNU Make and a standard TeX Live installation with pdfLaTeX, recommended and extra LaTeX packages, and Palatino, Helvetica, Courier and AMS font support.

```sh
make check
make pdf
```

The summary checker compares 470,653 records through batch length ten and hit limit five. It checks matching against subset dynamic programming and the formula against every feasible error pair in that range. It also tests 46,233 permutations and 59,796 joint transitions over four names. The independent test in [verify.py](verify.py) retains the older fixed-capacity refinement as a regression test.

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
