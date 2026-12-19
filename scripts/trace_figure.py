#!/usr/bin/env python3
"""Render the introductory CLOCK word in hand order from the finite simulator."""

import argparse
from pathlib import Path

from clock_pair import step

PATH = Path(__file__).resolve().parents[1] / "docs/figures/clock.svg"
WORD = "01102332201"
NAVY, TEAL, RUST = "#132e49", "#006e68", "#a63d14"


def render():
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="396" '
        'viewBox="0 0 1080 396" role="img" aria-labelledby="title desc">',
        '<title id="title">A third CLOCK frame adds a miss</title>',
        '<desc id="desc">On 01102332201 clear CLOCK has six misses at capacity two '
        'and seven at capacity three. The eighth request hits only at capacity two. '
        'Each column lists residents from the hand after the request. Dots indicate marks.</desc>',
        '<rect width="1080" height="396" rx="14" fill="#f7f9fb"/>',
        '<g font-family="DejaVu Sans, sans-serif" text-anchor="middle">',
    ]

    def rect(x, y, width, height, color, radius=5):
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
                   f'fill="{color}" rx="{radius}"/>')

    def text(x, y, label, size=19, color=NAVY, weight=500, anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{label}</text>')

    def dot(x, y):
        svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{TEAL}"/>')

    def column(i):
        return 190 + i * 75

    rect(column(7) - 35, 9, 70, 333, "#fce5cf", 10)
    text(24, 40, "Request", 19, NAVY, 700, "start")
    text(1022, 40, "Misses", 18, NAVY, 700)
    for i, page in enumerate(WORD):
        text(column(i), 40, page, 24, NAVY, 700)
    for capacity, y in [(2, 65), (3, 194)]:
        ring, faults = (), 0
        rect(22, y - 10, 1036, 1, "#c4d3dc", 0)
        text(24, y + 23, f"{capacity} frames", 19, NAVY, 700, "start")
        text(24, y + 55, "Hand first", 15, "#506477", 400, "start")
        for i, page in enumerate(WORD):
            ring, fault = step(capacity, ring, int(page))
            faults += fault
            x = column(i)
            rect(x - 29, y, 58, 29, RUST if fault else TEAL)
            text(x, y + 20, "miss" if fault else "hit", 16, "#fff", 700)
            for row in range(capacity):
                top = y + 36 + row * 34
                rect(x - 29, top, 58, 31, "#e1ebf3" if row == 0 else "#ecf1f6")
                if row < len(ring):
                    entry, marked = ring[row]
                    text(x, top + 23, entry, 21, NAVY, 600)
                    if marked:
                        dot(x + 17, top + 9)
        assert faults == {2: 6, 3: 7}[capacity]
        text(1022, y + 68, faults, 36, RUST, 700)
    rect(22, 351, 1036, 1, "#c4d3dc", 0)
    dot(30, 374)
    text(44, 380, "Marked page", 16, TEAL, 600, "start")
    text(238, 380, "The eighth request finds page 2 only in the smaller cache.", 17, NAVY, 500, "start")
    return "\n".join(svg + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if PATH.read_text() != render():
            raise SystemExit(f"Trace diagram differs from the simulation at {PATH}")
    else:
        print(render(), end="")
