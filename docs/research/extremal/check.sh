#!/usr/bin/env bash
# Run the three large cases sequentially with --full.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 cycles.py > "$tmp/lower"
diff lower.txt "$tmp/lower"
python3 - <<'PY'
from alphabet import graph, bounds, candidates, matrix
for N in range(1,6):
    assert (graph(N),)*2 == bounds(N)
assert len(matrix(3,4,5)[0]) < len(matrix(3,4)[0])
from fractions import Fraction
from moving import build, lower, plan
from cycles import replay
from clock_estimate import estimate
for N in range(4,5000):
    assert candidates(N) == [(N-2,N-1)]
    if N>=8:
        lo,hi = bounds(N)
        assert N-3-Fraction(1,2) <= lo <= hi <= N-3+Fraction(1,2)
    if N>=15:
        assert lo >= N-3-Fraction(6,N-3)
        assert (lo,hi) == estimate(N-2,N-1,lookup=False)
for m in range(13,1024,2):
    plan(m)
for m in range(13,68,2):
    prefix,block = build(m)
    assert replay(m,prefix,block) == lower(m)
print("Moving page orders checked through 1023 and cold traces through 67")
PY
for m in 3 7 8 9 10; do
    g++ -std=c++17 -O3 -Wall -Wextra -DSMALL="$m" audit.cpp -o "$tmp/audit"
    "$tmp/audit"
    if [[ "$m" == 3 || "$m" == 9 ]]; then
        g++ -std=c++17 -O3 -Wall -Wextra -DSMALL="$m" -DONE_SPARE audit.cpp -o "$tmp/audit"
        "$tmp/audit"
    fi
done
while read -r row; do
    flags=()
    if [[ "$row" == fixed* ]]; then flags+=(-DONE_SPARE); fi
    read -r _ m _ M _ d _ q rest <<<"${row#fixed }"
    if [[ "$m" -ge 9 && "${1:-}" != "--full" ]]; then continue; fi
    g++ -std=c++17 -O3 -Wall -Wextra -DSMALL="$m" "${flags[@]}" prove.cpp -o "$tmp/check"
    "$tmp/check" "$d" "$q" > "$tmp/actual"
    diff <(echo "$row") "$tmp/actual"
    cat "$tmp/actual"
    python3 - <<PY
from alphabet import bounds, exact, Fraction
result = Fraction($m)-Fraction($d,2*$q)
if "$row".startswith("fixed "):
    assert bounds($M+1) == (result, result)
else:
    assert exact($m,$M)[0] == result
    if $m != 9:
        assert bounds($M+1) == (result,result)
PY
done <upper.txt
echo 'CLOCK extremal checks passed'
