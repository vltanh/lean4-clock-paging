# Exact finite formulas for clear-insertion CLOCK

This archive accompanies clock_finite.pdf. It includes the proof, the source, two implementations, deterministic replay checks and small output logs. Each cache starts empty. Hits set a bit and insertions clear it. All slots are eligible. The caches see one serial stream of unit-page requests.

For capacities m < M, F(j) is the greatest number of large-cache misses on a word with exactly j small-cache misses. A(m,M) is the supremum of F(j)/j for j positive. Section 3 includes the cold prefix and any final hits. Section 4 gives the formula at any fixed budget. Sections 5–8 prove the first two possible excess values directly. Sections 9–11 give the computer-assisted results. The general finite formula can be very large.

## Quick checks

Use Python 3.10 or later, with assertions enabled. Run in this directory. No Python package installation is needed except for the optional determinant and PDF scripts.

    python3 evaluate.py
    python3 evaluate.py 6 7 1000000
    python3 checks.py
    python3 audit.py evidence/ratio56.txt evidence/ratio67.txt
    python3 formula.py 2 3 --trace --budget 20
    python3 formula.py 3 4 --budget 100

The million-miss example gives A = 31/6 and F = 5166629. The evaluator reads 18 precomputed rows. Each budgets line gives the excess F(m+k) - m - k for consecutive k starting at zero. The rec line records a common translation for the full vector at layers t and t+p, with increment g in large misses. The increment in the excess is g-p. The evaluator trusts this log. To check the vector translations, rerun the C++ enumerator below.

## Recompute an upper bound and lower witness

Use a 64-bit build of GCC with C++17 and assertions enabled. The programs use integer arithmetic and GCC builtins. Do not set NDEBUG.

    g++ -O3 -std=c++17 ratio.cpp -o ratio
    ./ratio 5 6
    ./ratio 6 7 9 2
    ./ratio 6 7 31 6

The first command after compilation starts at 1. The next starts the search at a trial value of 9/2 and finds improving cycles up to 31/6. The last checks the upper bound directly. An optional starting ratio is only an initial trial. If no improving witness is emitted, a matching lower witness must be supplied independently. See the last path and cycle in evidence/ratio67.txt. The final upper line checks every edge inequality in Section 9 and includes cold startup slack. The potentials are recomputed in memory. For a lower witness the codes refer to hand-relative small positions, then private large positions offset by m, then m+M for a fresh request, all numbered from zero. Prepend m distinct requests.

## Recompute the finite budget formulas

    g++ -O3 -std=c++17 envelope.cpp -o envelope
    ./envelope 5 6
    ./envelope 6 7 66 12

The extra arguments give the last layer to try and the longest period to test. The code includes ratio.cpp for state generation and implements a different upper-bound calculation. Only a rec line certifies continued translation. The full 6-to-7 graph needs several GB of RAM and the checks can take minutes. Large inputs can exhaust available memory even with the packed representation. The C++ generator checks its integer key and index limits. These are implementation limits. The mathematical result has no such cutoff.

To regenerate the 18 pairs in evidence/periods.txt, run the following Bash loop after compiling. Each run stops at the first verified translation, with all its preceding scalar values.

    for m in 2 3 4 5 6
    do
        case "$m" in
            2) last=9 ;;
            3) last=8 ;;
            *) last=7 ;;
        esac
        for ((M=m+1; M<=last; ++M))
        do
            ./envelope "$m" "$M" 66 12 || exit 1
        done
    done > regenerated.txt
    diff -w evidence/periods.txt regenerated.txt

## Other checks and sources

- formula.py builds actual sparse transfer rows from paired queues. It runs Karp's algorithm on the reversed reset graph and can also evaluate the diagonal formula directly. Use only small sizes with this implementation.
- first.py generates attaining words at M+1 and M+2 small misses. Run python3 first.py for the paired-queue checks.
- checks.py tests the printed recurrences against the logs and replays the printed 6-to-7 block and all 4,160 hand constructions with the explicit array simulator in audit.py.
- Run python3 audit.py without arguments to enumerate restricted growth strings through length nine on five small pairs. With log filenames it replays lower witnesses. Neither mode validates the large upper bounds by itself.
- Run python3 determinant.py with SymPy installed for a literal determinant test on three small pairs. Balanced integer substitution recovers degrees without floating point.
- Run python3 typeset.py with Matplotlib and ReportLab installed to rebuild the PDF and Markdown from note.in. The source falls back to DejaVu Sans if IBM Plex Sans is absent. Fonts can change line breaks.
- evidence contains plain-text outputs. The graph arrays are regenerated instead of shipped. The two C++ calculations share transition code. The checks are computational and have not been formalized in a proof assistant.
