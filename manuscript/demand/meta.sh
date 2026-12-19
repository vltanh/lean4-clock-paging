#!/bin/bash
set -euo pipefail
names=(Cloud P2 P3 P6 P7 P9 P12 sequential random)
g++ -std=c++17 -Wall -Wextra -O3 metadata.cpp -o metadata
printf '%s\n' "${names[@]}" | xargs -P4 -n1 sh -c './metadata "$0" > "decoded/$0.meta"'
echo 'trace,ios,blocks,K,width,gate,b,promote,late,checks,skipped,prefetch,demand,pf_load,dem_load,loads,pf_used,ticks,leaves,absent,walks,unverified,mode,leaf_verified,extra' >results/metadata.csv
for f in "${names[@]}";do cat "decoded/$f.meta" >>results/metadata.csv; done
