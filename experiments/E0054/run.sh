#!/bin/sh
set -eu
cd "$(dirname "$0")"
python replay.py
python tie_audit.py
python evaluate.py
python -m unittest -v test_architecture.py
