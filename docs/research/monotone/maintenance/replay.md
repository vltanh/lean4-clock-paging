# Maintenance replay

The exact packed implementation gave the **same miss counts and hand-probe counts** as the original full scan on all 42 combinations of trace, capacity and batch period. The first-touch implementations agreed with each other on all 42. Their replacement decisions generally differ from those of Batch CLOCK.

## Results

The table covers seven [public ARC traces](../../practice/README.md#inputs-and-attribution) at 4,096, 4,097 and 16,384 frames. Each row pools 36,304,911 requests. The rows labeled Scan implement the original Batch CLOCK rule with a full ordered traversal. The timing denominator is indicated in each column. A lower ratio is faster.

| Policy | Period | Misses | Change vs CLOCK-0 | Total / CLOCK-0 | Total / Scan | Boundary time / Scan | Median boundary p99 (µs) |
|---|---:|---:|---:|---:|---:|---:|---:|
| CLOCK-0 | N/A | 24,923,357 | N/A | 1.000 | N/A | N/A | N/A |
| LRU | N/A | 25,019,720 | +0.387% | 1.013 | N/A | N/A | N/A |
| Scan | 256 | 25,006,554 | +0.334% | 1.868 | 1.000 | 1.000 | 106.880 |
| Packed | 256 | 25,006,554 | +0.334% | 1.212 | 0.628 | 0.213 | 29.594 |
| First touch | 256 | 25,020,157 | +0.388% | 1.045 | 0.569 | 0.00071 | 0.130 |
| First touch with lazy reset | 256 | 25,020,157 | +0.388% | 1.105 | 0.634 | 0.00056 | 0.040 |
| Scan | 4,096 | 24,937,655 | +0.057% | 1.011 | 1.000 | 1.000 | 127.642 |
| Packed | 4,096 | 24,937,655 | +0.057% | 0.978 | 0.975 | 0.938 | 121.763 |
| First touch | 4,096 | 25,027,053 | +0.416% | 1.032 | 1.007 | 0.00125 | 0.311 |
| First touch with lazy reset | 4,096 | 25,027,053 | +0.416% | 1.018 | 1.003 | 0.00056 | 0.130 |

**Where it helps.** At period 256, packing reduced median paired boundary time by 78.7% and total time by 37.2% against Scan. Against CLOCK-0 it was still 21.2% slower. At period 4,096 the sweep savings were smaller and depended strongly on capacity. Median paired ratios need not multiply or equal ratios of medians.

| Period | Frames | Packed / Scan boundary time | Packed / Scan total time |
|---:|---:|---:|---:|
| 256 | 4,096 | 0.221 | 0.668 |
| 256 | 4,097 | 0.228 | 0.653 |
| 256 | 16,384 | 0.060 | 0.283 |
| 4,096 | 4,096 | 1.070 | 1.076 |
| 4,096 | 4,097 | 0.979 | 0.998 |
| 4,096 | 16,384 | 0.294 | 0.845 |

**What moved to the hit path.** At period 256, first touch performed 7,603,826 hit relinks. At period 4,096 it performed 5,272,149. Ordinary LRU performed 10,143,391. Packed and Scan did none on hits. The lazy reset version spends extra instructions on bitmap accesses. Its favorable boundary times alone do not justify choosing it. Several tiny reset measurements are near timer overhead. The experimental data do not reliably distinguish differences of a few percent in total time.

**Recommendation.** For a cache with stable frame indices and a fixed local hit mark, try the packed sweep first when the cache spans many batches. Keep one period across all capacities. Measure both sparse and dense phases. The ordinary first-touch bitmap is a reasonable comparison if an occasional hit-side list move is already safe. Only consider the lazy representation if a strict worst-case limit on boundary work is valuable. None of these measurements establishes a Linux throughput improvement.

## Measurement details

The [new harness](replay.cpp) uses a common ordered map of permuted identifiers to integer frame indices and identical frame arrays and links. It times the request loop including lookup, directory mutation, boundary checks, nested boundary timers, and instrumented replacement. No page bytes move. Trace decoding, allocation of the initial frame array, computing the common key permutation and final timing aggregation are outside the loop. The older [ordered-index experiment](../experiments.md) used iterators in map entries and more capacities. Compare timing ratios only within this new harness.

The input data are OLTP, P2, P3, P6, P7, P9 and P12, decoded as [in the earlier study](../../practice/README.md). Credit Nimrod Megiddo and Dharmendra S. Modha, [ARC: A Self-Tuning, Low Overhead Replacement Cache](https://www.usenix.org/legacy/events/fast03/tech/full_papers/megiddo/megiddo.pdf), FAST 2003. The six workstation traces are related and the data are exploratory. The periods were chosen to exercise sparse and dense sampling. At these capacities neither period can cause an overflow within a batch. Overflow behavior is checked independently by the small and randomized tests.

We used GCC 14.2.0 with C++17, -O3 -DNDEBUG on an AMD EPYC 9V74 host. Three complete runs rotate the order of variants. [results.csv](results.csv) records each deterministic column after cross-run equality checks, plus the per-column median across runs for total time, cumulative boundary time and nearest-rank p99 per configuration. Reported ratios are medians over the 21 paired configurations or the seven within one capacity. The p99 column is the median of per-configuration p99s. No I/O, concurrent access, hot-word contention, scheduler effects in a running kernel or eviction vetoes were modeled. The host was shared and scheduling noise is possible.

The diagnostic fields have specific meanings. Probes count hand skips and full victims. Moves count actual hit relinks for first touch and LRU, or boundary node moves for Scan and Packed. Marked counts the total resident marks processed at boundaries. Entries counts directory nodes walked by ordered sweeps. Words counts bulk bitmap enumeration passes in Packed, plain resets in First and barrier resets in Lazy. It excludes individual bit operations and the final bitmap clear in ordered scans. Radix counts the four placements per sorted entry, and dense counts fallbacks. These counters are not interchangeable estimates of CPU work.

## Reproduce

Run from `docs/research/`. The checks use local evidence.

```sh
bash check.sh
python3 -B monotone/maintenance/report.py
bash monotone/maintenance/run.sh
```

The last command expects the [decoded public inputs](../experiments.md) in the usual directory, or an absolute path as its argument. It replaces the CSV only after checking all three runs.

[verify.cpp](verify.cpp) tests all 4,096 six-request words on four keys and all 32 boundary choices at sizes 1–5. It compares the packed rule against the previous ordered implementation and the first-touch versions against a full-history oracle. It checks both sharpness constructions through size 80, distinguishing continuations for the probe lower bound, 1.1 million initializable bitmap operations, 60,000 additional requests exercising sparse and dense paths, and 16,000 requests at each capacity 1–40 with inclusion and LRU checks. The test binary passed AddressSanitizer and UndefinedBehaviorSanitizer with leak detection disabled because this host did not support LeakSanitizer under tracing. These tests supplement the arbitrary-capacity hand proofs.
