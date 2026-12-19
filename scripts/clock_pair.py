#!/usr/bin/env python3
"""Check the finite CLOCK certificate in ClockPaging/Pair.lean, or print it with --emit.

Number the resident names in order of first appearance across the small ring
and then the large ring. A request for label zero represents a fresh page.
The kernel checks the table directly, independently of this generator.
"""

import argparse
from collections import deque
from pathlib import Path

Ring = tuple[tuple[int, bool], ...]
State = tuple[Ring, Ring]
SOURCE = Path(__file__).resolve().parents[1] / "ClockPaging" / "Pair.lean"


def step(capacity: int, ring: Ring, page: int) -> tuple[Ring, int]:
    if any(name == page for name, _ in ring):
        return tuple((name, bit or page == name) for name, bit in ring), 0
    queue = deque(ring)
    if len(queue) == capacity:
        while queue[0][1]:
            queue.append((queue.popleft()[0], False))
        queue.popleft()
    queue.append((page, False))
    return tuple(queue), 1


def canonical(small: Ring, large: Ring) -> tuple[State, list[int]]:
    labels = list(dict.fromkeys(name for name, _ in small + large))
    code = {name: i for i, name in enumerate(labels, start=1)}

    def encode(ring: Ring) -> Ring:
        return tuple((code[name], bit) for name, bit in ring)

    return (encode(small), encode(large)), labels


def certificate() -> str:
    states: list[State] = [((), ())]
    index = {states[0]: 0}
    edges = []
    transitions = []
    # The queue grows in breadth-first order.
    for i, (small, large) in enumerate(states):
        links = []
        for page in sorted({name for name, _ in small + large}) + [0]:
            left, m = step(2, small, page)
            right, n = step(3, large, page)
            target, labels = canonical(left, right)
            if target not in index:
                index[target] = len(states)
                states.append(target)
            j = index[target]
            edges.append((i, j, 2 * n - 3 * m))
            links.append(f"({page}, {j}, {labels})")
        transitions.append(sorted(links))

    # Maximum excess over continuations, including the empty continuation.
    potential = [0] * len(states)
    for _ in states:
        updated = False
        for i, j, excess in edges:
            if potential[i] < potential[j] + excess:
                potential[i] = potential[j] + excess
                updated = True
        if not updated:
            break
    else:
        raise ValueError("Positive cycle in the quotient")

    def ring_text(ring: Ring) -> str:
        return "[" + ", ".join(f"({name}, {str(bit).lower()})" for name, bit in ring) + "]"

    rows = []
    for i, (small, large) in enumerate(states):
        reserve = potential[i] + len(small)
        rows.append(
            f"  ⟨{ring_text(small)}, {ring_text(large)}, {reserve},\n"
            f"    [{', '.join(transitions[i])}]⟩"
        )
    return "private def table : Array Row := #[\n" + ",\n".join(rows) + "\n]\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", action="store_true", help="print the Lean table")
    if parser.parse_args().emit:
        print(certificate(), end="")
    elif certificate() not in SOURCE.read_text(encoding="utf-8"):
        raise SystemExit("Certificate differs from ClockPaging/Pair.lean")
    else:
        print("CLOCK transition certificate matches ClockPaging/Pair.lean")
