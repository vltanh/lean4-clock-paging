#!/usr/bin/env python3
"""Check the result index against the manuscript and its archived certificates."""

from difflib import unified_diff
from fractions import Fraction
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/paper"
CHECKS = ROOT / "scripts/manuscript"
INDEX = ROOT / "docs/results.md"
CLAIMS = "theorem|lemma|proposition|corollary|example|question"


def source_lines():
    main = (PAPER / "main.tex").read_text()
    inputs = re.findall(r"^\\input\{(sections/[^}]+)\}", main, re.M)
    if [PAPER / f"{name}.tex" for name in inputs] != sorted((PAPER / "sections").glob("*.tex")):
        sys.exit("Manuscript section files differ from the inputs in main.tex")
    for name in inputs:
        source = PAPER / f"{name}.tex"
        for number, line in enumerate(source.read_text().splitlines(), 1):
            yield f"paper/{name}.tex#L{number}", line


def manuscript_rows():
    """Follow the shared theorem counter and the separate question counter."""
    section = number = question = 0
    for target, line in source_lines():
        if line.startswith(r"\section{"):
            section += 1
            number = 0
        match = re.match(rf"\\begin\{{({CLAIMS})\}}", line)
        if not match:
            continue
        kind = match[1]
        if kind == "question":
            question += 1
            ref = f"Question {question}"
        else:
            number += 1
            ref = f"{kind.title()} {section}.{number}"
        label = re.search(r"\\label\{([^}]+)\}", line)
        yield f"[{ref}]({target})" + (f" `{label[1]}`" if label else "")


def compare(source, expected, actual):
    errors = list(unified_diff(list(expected), list(actual), source, INDEX.name, lineterm=""))
    if errors:
        sys.exit("\n".join(errors))


def adjacent_rows():
    """Compare a replayable lower witness with each integer upper bound."""
    from replay import verify

    upper = {2: Fraction(3, 2)}  # Lemma 6.6
    fixed = {}
    for row in (CHECKS / "expected.txt").read_text().splitlines():
        tokens = row.removeprefix("fixed ").split()
        data = dict(zip(tokens[::2], map(int, tokens[1::2]), strict=True))
        m = data["m"]
        if data["M"] != m + 1 or data["max"] >= data["margin"]:
            sys.exit(f"Invalid adjacent certificate row {row}")
        values = fixed if row.startswith("fixed ") else upper
        values[m] = m - Fraction(data["D"], 2 * data["Q"])

    lower = {}
    for record in json.loads((CHECKS / "witnesses.json").read_text()):
        _, (small, large) = verify(**record, verbose=False)
        lower[record["m"], record["names"]] = Fraction(large, small)
    for m, unrestricted in sorted(upper.items()):
        restricted = lower[m, m + 2]
        best = max(value for (k, _), value in lower.items() if k == m)
        if restricted != fixed.get(m, unrestricted) or best != unrestricted:
            sys.exit(f"Witness and upper bound disagree at small capacity {m}")
        yield f"| {m} | {restricted} | {unrestricted} |"


def budget_rows():
    """Check the first budget interval and format the vector recurrences."""
    from budgets.evaluate import excess, read

    by_capacity = {}
    for (m, large), row in read(CHECKS / "budgets/expected.txt"):
        d = large - m + 1
        for j in range(m, m + 2 * d):
            if j <= large:
                expected = 0
            elif j == large + 1:
                expected = min(m - 1, d - 1)
            else:
                expected = m - 1 - int(d == 2 and m >= 3)
            if excess(row, j - m) != expected:
                sys.exit(f"Budget mismatch for {m}, {large} at j={j}")
        by_capacity.setdefault(m, {})[large] = row[1:]

    for m, data in sorted(by_capacity.items()):
        if m == 2:
            lo, hi = min(data), max(data)
            if data != {n: (n - 1, n - 1, n) for n in range(lo, hi + 1)}:
                sys.exit("Unexpected two-frame budget recurrence")
            yield rf"| $2$ | ${lo}\le M\le{hi}$ | $(M-1,M-1,M)$ |"
        else:
            sizes = ",".join(map(str, sorted(data)))
            triples = ",".join(str(data[n]).replace(" ", "") for n in sorted(data))
            yield f"| ${m}$ | ${sizes}$ | ${triples}$ |"


def main():
    if not __debug__:
        sys.exit("Run Python with assertions enabled")
    sys.path.insert(0, str(CHECKS))
    text = INDEX.read_text()
    rows = re.findall(rf"^\| (\[(?:{CLAIMS}) [^|]+) \|", text, re.I | re.M)
    compare("manuscript", manuscript_rows(), rows)
    table = text.split("### Adjacent clear CLOCK suprema\n", 1)[1].split("\n###", 1)[0]
    compare("certificates", adjacent_rows(), re.findall(r"^\| \d+ \|.*", table, re.M))
    table = text.split("### Budget recurrence data\n", 1)[1].split("\n##", 1)[0]
    compare("recurrences", budget_rows(), re.findall(r"^\| \$\d+\$ \|.*", table, re.M))
    for path in re.findall(r"\]\((\.\./[^)]+)\)", text):
        if not (INDEX.parent / path.split("#")[0]).exists():
            sys.exit(f"Missing link target {path}")
    print("Manuscript references, adjacent values, budget recurrences and local links agree.")


if __name__ == "__main__":
    main()
