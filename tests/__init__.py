import os
import sys

# Make `src/` importable under `python3 -I` (which ignores PYTHONPATH).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "src"))
