#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra replay.cpp -o "$tmp/replay"
for run in 0 1 2; do
    "$tmp/replay" "${1:-../../practice/decoded}" "$run" > "$tmp/$run.csv"
done
python3 -B report.py "$tmp" > "$tmp/results.csv"
mv "$tmp/results.csv" results.csv
python3 -B report.py
