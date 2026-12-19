#!/bin/bash
set -euo pipefail
bash run.sh
bash meta.sh
bash native.sh
bash verify_linux.sh
python3 joint.py >results/joint.txt
python3 analyze.py >results/summary.txt
python3 study.py
