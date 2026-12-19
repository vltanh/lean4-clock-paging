# CLOCK trace

[The diagram](clock.svg) follows the opening example of the [manuscript](../paper/sections/01-introduction.tex). The top occupied row is the head of the queue. A dot is a set reference bit. The highlighted request is a hit at capacity two and a miss at capacity three.

The [renderer](../../scripts/trace_figure.py) uses the queue simulator in [clock_pair.py](../../scripts/clock_pair.py). From the repository root run `python3 scripts/trace_figure.py --check` to compare the SVG with the simulation. Without the flag the renderer writes the SVG to standard output.
