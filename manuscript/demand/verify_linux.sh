#!/bin/bash
set -euo pipefail
mkdir -p decoded results
echo 'd634e164ef1e7402c652ac3d67c5699318441ad61e3dd25933f156048f09fc29  raw/dm-bufio.c' | sha256sum -c -
sed -n '/^struct lru_entry {/,/^#define B_READING/{ /^#define B_READING/!p; }' raw/dm-bufio.c >decoded/kernel.inc
cc -O3 -std=gnu11 -c kernel_shim.c -o decoded/shim.o
g++ -O3 -std=c++17 -DCHECK_LINUX replay.cpp decoded/shim.o -o decoded/kernel_verify
decoded/kernel_verify Cloud OLTP P2 P3 P6 P7 P9 P12 >results/verified_linux.txt
g++ -O3 -std=c++17 -DCHECK_LINUX metadata.cpp decoded/shim.o -o decoded/kernel_meta
decoded/kernel_meta Cloud >decoded/cloud-check.csv
grep '^Cloud,' results/metadata.csv >decoded/cloud-rows.csv
cmp decoded/cloud-check.csv decoded/cloud-rows.csv
echo 'Linux v6.18 clear-bit serial ring checks passed'
