#!/usr/bin/env bash
# Finite witnesses, independent simulators and the index of manuscript results.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/check_results.py
python3 scripts/clock_pair.py
python3 scripts/trace_figure.py --check
if grep -nE '\b(sorry|admit|native_decide|axiom)\b' ClockPaging.lean ClockPaging/*.lean Palomar/Solution.lean; then
    echo "Check the proof sources for placeholders or extra trust assumptions." >&2
    exit 1
fi
cd scripts/manuscript
python3 pages.py
python3 first.py
python3 verify_prices.py
python3 check_general.py
