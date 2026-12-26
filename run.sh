#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# The archive gate needs only Python's standard library.
bash scripts/gate.sh

# Standard manuscript validate/render/check (requires pyyaml for scripts/*.py).
PYTHON="${PYTHON:-python3}"
"$PYTHON" scripts/render_manuscript.py --root . --formats md,html
"$PYTHON" scripts/render_manuscript.py --root . --check
"$PYTHON" scripts/check_versioning.py
