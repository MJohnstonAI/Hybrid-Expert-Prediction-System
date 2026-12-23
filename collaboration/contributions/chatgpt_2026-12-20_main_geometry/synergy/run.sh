#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -shared -fPIC census.cpp -o census.so
python3 study.py
python3 results.py > summary.txt
python3 power.py > validation.txt
python3 validate.py >> validation.txt
python3 brief.py
cat validation.txt
