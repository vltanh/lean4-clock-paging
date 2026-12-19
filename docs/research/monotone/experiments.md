# Replay and reproduction

We compared the implementations on seven public traces, each replayed from empty at 1,024, 2,048, 4,096, 4,097, 8,192 and 16,384 slots. There were 12,101,637 source requests and 72,609,822 requests per policy across capacities. Each run uses a fixed parameter across all capacities. No experiment supplied an external page fault stream as a substitute for the reference stream.

The seven traces are OLTP, P2, P3, P6, P7, P9 and P12. See the [input manifest and format](../practice/README.md#inputs-and-attribution). Credit Nimrod Megiddo and Dharmendra S. Modha, [ARC: A Self-Tuning, Low Overhead Replacement Cache](https://www.usenix.org/legacy/events/fast03/tech/full_papers/megiddo/megiddo.pdf), FAST 2003, pp. 115–130. The six workstation traces are related. No raw trace or kernel source is redistributed.

## Same ordered index

[directory.cpp](directory.cpp) uses a C++ ordered map keyed by a fixed bijection of original page IDs, computed before timing. CLOCK-0 and Batch CLOCK use the very same node layout, previous and next iterators, one logical bit and a hand. The ordered-only variant removes the list. Each map iterator remains valid until that entry is removed. The prototypes use a C++ bool for the bit in all three cases. [directory.csv](directory.csv) includes the measured work at every size.

| Policy | Period | Total misses | Change | Wins / losses | Median time ratio | Visits / request |
|---|---:|---:|---:|---:|---:|---:|
| CLOCK-0 | N/A | 53,596,624 | N/A | N/A | 1.000 | 0.923 |
| Batch CLOCK | 4,096 | 54,149,184 | +1.031% | 15 / 27 | 1.097 | 2.339 |
| Batch CLOCK | 16,384 | 55,551,992 | +3.648% | 7 / 35 | 0.788 | 1.350 |
| Ordered only | 4,096 | 57,402,022 | +7.100% | 10 / 32 | 1.027 | 2.521 |
| Ordered only | 16,384 | 56,239,016 | +4.930% | 6 / 36 | 0.725 | 1.242 |

Visits count victim and skipped nodes plus boundary traversal, excluding map operations and pointer writes. Overflow counts full misses when every resident has been touched this batch. A period at most capacity rules these out. Large periods can repeatedly evict the minimum key, which can make directory operations cheap but lose hits. With period 4,096 the relative total miss change for Batch CLOCK at the six increasing capacities was +4.026%, +1.183%, −0.195%, −0.195%, +0.103% and +0.871%. The result at 4,096 and 4,097 is a useful adjacent-size test. These data do not support a universal performance win.

## Dense lookup experiments

[replay.cpp](replay.cpp) uses array lookup on identifiers numbered by first occurrence, with packed reference bits for the fully associative policies. Split pairs uses hash placement directly. This changes the directory cost, so compare only within this table. See [results.csv](results.csv) and [the algorithms](alternatives.md).

| Policy | Parameter | Misses | Change vs CLOCK-0 | Wins / losses | Median time ratio |
|---|---:|---:|---:|---:|---:|
| CLOCK-0 | N/A | 53,596,624 | N/A | N/A | 1.000 |
| CLOCK-1 | N/A | 53,988,291 | +0.731% | 16 / 26 | 1.571 |
| Rank | 16,384 | 57,472,719 | +7.232% | 6 / 36 | 0.980 |
| Two probes | 16,384 | 53,697,184 | +0.188% | 20 / 22 | 1.644 |
| Three probes | 16,384 | 53,627,512 | +0.058% | 17 / 25 | 1.860 |
| Four probes | 16,384 | 53,885,648 | +0.539% | 17 / 25 | 2.008 |
| Split pairs | N/A | 54,351,535 | +1.409% | 19 / 23 | 2.023 |
| Array epoch | 1,024 | 53,687,952 | +0.170% | 17 / 25 | 19.719 |
| Array epoch | 16,384 | 56,098,093 | +4.667% | 5 / 37 | 6.273 |

The rank probes and shift parameters are exploratory. We tried alternatives on the same data. There is no held-out performance result. Counters are implementation diagnostics. Inspections are candidate checks, flips are changes of logical bits and moves count handle assignments for rotations or exchanges. Ordinary replacements are included in the rank assignments. Maintenance is array rebuild work. Overflow denotes a full miss with no positive rank selected, or use of the epoch churn slot, depending on the policy.

## Interpretation and checks

Each timing is the median of three instrumented serial replays on an AMD EPYC 9V74 virtualized host using GCC 14.2.0, C++17, -O3 -DNDEBUG. Timers cover the request loop and boundary work. Construction, trace decoding and destruction are outside the timed section. Timing ratios are the median of the 42 paired ratios to that harness's CLOCK-0. Miss changes use pooled counts. No per-pair miss ties occurred against the baseline. Execution order was fixed, runs were not isolated from other host activity, and the measurements omit I/O, concurrent hits, page faults, pinning, writeback, synchronization and pause distributions. Sub-unit simulator ratios do not establish a production speedup.

For deployment evaluation start with an existing ordered, serial cache and a common logical batch signal. Record cycles per lookup, high-percentile boundary stalls and miss penalties on held-out traffic. A Linux replacement recommendation would require modeling eligibility and concurrency first. Keep conventional CLOCK when the existing hit path and lack of scheduled maintenance are hard requirements.

From `docs/research/`, no input downloads are needed for the proof checks or recorded data.

```sh
bash check.sh
python3 -B monotone/summarize_directory.py
python3 monotone/summarize.py
```

The ordered tests cover all 4,096 six-request words on four keys with all 32 boundary choices across capacities 1–5, plus 36,000 random requests at each capacity 1–34. They check both timestamp oracles, a separate CLOCK baseline, inclusion, work bounds and the LRU comparison. The two sharpness constructions run through capacity 64. The other policies use all 16,384 seven-request words with 64 boundary choices each across capacities 1–5, and another 36,000 requests per capacity 1–34. The adaptive admission test checks 2,048 binary decision sequences at each of three and four slots. Finite checks supplement the proofs.

To regenerate from the public inputs, follow [the trace terms and dependencies](../practice/README.md) and run the following. The final command replaces the two CSVs after checking deterministic columns across runs and verifying all sizes. With an existing decoded directory, pass its absolute path to the script instead.

```sh
(cd practice && python3 fetch_inputs.py && python3 prep.py OLTP P2 P3 P6 P7 P9 P12)
bash monotone/run.sh
```
