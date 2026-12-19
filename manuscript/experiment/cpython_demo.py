"""Exercise the real CPython re.compile FIFO front cache in a disposable process."""
import platform
import re
import statistics
import sys
import time
from fifo import check, warmup, period, bound


def experiment(m, M, rounds=9, periods=4):
    if not hasattr(re, "_cache2") or not hasattr(re, "_MAXCACHE2"):
        raise RuntimeError("This interpreter lacks re._cache2. Use CPython 3.12.16.")
    a, b = check(m, M)
    names = [f"sample_{x:06}" for x in range(M+1)]
    prefix = [names[x] for x in warmup(m, M)]
    loop = [names[x] for x in period(m, M)]
    original = re._MAXCACHE2
    assert M+1 <= re._MAXCACHE
    print(f"capacities={m},{M}  k={bound(m,M)}  prefix={len(prefix)} calls  period={len(loop)} calls")
    try:
        for cap, expected_prefix, expected_loop in ((m, a, M+1), (M, b, len(loop))):
            re._MAXCACHE2 = cap
            re.purge()
            def run(strings):
                misses = compilations = 0
                for s in strings:
                    key = (str, s, 0)
                    if key not in re._cache2:
                        misses += 1
                        if key not in re._cache:
                            compilations += 1
                    re.compile(s)
                    assert key in re._cache2
                return misses, compilations
            before = run(prefix)
            start_state = tuple(re._cache2)
            steady = run(loop)
            assert start_state == tuple(re._cache2)
            assert before == (expected_prefix, M+1) and steady == (expected_loop, 0)
            print(f"  cap={cap} prefix (front misses, back misses)={before}  period={steady}")
        # Time calls without inspecting cache state inside the timed region.
        # Alternate order and warm up anew for each measurement.
        timings = {m: [], M: []}
        timed = loop * periods
        compile_pattern = re.compile
        for r in range(rounds):
            for cap in ((m,M) if r % 2 == 0 else (M,m)):
                re._MAXCACHE2 = cap
                re.purge()
                for s in prefix:
                    compile_pattern(s)
                for s in loop:
                    compile_pattern(s)
                t = time.perf_counter_ns()
                for s in timed:
                    compile_pattern(s)
                ns = time.perf_counter_ns() - t
                timings[cap].append(ns/len(timed))
        med = {c: statistics.median(v) for c,v in timings.items()}
        print(f"  median ns/call ({rounds} rounds, {periods} periods per round)  {med[m]:.1f}, {med[M]:.1f}  time ratio={med[M]/med[m]:.2f}")
        for cap, samples in timings.items():
            print(f"  cap={cap} ns/call", " ".join(f"{v:.1f}" for v in samples))
    finally:
        re._MAXCACHE2 = original
        re.purge()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    print(platform.python_implementation(), sys.version.split()[0], platform.machine())
    print("Default front and back capacities", re._MAXCACHE2, re._MAXCACHE)
    for pair in [(255,256), (250,256), (249,255)]:
        experiment(*pair)
