#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
python conditional.py
python bench.py
python report.py
python coverage.py
python robust.py
python -m unittest -v test_research
