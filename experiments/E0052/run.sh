#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -fPIC -shared laws.cpp -o laws.so
python replay.py
python summary.py
python -m unittest -v test_research
g++ -std=c++17 -O3 -Wall -Wextra randomize.cpp -o randomize
./randomize
python reference.py
python build.py
