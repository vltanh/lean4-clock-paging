#!/usr/bin/env python3
"""Check statement alignment, proof dependencies and local documentation links."""

import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import yaml

from check_results import INDEX, PAPER, ROOT, manuscript_rows


def require(condition, explanation):
    if not condition:
        raise SystemExit(explanation)


def statements(config, metadata):
    targets = config["theorem_names"]
    alignment = metadata["alignment"]
    namespace = alignment["namespace"]
    names = [row["lean"] for row in alignment["statements"]]
    require(names == targets and len(set(names)) == len(names), "Ambiguous or misaligned targets")
    sources = {re.search(r"\[([^]]+)\]", row)[1] for row in manuscript_rows()}
    sources.add("Section 2.3")
    for row in alignment["statements"]:
        require(row["module"] == config["solution_module"] and row["status"] == "proved",
                f"Check the alignment of {row['lean']}")
        require(row["source"] in sources, f"Unknown source {row['source']}")

    signatures = []
    for role in ("challenge", "solution"):
        module = config[f"{role}_module"]
        text = ROOT.joinpath(*module.split(".")).with_suffix(".lean").read_text()
        if role == "challenge":
            defs = (ROOT / "ClockPaging/Defs.lean").read_text()
            block = r"(?ms)^namespace ClockPaging\n.*?^end ClockPaging$"
            require(re.findall(block, text) == re.findall(block, defs) != [],
                    "Shared cache definitions differ")
            require(re.findall(r"^(?:public )?import (.*)$", text, re.M) == ["Std"],
                    "Challenge imports must be independent of the proof library")
        body = text.split(f"namespace {namespace}\n", 1)[1]
        heads = re.findall(r"^theorem (\w+)(.*?) :=", body, re.M | re.S)
        require([f"{namespace}.{name}" for name, _ in heads] == names,
                f"Comparator list differs from {module}")
        signatures.append(heads)
    require(signatures[0] == signatures[1], "Challenge and Solution signatures differ")
    for doc in [ROOT / "README.md", INDEX]:
        for name, _ in signatures[0]:
            require(f"`{name}`" in doc.read_text(), f"Missing {name} in {doc.name}")
    return [name for name, _ in signatures[0]]


def audit(config, names):
    source = (ROOT / "scripts/Audit.lean").read_text()
    imports = set(re.findall(r"^import all (\S+)", source, re.M))
    expected = {"ClockPaging", config["solution_module"]}
    for path in (ROOT / "ClockPaging").rglob("*.lean"):
        expected.add(".".join(path.relative_to(ROOT).with_suffix("").parts))
    require(imports == expected, f"Audit import mismatch {imports ^ expected}")
    require(re.findall(r"``ClockPagingChallenge\.(\w+)", source) == names,
            "Solution declarations missing from the audit")
    path = ROOT / ".lake/route_deps.tsv"
    require(path.is_file(), "Run lake env lean scripts/Audit.lean first")
    routes = [row.split("\t") for row in path.read_text().splitlines()]
    require([r[0] for r in routes] == names, "Audit declaration order differs from Comparator")
    labels = {row.split("`")[1] for row in manuscript_rows() if "`" in row}
    used = set()
    for name, theorem, tags, deps in routes:
        require(theorem == f"ClockPaging.{name}", f"Wrong library target for {name}")
        if name not in {"offline_cycle", "offline_not_two"}:
            require(labels.intersection(tags.split(",")), f"Missing TeX label for {name}")
        for dep in filter(None, deps.split(",")):
            used.add((name, dep.removeprefix("ClockPaging.")))
    guide = (ROOT / "docs/verification.md").read_text()
    documented = set(re.findall(r"^\| `(\w+)` \| `(\w+)` \|", guide, re.M))
    require(used == documented, f"Proof dependency mismatch {used ^ documented}")
    for row in (ROOT / "scripts/route_differences.tsv").read_text().splitlines():
        if row.startswith("#"):
            continue
        label, citation, reason = row.split("\t")
        require(label in labels and citation[1:] in labels and reason,
                f"Unrecognized manuscript proof reference in {row}")


def links():
    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md"),
                 ROOT / "scripts/manuscript/README.md"]:
        for url in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            parsed = urlsplit(url)
            if parsed.scheme or not parsed.path:
                continue
            dest = path.parent / unquote(parsed.path)
            require(dest.exists(), f"Missing target {url} in {path.name}")
            if re.fullmatch(r"L\d+", parsed.fragment):
                line = int(parsed.fragment[1:])
                require(1 <= line <= len(dest.read_text().splitlines()), f"Invalid line in {url}")
    for path in (ROOT / "docs/research").rglob("*.tex"):
        for target in re.findall(r"\\src\{([^}]+)\}", path.read_text()):
            require((ROOT / "docs/research" / target).exists(), f"Missing TeX link {target}")
    require((PAPER / "main.pdf").read_bytes().startswith(b"%PDF-"), "Missing manuscript PDF")


if __name__ == "__main__":
    package = ROOT / "Palomar"
    config = json.loads((package / "comparator.json").read_text())
    metadata = yaml.safe_load((package / "formalization.yaml").read_text())
    audit(config, statements(config, metadata))
    links()
    print("Statements, shared definitions, audit dependencies and document links agree.")
