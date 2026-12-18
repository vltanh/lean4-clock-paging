#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -O3 envelope.cpp -o "$tmp/envelope"
while read -r _ m M _ t _ p _ g; do
  if [[ "$m" -ge 6 && "${1:-}" != --full ]]; then continue; fi
  "$tmp/envelope" "$m" "$M" "$((t+p))" "$p" >> "$tmp/actual"
done < <(grep '^rec ' expected.txt)
if [[ "${1:-}" == --full ]]; then diff -w expected.txt "$tmp/actual"; else diff -w <(sed '/^m 6 M 7/,$d' expected.txt) "$tmp/actual"; fi
cat "$tmp/actual"
