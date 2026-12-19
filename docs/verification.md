# Verification

## Lean

From the repository root use Elan, Bash, Python 3.10 or later, PyYAML and Bubblewrap on Linux. The [toolchain](../lean-toolchain) pins Lean to `v4.37.0-rc2`. The [Lake manifest](../lake-manifest.json) has no external package dependencies.

| Command | Check |
| --- | --- |
| `lake build` | Compile [ClockPaging](../ClockPaging.lean) and the Palomar modules. |
| `bash scripts/check.sh` | Check manuscript coverage, witnesses, budget rows, the paired transition table and the introductory diagram. Run the independent finite tests. |
| `lake env lean scripts/Audit.lean` | Inspect the library and Solution, including private proof bodies, and write `.lake/route_deps.tsv`. |
| `python3 scripts/check_sync.py` | Compare definitions, signatures, alignment, imported modules, proof dependencies and local links. Run the audit first. |
| `lake env lake comparator --config=Palomar/comparator.json` | Compare the independent statements and replay the solution with Lean and NanoDa. |

The audit rejects an import of the Challenge and any axiom dependency outside `propext`, `Classical.choice` and `Quot.sound`. The [Challenge](../Palomar/Challenge.lean) imports Std and uses intentional `sorry` placeholders. The [Solution](../Palomar/Solution.lean) imports the proof library. No result from prior work is assumed in the proofs. The manuscript's use of results such as Hall's theorem lies outside the Lean comparison.

For an additional kernel check, export the Solution targets to con-ron on a toolchain providing the executables.

```sh
mapfile -t targets < <(python3 -c 'import json; print(*json.load(open("Palomar/comparator.json"))["theorem_names"], sep="\n")')
lake env leanexport Palomar.Solution -- "${targets[@]}" > .lake/solution.ndjson
lake env con-ron --jobs=4 .lake/solution.ndjson
```

## Palomar

| Field | Value |
| --- | --- |
| Project root | `.` |
| Comparator configuration | [Palomar/comparator.json](../Palomar/comparator.json) |
| Formalization metadata | [Palomar/formalization.yaml](../Palomar/formalization.yaml) |
| Statement module | `Palomar.Challenge` |
| Proof module | `Palomar.Solution` |
| Declaration namespace | `ClockPagingChallenge` |

The [manual preflight](../.github/workflows/palomar-preflight.yml) pins the [Palomar verifier](https://github.com/PalomarRegistry/PalomarSubmission/tree/376657d4d8127a301358b3f10bbcf535307ef954). A hosted run needs the exact commit to be publicly accessible. The authorization field describes a responsible author or maintainer.

## Scope and definitions

The [result map](results.md#lean-comparison) lists the mathematical claims covered by the comparison. Page names are natural numbers. Every finite alphabet admits distinct natural labels. The transitions use only equality of names. A statement on at most $n$ names has a witness in a specified interval of length $n$.

- [FIFO](../ClockPaging/Defs.lean) stores every admission, newest first. Taking the first $k$ gives exactly the current residents. The suffix affects counts but cannot affect future hits. A fixed natural price is summed over admissions, allowing zero prices. Theorem 3.1 in the paper allows arbitrary nonnegative real prices.
- [Clear CLOCK](../ClockPaging/Defs.lean) uses a list of occupied slots. Filling appends a clear entry. In a full ring the marked prefix moves behind the remaining slots with its bits cleared. If every entry is marked, this leaves the original head first and clear. Removing the head and appending the new entry advances the hand.
- [Offline cost](../ClockPaging/Defs.lean) is a relation between a word and the possible costs of demand schedules. The upper bound quantifies over all legal schedules. A lower witness proves feasibility at the claimed budget and rules out every smaller cost.
- Subtraction and division of naturals implement positive parts and floors. An upper ratio $a/b$ is tested as $bG_M\le aG_m$ for natural $a,b$. At $b=0$ both sides of the upper-bound characterization are automatically true. At $b>0$ the equivalence determines the supremum by rational cuts. The empty word contributes zero to both costs.

## Arguments and special cases

| Source | Proof correspondence |
| --- | --- |
| [§2.3](paper/sections/02-prior-work.tex) | The word `01(12022101)^t` returns to a clear two-frame state after each period. Each segment `120` and `22101` forces a fault offline. The result concerns the unmarked admission convention in [Consuegra et al., version 2](https://arxiv.org/pdf/1503.07624v2). |
| [Theorem 3.1](paper/sections/03-fifo.tex) | Intervening admissions charge each additional large miss to at least $M-m+1$ small misses in the same residency. Strictness comes from the last small admission. At $(3,4)$ direct evaluation replaces the general spacing and preparation lemmas. Prefix costs $(22,9)$ grow by $(5,10)$ per double scan. |
| [Theorem 4.1](paper/sections/04-counters.tex) | For clear insertion the prefix is $zxR$ and the period is $RxzxR$, with $R=xy_1\cdots xy_{M-1}$. The repeated first $x$ after $z$ marks the same page before $y_2$. The large ring returns to the same boundary and the small ring retains $x$. |
| [Theorem 4.2](paper/sections/04-counters.tex) | A word with at most $M$ small misses has at most $M$ names. For attainment the proof doubles the initial requests, marks every small resident and ends with $M-1,M,M-1$. |
| [Theorem 5.1](paper/sections/05-offline.tex) | For equal capacities of two the direct proof assigns reserve at most three after filling. Each comparator fault adds at most three. Each CLOCK fault spends one. Alternating half periods attain $j+2(j-2)_+$, including separate empty and singleton witnesses. |
| [Lemma 6.6](paper/sections/06-balance.tex) | For $(2,3)$ a finite quotient replaces the general argument about gaps between gains. Every request in the union and a fresh request have checked successors under renaming. The inequalities $2l+p'\le 3s+p$ and $p'\ge\min(2,p+s)$ imply $2G_3\le3j-\min(2,j)$. Prefixes of the periodic witness give every integer budget. |

The [table generator](../scripts/clock_pair.py) computes the certificate. [Pair.lean](../ClockPaging/Pair.lean) checks it by kernel reduction and proves the connection to arbitrary words. A Python error cannot discharge a Lean goal. The [recorded proof differences](../scripts/route_differences.tsv) concern the general lemmas bypassed in the explicit special cases.

## Proof dependencies

The [audit](../scripts/Audit.lean) follows local definitions and helper lemmas until it encounters another compared result. Each row identifies a dependency between compared library theorems. Results absent from the left column use no other compared result.

| Result | Uses |
| --- | --- |
| `fifo_weighted` | `fifo_pagewise` |
| `fifo_total` | `fifo_weighted` |
| `fifo_strict` | `fifo_pagewise` |
| `fifo_three_four` | `fifo_three_four_pages` |
| `fifo_three_four` | `fifo_total` |
| `offline_not_two` | `offline_cycle` |
| `offline_attain` | `offline_upper` |
| `offline_ratio` | `offline_attain` |
| `offline_ratio` | `offline_upper` |

## Paper and computation

The [manuscript](paper/README.md) gives the general proofs. The [research studies](research/README.md) include the separate FIFO and batched paging papers. The [reproduction guide](../scripts/manuscript/README.md) distinguishes finite enumeration, construction tests and archived measurements. On a machine with disk-backed scratch storage, run the following from the repository root.

```sh
export TMPDIR="$HOME/.local/state/agent-scratch/clock-paging"
mkdir -p "$TMPDIR"
bash docs/research/check.sh
bash scripts/manuscript/verify.sh --full
```

The full checks require GNU diff, g++ with C++17 support and several GiB of memory. They regenerate integer labels and budget certificates. Optional runs with external traces, an upstream Linux source file or a specific CPython build have separate prerequisites.

At the [first budget interval](paper/sections/16-initial-budgets.tex#L90), the adjacent exception matters. With $m=3$, $M=4$, $a=2$ and $j=6$, the indicator subtracts one, giving $F(6)=7$. The [index checker](../scripts/check_results.py) tests the interval against the [budget data](../scripts/manuscript/budgets/expected.txt). Theorems 16.1 and 16.2 are outside the Lean comparison.

## Literature and open directions

The [literature review](prior-work.md) records the comparator conventions, formal precedents and search limits. The [open problems](results.md#open-questions) include whether $m+3$ names suffice at adjacent capacities. A proof for general capacities must account for the names needed to reach a profitable cycle as well as the names used on the cycle. Extending the FIFO sharpness proof beyond $(3,4)$ would require the general spacing and queue-preparation arguments of Lemmas 3.2 and 3.3.
