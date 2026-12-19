#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source_file="${1:-raw/dm-bufio.c}"
digest=d634e164ef1e7402c652ac3d67c5699318441ad61e3dd25933f156048f09fc29
[[ $(sha256sum < "$source_file" | cut -d' ' -f1) == "$digest" ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/decoded"
sed -n '/^struct lru_entry {/,/^#define B_READING/{ /^#define B_READING/!p; }' "$source_file" >"$tmp/decoded/kernel.inc"
cp kernel_shim.c "$tmp/"
cc -O3 -std=gnu11 -c "$tmp/kernel_shim.c" -o "$tmp/shim.o"
g++ -O3 -std=c++17 -DCHECK_LINUX isolated.cpp "$tmp/shim.o" -o "$tmp/replay"
method="${2:-physical}"
[[ $method == physical || $method == adjacent ]]
python3 -B isolated.py "$method" | "$tmp/replay" | tee "$tmp/result.csv"
ref=results/isolated.csv
if [[ $method == adjacent ]]; then ref=results/adjacent.csv; fi
diff -u "$ref" "$tmp/result.csv"
