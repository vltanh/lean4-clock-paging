#!/usr/bin/env bash
# Run from any directory. The three largest cases are opt-in and run sequentially.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 replay.py
python3 benchmarks.py
python3 - <<'PY'
from construct import start, build, verify
for m in range(6,1024):
    if m%2 and m<13:
        continue
    start(m)
    if m<=67:
        verify(**build(m),verbose=False)
print("Construction orders through 1023 and literal traces through 67 passed.")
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
    body="$row"
    if [[ "$row" == fixed* ]]; then
        flags+=(-DONE_SPARE)
        body=$(printf '%s\n' "$row" | cut -d' ' -f2-)
    fi
    read -r _ m _ M _ d _ q rest <<<"$body"
    if [[ "$m" -ge 9 && "${1:-}" != "--full" ]]; then continue; fi
    g++ -std=c++17 -O3 -Wall -Wextra -DSMALL="$m" "${flags[@]}" upper.cpp -o "$tmp/check"
    "$tmp/check" "$d" "$q" > "$tmp/actual"
    diff <(echo "$row") "$tmp/actual"
    cat "$tmp/actual"
done <expected.txt
echo 'All selected checks passed.'
