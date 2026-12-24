#!/bin/sh
set -eu
cd "$(dirname "$0")"
python study.py
python bonus.py
python report.py
python -m unittest -v test_research.py
