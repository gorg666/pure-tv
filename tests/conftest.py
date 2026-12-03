import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
BENCH = ROOT / "benchmarks"

for path in (ENGINE, BENCH):
  path_str = str(path)
  if path_str not in sys.path:
    sys.path.insert(0, path_str)