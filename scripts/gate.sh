#!/usr/bin/env bash
# The archive's gate: the report's tests, then its sources, versions and PDF stamp.
# Standard library only.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=src python3 -m unittest discover -s tests -t .
python3 bin/icoop manuscript --check
echo "gate: pass"
