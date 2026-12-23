#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
python3 catalogue.py
g++ -O3 -std=c++17 -fopenmp simulate.cpp -o simulate
g++ -O3 -std=c++17 -fopenmp calibrate.cpp -o calibrate
for i in 0 1 2 3 4; do ./simulate "$i"; done
python3 audit.py
python3 extension.py
./calibrate
python3 multiplicity.py
python3 -m unittest -v test_audit.py
python3 build.py
node ui-test.cjs
python3 figure.py
