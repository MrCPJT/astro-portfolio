"""Rebuild every project figure.

Usage: python figures/build.py [project ...]
"""

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "projects"))

names = sys.argv[1:] or sorted(
    p.stem for p in (HERE / "projects").glob("*.py") if not p.stem.endswith("_prepare")
)
for name in names:
    print(f"building {name}")
    importlib.import_module(name.replace("-", "_")).main()
