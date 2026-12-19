# Fast bounds on CLOCK miss amplification

Start with clock_estimate.pdf. The results concern two initially empty, serial caches with unit pages, a clear reference bit on insertion and every slot eligible. A is the supremum of the ratio of large-cache misses to small-cache misses over nonempty words. The estimate bounds A itself. A single trace may have a much smaller ratio.

## Calculate an interval

Use Python 3.10 or later. The calculator and checks use only the standard library.

    python3 clock_estimate.py 1024 1025
    python3 clock_estimate.py 8 10
    python3 clock_estimate.py 6 7
    python3 clock_estimate.py 6 7 --no-table

With --no-table the file clock_estimate.py can also run alone. This mode uses a bounded number of arithmetic operations in the capacities and returns exact rational endpoints. The unrounded arithmetic midpoint guarantees absolute error at most 1.75. The harmonic midpoint guarantees relative error at most one third, often much smaller. These guarantees concern two different point estimates.

The calculator incorporates the [extended large-gap formula](../separation/extension.md) for $M\ge (2+\sqrt{3})(m-1)$, the [improved upper bound](../adjacent/README.md) and the [uniform adjacent bounds](../extremal/moving.md), including in --no-table mode. The earlier PDF records the bounds before this extension. The default mode also consults the 18 exact recurrences and four additional [adjacent ratios](../extremal/README.md). It uses the hand result for one or two small slots even without the table. A pair with identical lower and upper endpoints is reported as exact.

## Exact answers after preprocessing

    python3 evaluate.py
    python3 evaluate.py 6 7 1000000

Here F(j) is the maximum large-cache miss count at exactly j small misses. For 6 and 7 slots and j = 1000000, the program returns 5166629 and the exact asymptotic factor 31/6. The table lookup uses prior computed recurrences. Evaluating those recurrences requires a constant number of arithmetic operations after loading the data. The table covers a fixed set of pairs. The [finite directory](../finite/) contains the full enumeration programs.

## Verification

    python3 check.py

Use Python with assertions enabled. The run checks the error inequalities, the stationary schedules, physical replay from empty rings, consistency with 18 exact results, and the state bounds for five small cases. checks.txt contains an example run. The physical tests use schedules.py and clocks.py. The previous matrix generator in formula.py is used only for the small state-count checks. The finite tests supplement the proofs.

The companion notes are in [bounds](../bounds/), [amplification](../amplification/) and [finite](../finite/). No external download is needed to read them. The current text is also in clock_estimate.md. Rebuild the PDF and Markdown with python3 typeset.py from this directory if Matplotlib and ReportLab are installed. The results have not been peer reviewed or formally verified.
