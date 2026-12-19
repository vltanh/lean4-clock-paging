# Exact FIFO miss amplification

Read fifo_bound.pdf or fifo_bound.md for the proof. The validation and experiment scripts use only the Python standard library. They were run with CPython 3.12.16, with assertions enabled.

## Reproduction

Run these commands from this directory.

~~~sh
python3 fifo.py 4 5
python3 fifo.py 255 256 --repeats 10000
python3 fifo.py 249 255 --repeats 10 --emit > pages.txt
python3 verify.py --max 128 --graph 7
python3 cpython_demo.py
~~~

- fifo.py computes the sharp bound and checks the exact warm-up and one period by replay. With --emit, it streams integer page numbers, one per line, for an independent simulator. Without --emit, full-trace counts after the checked first period are extrapolated from exact state recurrence. The hand example in the note uses a shorter prefix than this general algorithm.
- verify.py replays all generated traces up to a selected capacity. It also constructs reachable pairs of queues, identifying states that differ only by page names. From each state it tries each resident name plus one new name. It propagates the greatest reachable value of large misses minus k times small misses. An improvement requeues the state. Any positive value falsifies the proposed bound. Termination with all values nonpositive certifies every finite path in the tested graphs. The state count grows quickly. See verification.txt for the run used here.
- cpython_demo.py uses the actual re.compile implementation and CPython private attributes. Run it as a standalone process. It clears regex caches and varies the front capacity inside that process, restoring the original setting on exit. It checks dictionary membership before each request during counting, then measures call times in separate runs with no inspection inside the timed loop. The script never edits the installed interpreter or the kernel. Timings depend on the machine. See demo.txt for the original samples.
- The benchmarks use synthetic lookup-only traces and unit entries. Hardware counters, Linux page faults, storage latency, and typical workload performance were not measured.

## Reading the result

The 1969 paper introduced the anomaly. The 2010 construction already gives the adjacent odd-alphabet lower bound illustrated by 255 versus 256. Section 5 of that paper discusses extremality. The main result here is the matching upper bound for each page and the construction for every capacity pair, including the noncoprime case. The 249 versus 255 demo uses that correction. No claim of publication priority is made.

The proof needs no computation. The PDF and Markdown are self-contained. Optional typesetting sources note.in and typeset.py use ReportLab, Matplotlib and IBM Plex Sans. To rebuild the PDF, set the font directory in typeset.py to the local IBM Plex Sans installation with the 400Regular and 700Bold TTF files and run python3 typeset.py.
