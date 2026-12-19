#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $# -eq 0 || ($# -eq 1 && "$1" == --full) ]] || { echo 'Usage: bash verify.sh [--full]' >&2; exit 2; }
export PYTHONDONTWRITEBYTECODE=1
python3 -c 'import sys; print(sys.version); sys.exit(0 if __debug__ and sys.version_info >= (3,10) else 1)'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 fifo_losses.py
python3 saturated.py
python3 verify_prices.py
python3 -u extensions.py
g++ -O3 -std=c++17 budgets/marked.cpp -o "$tmp/marked"
for m in 3 4 5 6; do "$tmp/marked" "$m" "$((m+1))"; done >"$tmp/marked.txt"
diff budgets/marked.txt "$tmp/marked.txt"
echo 'All marked adjacent certificates through six small frames passed.'
python3 - <<'PY'
import csv
for r in csv.DictReader(open('demand/results/isolated.csv')):
    z = {k:int(v) for k,v in r.items()}
    for key in ('ticks','misses'):
        assert z['prefix_'+key]+z['copies']*z['block_'+key] == z['total_'+key]
    m = z['m']
    assert z['block_misses']==(2 if m == z['k'] else 2*m-2)
    assert z['block_ticks']==(m+2 if m == z['k'] else 2*m)
print("Isolated Linux replay totals checked")
PY
python3 pages.py
python3 first.py
python3 check_general.py
python3 demand/joint.py > "$tmp/attainment"
diff demand/results/joint.txt "$tmp/attainment"
cat "$tmp/attainment"
python3 prevention/summary_check.py
python3 prevention/verify.py
g++ -std=c++17 -O3 prevention/verify.cpp -o "$tmp/prevention"
"$tmp/prevention"
python3 - <<'PY'
import csv
from pathlib import Path
from statistics import median
r=Path("demand/results")
pages = {(x["trace"],int(x["pct"]),x["policy"]):tuple(int(x[y]) for y in ("n","miss","ticks")) for x in csv.DictReader((r/"pages.csv").open()) if x["policy"] in ("clear","marked")}
valid = [x.split() for x in (r/"verified_linux.txt").read_text().splitlines()]
assert len(valid)==48
assert all(pages[name,int(p),"clear"] == tuple(map(int,nums)) for name,p,*nums in valid)
keys=[(t,p) for t,p,rule in pages if t!="Cloud" and rule=="clear"]
assert len(keys)==42 and sum(pages[t,p,"clear"][0] for t,p in keys)==72609822
for j,expected,change in [(1,32,2.06),(2,42,56.60)]:
    ratios=[pages[t,p,"marked"][j]/pages[t,p,"clear"][j] for t,p in keys]
    assert sum(x>1 for x in ratios)==expected and round(100*(median(ratios)-1),2)==change
pairs = {(x["trace"],int(x["base"]),int(x["K"]),int(x["b"])):int(x["miss"]) for x in csv.DictReader((r/"sizes.csv").open()) if x["trace"]!="Cloud"}
for b,total in [(0,4),(1,9)]:
    base=[(t,k) for t,k,K,z in pairs if k==K and b==z]
    assert len(base)==74 and sum(pairs[t,k,k+1,b]>pairs[t,k,k,b] for t,k in base)==total
    assert all(pairs[t,k,2*k,b]<pairs[t,k,k,b] for t,k in base)
print("Archived Linux ring counts, admission comparisons and capacity reversals checked")
PY
bash check.sh "$@"
bash budgets/run.sh "$@"
echo 'All selected verification steps passed.'
