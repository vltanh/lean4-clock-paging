#!/usr/bin/env bash
# Compile and replay. Pass the path to the decoded ARC inputs.
set -euo pipefail
cd "$(dirname "$0")"
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT
g++ -std=c++17 -O3 -Wall -Wextra -DNDEBUG replay.cpp -o "$workdir/replay"
for n in 1 2 3; do
  "$workdir/replay" "${1:-../practice/decoded}" > "$workdir/$n.csv"
done
python3 summarize.py "$workdir" > "$workdir/results.csv"
mv "$workdir/results.csv" results.csv
g++ -std=c++17 -O3 -Wall -Wextra -DNDEBUG directory.cpp -o "$workdir/directory"
for n in 1 2 3; do
  "$workdir/directory" "${1:-../practice/decoded}" > "$workdir/$n.csv"
done
python3 -B summarize_directory.py "$workdir" > "$workdir/directory.csv"
mv "$workdir/directory.csv" directory.csv
