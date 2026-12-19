"""Replay the construction and independently verify upper bounds on finite graphs."""
from argparse import ArgumentParser
from collections import deque
from math import gcd
from fifo import bound, check


def step(q, capacity, page):
    if page in q:
        return q, 0
    return (q + (page,))[-capacity:], 1


def canon(a, b):
    rename = {}
    for page in a+b:
        if page not in rename:
            rename[page] = len(rename)
    return tuple(rename[x] for x in a), tuple(rename[x] for x in b)


def exhaustive(m, M):
    # Node = both FIFO queues up to permutations of the page alphabet.
    # Every absent page is equivalent to one new page. For a finite word
    # every such transition can be realized by choosing a fresh symbol.
    start = ((), ())
    queue = deque([start])
    pending = {start}
    best = {start: 0}
    active = set()
    k = bound(m, M)
    while queue:
        state = queue.popleft()
        pending.remove(state)
        active.add(state)
        a, b = state
        for page in range(len(set(a + b)) + 1):
            small, u = step(a, m, page)
            large, v = step(b, M, page)
            after = canon(small, large)
            gain = best[state] + v - k*u
            if gain > 0:
                raise AssertionError((m, M, state, page, gain))
            if after not in best or best[after] < gain:
                best[after] = gain
                if after not in pending:
                    queue.append(after)
                    pending.add(after)
    assert active == set(best)
    return len(best)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser()
    p.add_argument("--max", type=int, default=100)
    p.add_argument("--graph", type=int, default=6)
    args = p.parse_args()
    pairs = noncoprime = 0
    for M in range(2, args.max+1):
        for m in range(1, M):
            check(m, M)
            pairs += 1
            noncoprime += gcd(M+1, bound(m,M)) > 1
    print(f"Cold-start replay and exact period verified for {pairs} pairs, M <= {args.max}, including {noncoprime} noncoprime pairs.", flush=True)
    total = 0
    for M in range(2, args.graph+1):
        for m in range(1, M):
            count = exhaustive(m, M)
            total += count
            print(f"{m} -> {M}  k={bound(m,M)}  reachable states {count}", flush=True)
    print(f"Upper bounds verified on {total} states across all pairs through M = {args.graph}.")
