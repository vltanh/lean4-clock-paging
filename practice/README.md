# CLOCK in practice

Read clock_practice.pdf first. The original [CLOCK](../bounds/clock_bounds.pdf) and [FIFO](../fifo/fifo_bound.pdf) notes are included. Section 5 in the new study sharpens the scan-work bound in the earlier CLOCK note. The exact ratio for two CLOCK capacities is still unresolved in general.

## Apply the comparison to your trace

Run Python 3 without optimization from this directory. The small calculator requires only the standard library.

```sh
python3 decide.py example.txt 2 3 --miss-price 50
python3 decide.py trace.txt 4096 4097 8192
```

The second example expects your own local trace.txt with one equal-sized page ID per line, in arrival order. No headers, time fields or sizes. The example file is a generated worst case. For the two-slot example there are eight optimal misses and twenty clear CLOCK misses.

The optional price is the marginal cost of a miss divided by the cost of a hand inspection. The value 50 is illustrative. The proxy adds this price times misses to inspections. It omits hit-path work, queueing, pinning, overlap and storage effects. It cannot compare total latency without calibration. Keep workload phases separate and hold out a later interval before acting on a policy choice. All comparisons start empty. A trace of cache misses alone cannot reconstruct cache hits. Record all logical accesses at the boundary being studied. Use an anonymous stable ID per unit-sized object.

## Reproduce the evidence

The aggregate CSVs are included, so comparing them and checking the theorem requires no network access.

```sh
python3 analyze.py
python3 joint.py
python3 study.py
```

Use Python 3.10 or later with pandas, Matplotlib and ReportLab for the full study. joint.py needs only the standard library. The PDF uses IBM Plex Sans where available and otherwise DejaVu Sans. The render can reflow with different fonts. The included PDF was visually checked with IBM Plex Sans.

To reproduce the trace simulations, obtain the public inputs identified below. Read their terms and retain the ARC citation. The fetching script uses the published file URLs and verifies SHA-256 before writing new files. Source files were obtained using the GitHub connector during this study. Its copies matched all the listed hashes. The standalone downloader was tested for existing verified files. Upstream availability may change.

```sh
python3 fetch_inputs.py
bash reproduce.sh
```

The shell workflow targets a little-endian Linux machine with Bash, Python, cc, g++ with C++17, GNU coreutils, xargs, sed and zstd. It overwrites generated results in this directory. It needs no kernel build, administrator access or device changes. Kernel source remains external. No running kernel was instrumented. The script runs a linked-list shim with the actual serial ring functions compiled from Linux v6.18. If using a different kernel source revision, the hash check will stop the comparison.

## Inputs and attribution

- The seven primary input files come from the [ARC archive and format notes](https://github.com/moka-rs/cache-trace/blob/main/arc/README.md). Cite **Nimrod Megiddo and Dharmendra S. Modha, [ARC: A Self-Tuning, Low Overhead Replacement Cache](https://www.usenix.org/legacy/events/fast03/tech/full_papers/megiddo/megiddo.pdf), FAST 2003, pp. 115–130**. OLTP, P2, P3, P6, P7, P9 and P12 were checked against the reported original block counts. Partial downloads were excluded. The six P traces are related workstation workloads and are not six different workload classes.
- The [libCacheSim sample](https://github.com/1a1a11a/libCacheSim/tree/develop/data) is used only for correctness checks. The repository cautions against ranking policies by its sample traces. The vSCSI v1 record is decoded as little-endian. We use READ(10) operations, a 512-byte logical sector and request lengths in bytes. The assumed sector mapping is not needed for the primary results.
- [Linux v6.18 dm-bufio](https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-bufio.c) supplies the real ring functions. The Git blob is e6d28be11c5c6ce791405a733eea3ccc8f37a58a. The driver file is fetched separately and the generated userspace executable remains local. The test adapter is GPL-2.0-only.
- The [v6.18 dm-verity target](https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-verity-target.c) supplies the metadata access pattern, Git blob 66a00a8ccb398b6bcd9cfe09ab9bbf7f94f29b1c. The cached-block test follows the [December 2026 Eric Biggers submission](https://lore.kernel.org/dm-devel/20261207052524.8555-1-ebiggers@kernel.org/) ([archive mirror](https://lore-kernel.gnuweeb.org/dm-devel/20261207052524.8555-1-ebiggers%40kernel.org/)). We modeled that logic independently, with no assumption of upstream acceptance.

## What the files measure

- prep.py converts raw requests to inclusive logical page intervals. OLTP keeps native page IDs. P traces use floor(start / 8) through floor((start + count − 1) / 8). The first and last partial pages each count once. An interval within a single page generates one request.
- ring.h implements the CLOCK array and checks conservation of credits. replay.cpp computes misses and scan work at each capacity. It uses independent ordered sets for LRU and MIN. MIN evicts the page with the most distant next use. Its future is computed over the complete trace.
- results/pages.csv includes n references, unique pages, pct of the footprint, slots K, total miss, misses after the first floor(n/5) requests without a reset, total full-cache inspections (ticks), actual increments on hits, and nearest-rank p99 and max per eviction. Blanks mean the inspection metric does not apply. FIFO uses zero starting credit and zero cap. Clear and marked start at zero and one, both capped at one. Cap2 and cap5 start at one. Every comparison assumes a mandatory insertion.
- results/sizes.csv has neighboring sizes and exact doublings. results/native.csv repeats the workstation tests using the original blocks. results/admission.csv lists conditional break-even prices. Empty price cells mean clear insertion won on both counts. results/comparisons.csv reports distribution summaries. Medians use per-pair relative changes 100 × (candidate / comparator − 1). These are descriptive results with no independence or significance claim.
- metadata.cpp projects workstation ranges to metadata cache requests, with a separate 32 GiB Cloud example and 8 GiB controls. The checks use successful serial accesses. Time, real data, actual digest computation, scheduler overhead and physical I/O are absent. A verified bit records only whether a path has been walked. No verification decision in an actual system is changed.
- results/metadata.csv uses width in metadata blocks. Width 64 means aligned 256 KiB clusters. Width 1 preserves the exact requested ranges without alignment. Width 0 is a hypothetical no-prefetch control. It differs from the kernel parameter value zero, which corresponds to width 1. Gate 1 enables the cached-block check. The admission bit is b. Promote 0 suppresses marking on a speculative hit. Late 0 completes prefetch before that request’s demand. Late 1 performs previously scheduled prefetch after that demand. Neither order represents the entire asynchronous pipeline.
- The checks, prefetch and demand fields count logical probes and sum to probes in analyze.py. The gate lookup can itself mark a hit. A load is a new insertion from prefetch or demand. pf_used counts prefetched insertions touched by demand before eviction or trace end. leaves counts required leaf blocks at each input range. absent counts those absent before that range’s work begins. walks counts full path traversals. unverified counts verification events at all levels.
- Mode 0 uses fixed aligned clusters. Exploratory modes 1 and 2 run after the cached-block check, use forward expansion only when the previous range ends just before the current one, and add at most 63 blocks. Mode 1 uses all 63 when in bounds. Mode 2 starts with no credit, earns one per newly verified leaf and charges one per extra probe, capped at 63 credits. At every prefix its extra probes cannot exceed earned credits. This is a bound on speculative attempts, not a guarantee about misses or latency. In the tested settings it failed to beat the simpler baseline consistently.
- Controls each use 131,072 single-page requests on an 8 GiB image. Sequential walks upward from zero. Random uses the C++ mt19937 generator seeded with 42 and reduces each draw modulo 2^21.
- verify_linux.sh checks every clear-bit transition and cumulative scan count against the upstream list code, using all-eligible predicates, userspace atomics and no active iterators. results/verified_linux.txt contains trace name, percentage, requests, misses and inspections. The clear-bit metadata paths are additionally checked on the Cloud sample. The adaptive model, the gate itself and the actual kernel’s concurrent replacement and I/O paths were not executed in-kernel.
- joint.py searches canonical state graphs without using the generator for the upper-bound tests. It maximizes misses, inspections and their sum independently. The generator is checked against farthest-in-future replay and a separate queue implementation. Results are saved in results/joint.txt.

## Further reading and study limits

See [literature.md](literature.md) for the source audit. The PostgreSQL evidence comes from [buffer access](https://doxygen.postgresql.org/bufmgr_8c_source.html), [the counter cap](https://doxygen.postgresql.org/buf__internals_8h_source.html), and [victim selection](https://doxygen.postgresql.org/freelist_8c_source.html). The practical recommendation is a controlled test. The traces exclude production writeback, page weighting by miss cost and observed latency. No setting should be chosen solely from the adversarial ratio.
