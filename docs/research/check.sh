#!/usr/bin/env bash
# Offline smoke tests. See each study's README for full regeneration.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd fifo && python3 verify.py --max 24 --graph 5)
(cd bounds && python3 demo.py first 2 100)
(cd amplification && python3 amplify.py 9 10 12)
(cd practice && python3 decide.py example.txt 2 3 && python3 joint.py > "$tmp/joint" && diff -w results/joint.txt "$tmp/joint")
(cd finite
 python3 checks.py
 python3 audit.py evidence/ratio56.txt evidence/ratio67.txt
 python3 formula.py 2 3 --budget 20 --trace
 g++ -std=c++17 -O3 ratio.cpp -o "$tmp/ratio"
 "$tmp/ratio" 5 6 > "$tmp/r56"
 diff -w evidence/ratio56.txt "$tmp/r56"
 g++ -std=c++17 -O3 envelope.cpp -o "$tmp/envelope"
 "$tmp/envelope" 5 6 > "$tmp/v56"
 grep -Fx 'rec 5 6 threshold 10 period 2 increment 9' "$tmp/v56")
(cd estimate && python3 check.py > "$tmp/estimate" && diff checks.txt "$tmp/estimate")
python3 adjacent/check.py
python3 separation/check.py > "$tmp/separation"
diff separation/checks.txt "$tmp/separation"
python3 separation/test_budget.py
(cd monotone
 for src in test test_ordered; do
   g++ -std=c++17 -O3 -Wall -Wextra "$src.cpp" -o "$tmp/$src"
   "$tmp/$src"
 done
 python3 summarize.py
 python3 summarize_directory.py
 cd maintenance
 g++ -std=c++17 -O3 -Wall -Wextra verify.cpp -o "$tmp/maintenance"
 "$tmp/maintenance"
 python3 report.py)
python3 -B batched/verify.py
python3 -B batched/summary_check.py
g++ -std=c++17 -O3 -Wall -Wextra batched/trace_audit.cpp -o "$tmp/trace_audit"
python3 -B anomaly/verify.py
bash extremal/check.sh
echo "Offline checks passed"
