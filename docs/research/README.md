# Companion studies

[Combined paper](../paper/main.pdf) · [Results by section](../results.md) · [Manuscript computations](../../scripts/manuscript/README.md)

The studies use local notation and numbering. Each directory keeps its proofs with the inputs and programs that reproduce the calculations.

| Question | Study | Main conclusion |
| --- | --- | --- |
| What can happen to a single page? | [FIFO and CLOCK](anomaly/README.md), [FIFO](fifo/README.md) | FIFO has a sharp fixed-pair coefficient. Clear CLOCK can separate page costs without bound. |
| How does the ratio scale for a small upgrade? | [Amplification](amplification/README.md), [adjacent capacities](adjacent/README.md) | For positive $h=o(m)$ the ratio is asymptotic to $2m/(h+1)$. |
| Which capacities maximize the ratio? | [Extremal pairs](extremal/README.md), [moving page](extremal/moving.md) | On $N\ge4$ names the unique maximizing pair is $(N-2,N-1)$. |
| What can be computed without a full graph? | [Estimates](estimate/README.md), [large gaps](separation/README.md) | Closed forms for large gaps and guaranteed intervals elsewhere. |
| How does a finite budget affect the answer? | [Finite comparison](finite/README.md), [demand bounds](bounds/README.md) | Exact transfer calculations, recurrences and offline benchmarks. |
| How do admission and prefetch affect real traces? | [Trace study](practice/README.md) | Logical miss and inspection counts, with separate userspace and metadata models. |
| What hit information permits inclusion? | [Batched paging](batched/README.md), [monotone policies](monotone/README.md), [maintenance](monotone/maintenance/README.md) | A matching criterion gives sharp recency guarantees. A local bit-only hit path entails maintenance costs. |

## Running the studies

Run from this directory using Python 3.10 or later with assertions enabled, Bash and g++ with C++17 support. Preserve symbolic links when extracting the sources.

```sh
python3 exact.py 9 10
python3 extremal/alphabet.py 27
python3 extremal/moving.py 25
python3 adjacent/witness.py 100 100
python3 separation/budget.py 128 512 1000000
python3 finite/evaluate.py 6 7 1000000
python3 finite/formula.py 2 3 --trace --budget 20
bash check.sh
```

The exact calculator applies closed forms or reads certified data before falling back to state enumeration. For large, close capacities use `python3 ../../scripts/manuscript/interval.py 255 256` for an interval. The [external trace workflow](practice/README.md) requires separate inputs.
