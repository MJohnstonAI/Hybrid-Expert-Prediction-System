#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 scan.py > summary.txt
for prog in shuffle extra stress distribution; do
 g++ -O3 -std=c++17 "$prog.cpp" -o "$prog"
done
./shuffle
./extra
./stress
./stress positions
python3 verify.py > checks.txt
python3 count.py
python3 report.py prep
./distribution
python3 report.py > report.txt
python3 temporal.py > temporal.txt
python3 test_scores.py
python3 build.py
node check.cjs
