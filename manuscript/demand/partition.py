"""Check a fixed unit-entry old/new mapping or emit a conflicting scan.

Input JSON has old and new objects giving capacities by shard name.
Each mapping row contains [key, old shard, new shard]. The input must
describe the entire key universe over which the certificate is claimed.
"""
import argparse
from fractions import Fraction
import json
from collections import defaultdict


def analyze(obj, b=0, cap=1):
    old, new, mapping = obj['old'], obj['new'], obj['mapping']
    if not (0 <= b <= cap):
        raise ValueError("require 0 <= b <= cap")
    for sizes in (old,new):
        if not sizes or any(type(k)!=int or k<1 for k in sizes.values()):
            raise ValueError("capacities must be positive integers")
    seen = set()
    chosen = defaultdict(list)
    if not mapping:
        raise ValueError("empty universe")
    for key, i, j in mapping:
        if not isinstance(key,str) or key in seen:
            raise ValueError("each key must be a unique string")
        if i not in old or j not in new:
            raise ValueError("unknown shard")
        seen.add(key)
        if len(chosen[i,j]) < old[i]:
            chosen[i,j].append(key)

    limit = Fraction(1)
    rows = []
    bounded = True
    for j,K in new.items():
        candidates = [x for i in old for x in chosen.get((i,j),())]
        h = len(candidates)
        row = dict(shard=j,capacity=K,old_fit=h)
        if h > K:
            row["repeat_scan"] = candidates[:K+1]
            bounded = False
        elif h:
            ratio = 1+Fraction((h-1)*(cap+1),(K-h+1)*(b+1))
            row["upper_bound"] = str(ratio)
            limit = max(limit, ratio)
        rows.append(row)
    return dict(keys=len(seen), finite=bounded, upper_bound=str(limit) if bounded else None,
                shards=rows)


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", help="JSON mapping and integer capacities")
    cli.add_argument("--admit", type=int, default=0)
    cli.add_argument("--cap", type=int, default=1)
    args=cli.parse_args()
    with open(args.file) as f:
        print(json.dumps(analyze(json.load(f),args.admit,args.cap),indent=2))
