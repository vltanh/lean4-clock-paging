"""Emit one regression per line. Pipe to isolated.cpp from the same folder."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from replay import finite_word, verify
if len(sys.argv)>1 and sys.argv[1]=="adjacent":
    from adjacent_preparation import build
else:
    from construct import build

for m in (16,64,254):
    row = build(m)
    copies = 10000
    prefix, block = verify(**row, verbose=False)
    total = finite_word(**row, copies=copies)
    print(m, len(row["prefix"]), len(row["block"]), copies, *prefix, *block)
    for i in range(0, len(total), 8192):
        print(*total[i:i+8192])
