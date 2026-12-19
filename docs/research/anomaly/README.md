# When a larger cache misses more often

**Sharp bounds for FIFO and CLOCK** · [Preprint](fifo-clock.pdf) · [LaTeX source](fifo-clock.tex) · [Standalone checks](verify.py)

Two caches start empty and process the same serial requests. At capacities $m<M$ put $d=M-m+1$. The total ratio is the supremum of large misses divided by small misses over nonempty finite words. A page-specific ratio counts only misses on one designated page. Unless otherwise qualified, CLOCK here inserts with the bit clear.

| Question | Answer | Location |
|---|---|---|
| What is the sharp FIFO ratio? | $\lfloor M/d\rfloor$ for each page, the total and fixed nonnegative page costs | §3 |
| Can CLOCK protect a page at the smaller size while repeatedly losing it at the larger size? | Yes for every $m\ge2$ with clear admission. At the counter cap the threshold is $m\ge3$. | §§4–5 |
| What changes against an offline optimum? | The exact maximum at each offline budget depends on both the admission credit and the cap. | §6 |
| What is the total clear CLOCK ratio? | $M/d$ for $m=2$ or $M\ge(2+\sqrt3)(m-1)$, and asymptotic to $2m/d$ for $d=o(m)$ | §§7–9 |
| Can we compute the other cases exactly? | Yes by a finite graph including the initial fills and terminal hits. It can be very large. | §§10–11 |
| How do these miss counts affect real code? | CPython's FIFO front cache reproduces the miss ratios on constructed inputs. The timing effect is smaller. | §12 |

Section 13 distinguishes these results from known examples, the FIFO threshold and the known unboundedness across capacities. Section 14 asks about exact polynomial-time computation, the threshold for the large-expansion formula, finite miss budgets and weighted or marked-admission variants. The [companion paper](../batched/clock-paging.pdf) studies policies that prevent the anomaly.

## Build and quick checks

From `docs/research/`, use Python 3.10 or later with assertions enabled. Building the PDF needs GNU Make and pdfLaTeX with Palatino, Helvetica, Courier, AMS packages, microtype, titlesec, fancyhdr, booktabs, enumitem and hyperref. A TeX Live distribution with the recommended fonts and LaTeX extras suffices.

```sh
make -C anomaly pdf
make -C anomaly check
python3 -B finite/audit.py finite/evidence/ratio56.txt finite/evidence/ratio67.txt
python3 -B finite/evaluate.py 6 7 1000000
```

The standalone simulator maintains an ordered list of actual page names plus counters. It checks the FIFO example, uses exact dynamic programming for the two-frame offline example and tests the one-page construction on combinations through 25 large slots and counter cap six. For each combination it checks the large queue, all its credits, both total costs and both page-specific costs after preparation and after each period. The evaluator reads precomputed translations. Its answer here is $F(10^6)=5{,}166{,}629$.

Run the broader offline suite with `bash check.sh`. This requires a C++17 compiler. The general theorems have hand proofs. Section 11 uses computation. See the [Lean proof guide](../../verification.md) for the scope of kernel verification.

## Reproduce the evidence

| Topic | Program or proof | Data and scope |
|---|---|---|
| FIFO | [Construction](../fifo/fifo.py) and [verification](../fifo/verify.py) | [All 8,128 pairs through 128 and state enumeration through 7](../fifo/verification.txt) |
| Bounded counters | [Independent replay and budget search](../bounds/verify.py) | [Reproduction guide](../bounds/README.md), including the first-anomaly tests |
| Small gaps | [Repeated two-pass construction](../amplification/amplify.py) | [Separated victims](../adjacent/construction.md) and [adjacent upper proof](../adjacent/README.md) |
| Large gaps | [Group argument](../separation/extension.md) | [Residue calculator](../separation/budget.py) and [tests](../separation/checks.txt) |
| Early budgets | [Hand proofs in §§5–8](../finite/clock_finite.md) | [Checks](../finite/first.py) |
| Arbitrary capacities | [Uniform estimates](../estimate/clock_estimate.md) | [Calculator](../estimate/clock_estimate.py) |
| Exact values | [Ratio](../finite/ratio.cpp) and [budget](../finite/envelope.cpp) programs | [5 to 6](../finite/evidence/ratio56.txt), [6 to 7](../finite/evidence/ratio67.txt), [18 budget recurrences](../finite/evidence/periods.txt) |
| CPython | [Front-cache experiment](../fifo/cpython_demo.py) | [Section 12 run](cpython-replay.txt) and [earlier samples](../fifo/demo.txt) |

For the CPython experiment run `python3 -B fifo/cpython_demo.py` in a separate process with CPython 3.12.16. It changes a private constant in that process and restores it on exit. The exact miss counts should agree. Timings vary with the machine and run. This is a synthetic regression test, with no claim about typical Python or Linux performance.

## Regenerate the full computations

The larger jobs need a 64-bit C++17 build and several GiB of memory. Keep assertions enabled. Run the programs sequentially. The graph and potential arrays are regenerated in memory. The archived logs report the results and lower witnesses. To check the upper bounds one must actually run the enumeration.

```sh
python3 -B fifo/verify.py --max 128 --graph 7
(cd bounds && python3 -B verify.py)
g++ -std=c++17 -O3 finite/ratio.cpp -o finite/ratio
g++ -std=c++17 -O3 finite/envelope.cpp -o finite/envelope
finite/ratio 5 6
finite/envelope 5 6
finite/ratio 6 7 31 6
finite/envelope 6 7 66 12
```

The six-to-seven upper run checks the proposed fraction directly. To recover the improving lower cycles as well, use `finite/ratio 6 7 9 2`. The verified upper line is `upper 31/6 passes 61 root slack 150`. The budget program returns `rec 6 7 threshold 17 period 6 increment 31`. It checks translation at every retained state. Earlier scalar values extend the recurrence at the initial state back to $j=13$. See the [finite computation guide](../finite/README.md) for the encoding and replay procedure.
