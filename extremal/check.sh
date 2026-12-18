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
for N in range(4,500):
    assert candidates(N)[0] == (N-2,N-1)
    assert len(candidates(N)) == 1 or (N>=27 and N%12 in (3,7))
assert len(candidates(15)) == len(candidates(19)) == 1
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
