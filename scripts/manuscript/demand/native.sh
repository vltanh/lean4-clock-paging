#!/bin/bash
set -euo pipefail
names=(P2 P3 P6 P7 P9 P12)
g++ -O3 -Wall -Wextra -std=c++17 native.cpp -o native
printf '%s\n' "${names[@]}" | xargs -P3 -n1 bash -o pipefail -c 'zstd -dc "raw/$0.lis.zst" | ./native "$0" > "decoded/$0.native"'
echo 'trace,n,unique,pct,K,b,miss,ticks' > results/native.csv
for f in "${names[@]}";do cat "decoded/$f.native" >> results/native.csv; done
