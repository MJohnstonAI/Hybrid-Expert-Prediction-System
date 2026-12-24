#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
g++ -O3 -std=c++17 -Wall -Wextra -fPIC -shared partition.cpp -o partition.so
python reverse.py
python priority_check.py
python -m unittest -v test_reverse
