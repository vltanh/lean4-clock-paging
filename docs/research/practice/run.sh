#!/bin/bash
set -euo pipefail
mkdir -p results decoded
sha256sum --check SHA256SUMS
names=(Cloud OLTP P2 P3 P6 P7 P9 P12)
g++ -std=c++17 -Wall -Wextra -O3 replay.cpp -o replay
printf '%s\n' "${names[@]}" | xargs -P4 -n1 python3 prep.py
printf '%s\n' "${names[@]}" | xargs -P4 -n1 sh -c './replay "$0" > "decoded/$0.pages" 2> "decoded/$0.sizes"'
echo 'trace,n,unique,pct,K,policy,miss,last80miss,ticks,increments,p99,max' > results/pages.csv
echo 'trace,base,K,b,miss' > results/sizes.csv
for f in "${names[@]}";do cat "decoded/$f.pages" >> results/pages.csv; cat "decoded/$f.sizes" >> results/sizes.csv; done
