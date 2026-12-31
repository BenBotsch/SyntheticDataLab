"""Make the package importable in a fresh clone.

An installed wheel takes precedence, so CI tests the built package with the same tests.
"""

import sys
from importlib.util import find_spec
from pathlib import Path

if find_spec("syntheticdatalab") is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
